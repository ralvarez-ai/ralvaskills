---
name: mcp-architect
version: 2.12.0
description: "MCP (Model Context Protocol) 2026-07-28 server standards: tools, resources, prompts, stateless Streamable HTTP core (no initialize/Mcp-Session-Id, Mcp-Method/Mcp-Name, MRTR), OAuth 2.1 (RFC 8707/9207), tool-surface economy and Code Mode, Go schema-driven contracts, MCP Apps, security, and Inspector testing. Use when designing, reviewing, or scaffolding an MCP server or trimming a large tool list."
---

# MCP Architecture

Vanilla MCP servers exposing **tools**, **resources**, and **prompts** to LLM clients over JSON-RPC 2.0. Spec target: **2026-07-28** (current stable; supersedes 2025-11-25 with a stateless protocol core - see [MIGRATION_2026_07_28.md](MIGRATION_2026_07_28.md)). Recipes: [RECIPES.md](RECIPES.md) index, [RECIPES_PY.md](RECIPES_PY.md) (FastMCP), [RECIPES_GO.md](RECIPES_GO.md) (official `go-sdk`). Pinned deps: [STACK.md](STACK.md).

Side references:
- [TRANSPORT.md](TRANSPORT.md) - Streamable HTTP, stdio, stateless core, explicit handles, MRTR
- [AUTH.md](AUTH.md) - OAuth 2.1, RFC 8707/9207, CIMD, local bearer HTTP
- [SURFACES.md](SURFACES.md) - tool-surface economy, endpoint splits, Code Mode (`search` + `execute`)
- [MCP_APPS.md](MCP_APPS.md) - interactive `ui://` panels as an addition to complete text results
- [SECURITY.md](SECURITY.md) - prompt injection, SSRF, tool poisoning, OAuth misuse
- [MIGRATION_2026_07_28.md](MIGRATION_2026_07_28.md) - lifecycle policy, deprecated primitives, Tasks extension
- [TESTING.md](TESTING.md) - Inspector, in-process transports, MRTR, adversarial tests

Pairs with [security-reviewer](../../quality/security-reviewer/SKILL.md), [rest-api-architect](../rest-api-architect/SKILL.md), and [grpc-architect](../grpc-architect/SKILL.md).

## 1. When to pick MCP (and when not to)

Reach for MCP when multiple LLM clients consume the same capability without N integrations, an LLM needs to invoke tools / read resources / render user prompts inside a chat, or agents need dynamic discovery via `tools/list`.

**Don't** use MCP for server-to-server backend calls (use [gRPC](../grpc-architect/SKILL.md) or [REST](../rest-api-architect/SKILL.md)), public cacheable `curl`-first APIs (REST wins), or stable batch pipelines. Common pattern: keep REST/gRPC as the system of record and wrap a curated LLM-safe subset in a thin MCP server.

## 2. Server primitives - tools, resources, prompts

| Primitive | Who controls invocation | Use for | Selector |
|---|---|---|---|
| **Tool** | Model decides | Side-effecting or compute actions (`create_issue`, `search_db`) | `description` + JSON Schema |
| **Resource** | App (or user) decides | Read-only data injected into context (files, schemas, dashboards) | URI; templates and subscriptions |
| **Prompt** | User decides (slash-command UI) | Reusable templates the user invokes intentionally | Name + arguments |

Wrong-primitive is the #1 design mistake: a `read_file` called 40 times per turn is a resource template; a `dangerous_delete` resource is a category error.

## 3. Tool design

- **One verb, narrow scope.** `create_pull_request`, not `github_action`.
- **JSON Schema required.** Every parameter typed and described. Full JSON Schema 2020-12 supported (`oneOf`/`anyOf`/`allOf`/`$ref`), though flatter schemas improve model accuracy.
- **Description is the contract.** Action-first, ending with side effects and required confirmations. <300 tokens.
- **The schema describes the wire, not the Go type.** Read actual struct tags (`Decimal = string`, `omitempty`) before writing schemas.
- **A tool schema is a curated surface, not an endpoint mirror.** Author MCP enums separately from API enums. Past ~10 tools, author JSON Schema and generate Go types ([RECIPES_GO.md](RECIPES_GO.md#schema-driven-tool-contracts-go)).
- **Annotations are hints, not guarantees** ([§4](#4-tool-annotations-and-safety-hints)). Always enforce policy server-side.
- **Tool failures use `isError: true`**, never JSON-RPC errors ([§10](#10-error-handling)).
- **Batch by default for writes:** take `items: [...]` on plural names (`create_movements`, `update_sales`), replace the singular tool (don't ship both), include `id` + version (`updated_at`) for updates, report per-item outcomes (`created`, `updated`, `failed`), cap both item count (~50) and JSON-encoded byte size. Keep destructive hint/confirmation on batched deletes.

### 3a. Tool output - unstructured `content[]` vs `structuredContent`

Every result carries `content[]` (default: one `text` block; never include secrets or stack traces). When declaring `outputSchema`, **MUST** populate `structuredContent` AND **SHOULD** emit a JSON-stringified `text` block fallback in `content[]` for chat UIs that don't render structured output. Do not declare `outputSchema` for free-form prose tools. For long-running tools carrying `progressToken`, emit `notifications/progress` out of band (final answer still goes in the tool result). Block types table: [RECIPES.md §3](RECIPES.md#content-block-types); skeletons: [RECIPES_PY.md](RECIPES_PY.md#structured-tool-output---python) and [RECIPES_GO.md](RECIPES_GO.md#tool---go-official-sdk).

### 3b. MCP Apps panels - an addition, never the only path

Interactive `ui://` HTML panels (`text/html;profile=mcp-app`, `_meta.ui.resourceUri`) must never replace complete `content[]` + `structuredContent` results or hide model-needed actions behind `visibility: ["app"]`. Attach `_meta.ui` unconditionally, keep server-side guards, and give panels no network origin by default. Full 7-rule contract: [MCP_APPS.md](MCP_APPS.md). Go skeleton: [RECIPES_GO.md](RECIPES_GO.md#mcp-apps-panel-go).

### 3c. Tool surface economy - the loaded cost of a tool list

A tool with real schemas costs ~1k tokens in every session; a resource listing costs 50-80. Past ~20 tools add catalog + invariant tests; past ~30 tools or ~35k tokens split endpoints (keeping original tools on the original path or using disjoint owned groups). Strip prose from output schemas, hoist `$defs`, byte-budget `tools/list` in tests, merge safe read/config/aggregate/lifecycle pairs, and never merge read-only with destructive tools or generic `write(entity, op)`. Full rules & shapes: [SURFACES.md](SURFACES.md); audit procedure: [RECIPES.md §14](RECIPES.md#14-tool-surface-audit) and [RECIPES_GO.md](RECIPES_GO.md#tool-surface-audit-skeletons-go).

### 3d. Code Mode - `search` + `execute` instead of a long tool list

Past ~15-20 operations, large filtered responses, or habitual chaining, expose two generic tools (`search` returning compact signatures, `execute` running sandboxed scripts via scoped proxies without ambient network/FS/env/creds). Always annotate `execute` as destructive and open-world, never read-only. Contracts, runtime options, Deno command, and tests: [SURFACES.md](SURFACES.md).

## 4. Tool annotations and safety hints

| Annotation | Meaning | When true |
|---|---|---|
| `readOnlyHint` | Does not modify any environment | Queries, lookups, status checks |
| `destructiveHint` | May overwrite/delete (only when `readOnlyHint=false`) | Delete, force-push, revoke, drop, send email |
| `idempotentHint` | Repeated identical calls have same effect | PUT-style upserts; safe to retry |
| `openWorldHint` | Touches external/unbounded entities | Web fetch, third-party API |

Defaults if omitted assume the most dangerous values - set all four plus human-readable `title` explicitly. **Note on Claude Code:** once a server is trusted, `destructiveHint: true` alone does not prompt; set `_meta["anthropic/requiresUserInteraction"] = true` (Claude Code >= v2.1.199) for consent/access-grant tools that must prompt on every call.

## 5. Resource design

- **Stable URI scheme** reflecting ownership (`myapp://workspace/{id}/file/{path}`, not `file://`).
- **Resource templates** in `resources/templates/list`; concrete instances in `resources/list`.
- **`mimeType` on every resource.**
- **`ttlMs` + `cacheScope` (`"public"` | `"private"`) are mandatory** (`CacheableResult`, spec 2026-07-28) on `tools/list`, `prompts/list`, `resources/list`, `resources/read`, and `resources/templates/list`.
- **Deterministic list ordering** keeps upstream prompt caches warm.
- **Subscriptions** flow over `subscriptions/listen` (not held-open GET SSE); emit `list_changed` when the set changes.
- Keep the list tool until clients are known to read resources ([SURFACES.md](SURFACES.md)).

## 6. Prompt design

- User-invoked slash-command templates (`/code-review`, `/explain-error`) with typed, described arguments.
- Return a message list (often system + user + `embedded_resource`), not a bare string.
- Prompts earn their slot when encoding non-obvious context loading; don't duplicate tools.

## 7. Transport - Streamable HTTP first

**stdio** for features needing the host (local FS, keychain, user env, one process per client, no OAuth, logs on stderr); **Streamable HTTP** (`/mcp`, POST only in stateless mode) for shared backends (OAuth 2.1, rate limits, audit, horizontal scaling). Never serve host-touching features over HTTP. Legacy HTTP+SSE is deprecated. Require `MCP-Protocol-Version`, `Mcp-Method`, `Mcp-Name`, `_meta` client identity, and `server/discover`. Full transport rules: [TRANSPORT.md](TRANSPORT.md).

## 8. Request model - the stateless core

No `initialize` handshake and no `Mcp-Session-Id` (`DELETE /mcp` is gone). Use the **explicit-handle pattern** for cross-call state, and **MRTR** (`InputRequiredResult` with `inputRequests` + opaque `requestState`) for mid-call elicitation/sampling. Protect `requestState` with AEAD (or HMAC if non-secret), bind caller `sub` + `tool` + short `exp`, and consume single-use `jti` nonces on side-effecting resumptions. Full rules: [TRANSPORT.md](TRANSPORT.md#8-request-model---the-stateless-core).

## 9. Authorization - OAuth 2.1 + RFC 8707

Remote MCP servers are OAuth 2.1 resource servers: RFC 9728 discovery (`/.well-known/oauth-protected-resource`), mandatory RFC 8707 `resource`/`aud` binding, mandatory PKCE, mandatory RFC 9207 `iss` validation, CIMD over deprecated RFC 7591 DCR. Local bearer HTTP servers (no OAuth): secret-file token (>=32 chars, fail startup) + `Host` allow-list (loopback default) + refuse host paths. Local stdio: no auth. Full rules: [AUTH.md](AUTH.md); generic JWT/JWKS verification: [rest-api-architect AUTH_PATTERNS.md](../rest-api-architect/AUTH_PATTERNS.md).

## 10. Error handling

| Layer | Mechanism | Use for |
|---|---|---|
| **Protocol** (JSON-RPC) | `error: { code, message, data }` | Method not found, invalid envelope, internal protocol failure |
| **Tool** | `isError: true` in `result.content[]` | Tool ran but failed (model must read and adapt) |

Key JSON-RPC codes: `-32700` Parse error, `-32600` Invalid request, `-32601` Method not found, `-32602` Invalid params (**and "resource not found" as of 2026-07-28**, replacing `-32002`), `-32603` Internal error. Never leak stack traces, DB errors, or internal hostnames - log server-side with a correlation ID.

## 11. Security - the things that bite MCP servers

Four recurring incident classes: (a) prompt injection (delimit external data in `<untrusted>` tags; don't auto-chain destructive tools), (b) SSRF in URL-taking tools (allowlist, block RFC 1918 / link-local / loopback / IMDS, disable or re-validate redirects, pin dialed IP), (c) tool poisoning (sign distributions, code-review descriptions, never mutate descriptions from untrusted input), (d) OAuth misuse (never skip `aud`, never hand-roll). Full guidance: [SECURITY.md](SECURITY.md); SSRF guards: [RECIPES_PY.md](RECIPES_PY.md#ssrf-guard---python) and [RECIPES_GO.md](RECIPES_GO.md#ssrf-guard---go).

## 12. Versioning + deprecation

Spec target is **2026-07-28** (Go SDK `>=1.7.0`, module stayed on v1; Python `mcp >=2.0.0`). Formal lifecycle: Active -> Deprecated (12-month window) -> Removed. Deprecated in 2026-07-28: Roots, server-initiated Sampling, Logging (`notifications/message`), Legacy HTTP+SSE, DCR (RFC 7591). Tasks moved to opt-in extension `io.modelcontextprotocol/tasks`. Never break tool schemas in place. Full table and migration notes: [MIGRATION_2026_07_28.md](MIGRATION_2026_07_28.md).

## 13. Testing

Use MCP Inspector (`>=0.10`, CVE-2025-49596), SDK in-process transports, explicit-handle stateless tests, MRTR multi-replica round-trip tests, dual-capability MCP Apps tests, adversarial SSRF/traversal/injection negative tests, and schema fuzzing. Full checklist: [TESTING.md](TESTING.md); code: [RECIPES.md §9](RECIPES.md#9-testing---in-process--mcp-inspector), [RECIPES_PY.md](RECIPES_PY.md#testing---in-process-python), [RECIPES_GO.md](RECIPES_GO.md#testing---in-process-go).
