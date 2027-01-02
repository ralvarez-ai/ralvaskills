# MCP Recipes - Index & Language-Neutral Reference

Reference implementations for [SKILL.md](SKILL.md), split by language to keep loads lean:

- **Python (`mcp` / FastMCP):** [RECIPES_PY.md](RECIPES_PY.md)
- **Go (`github.com/modelcontextprotocol/go-sdk`):** [RECIPES_GO.md](RECIPES_GO.md)

Section index (preserving original section anchors):

1. [Tool - Python (FastMCP)](#1-tool---python-fastmcp)
2. [Tool - Go (official SDK)](#2-tool---go-official-sdk)
3. [Structured tool output](#3-structured-tool-output)
4. [Resource + template + subscription](#4-resource--template--subscription)
5. [Streamable HTTP server - Python](#5-streamable-http-server---python)
6. [Streamable HTTP server - Go](#6-streamable-http-server---go)
7. [stdio server (both languages)](#7-stdio-server-both-languages)
8. [OAuth 2.1 remote server](#8-oauth-21-remote-server)
9. [Testing - in-process + MCP Inspector](#9-testing---in-process--mcp-inspector)
10. [Client quick reference](#10-client-quick-reference)
11. [SSRF guard for URL-taking tools](#11-ssrf-guard-for-url-taking-tools)
12. [Schema-driven tool contracts (Go)](#12-schema-driven-tool-contracts-go)
13. [MCP Apps panel (Go)](#13-mcp-apps-panel-go)
14. [Tool surface audit](#14-tool-surface-audit)

---

## 1. Tool - Python (FastMCP)

See [RECIPES_PY.md](RECIPES_PY.md#tool---python-fastmcp).

## 2. Tool - Go (official SDK)

See [RECIPES_GO.md](RECIPES_GO.md#tool---go-official-sdk).

## 3. Structured tool output

Two channels coexist on every result: unstructured `content[]` (always populated; what the model reads) and `structuredContent` (populated when `outputSchema` is declared; what the client app parses). See [SKILL.md §3a](SKILL.md#3a-tool-output---unstructured-content-vs-structuredcontent), [RECIPES_PY.md](RECIPES_PY.md#structured-tool-output---python), and [RECIPES_GO.md](RECIPES_GO.md#tool---go-official-sdk).

### Content block types

| Type | Use for | Notes |
|---|---|---|
| `text` | The default - prose, JSON dumps, tables | Always safe; every client renders it |
| `image` | Inline images (`data` base64 + `mimeType`) | For diagrams, screenshots, chart renders; not all clients display |
| `audio` | Inline audio clips (since 2025-03-26) | Rare; transcribe to `text` for broader client support |
| `resource_link` | Pointer to a resource by URI (no body) | Client decides whether to follow and fetch via `resources/read`. Cheaper than embedding |
| `embedded_resource` | Full resource contents inlined (`uri` + `mimeType` + `text`/`blob`) | When the model needs the content *right now* without a round trip |

### When to declare `outputSchema` (and when not to)

- **Declare it** when the client app or downstream agent code will programmatically parse the result.
- **Skip it** for free-form prose tools (summarizers, explainers) - one `TextContent` block is the right answer.
- **Always emit a `text` fallback** in `content[]` even when `structuredContent` is set.
- **In Go, hand-write the output schema rather than deriving it from the output type** when wire keys differ - see [RECIPES_GO.md](RECIPES_GO.md#schema-driven-tool-contracts-go).

## 4. Resource + template + subscription

See [RECIPES_PY.md](RECIPES_PY.md#resource--template--subscription---python) and [RECIPES_GO.md](RECIPES_GO.md#resource--template---go).

## 5. Streamable HTTP server - Python

See [RECIPES_PY.md](RECIPES_PY.md#streamable-http-server---python).

## 6. Streamable HTTP server - Go

See [RECIPES_GO.md](RECIPES_GO.md#streamable-http-server---go).

## 7. stdio server (both languages)

See [RECIPES_PY.md](RECIPES_PY.md#stdio-server---python) and [RECIPES_GO.md](RECIPES_GO.md#stdio-server---go).

Stdio discipline:

- **stdout = JSON-RPC frames only.** No `print()` / `fmt.Println` for debugging - it corrupts the framing.
- **stderr = logs.** Structured (NDJSON or `slog`), captured by the client and shown in Claude Desktop logs.
- **One process per client.** No concurrency model. Crash on init failure rather than half-running.

Client config example (Claude Desktop `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS, `%APPDATA%\Claude\claude_desktop_config.json` on Windows):

```json
{
  "mcpServers": {
    "acme-local": {
      "command": "uvx",
      "args": ["acme-mcp-server"]
    }
  }
}
```

## 8. OAuth 2.1 remote server

Policy: [AUTH.md](AUTH.md) and [rest-api-architect AUTH_PATTERNS.md](../rest-api-architect/AUTH_PATTERNS.md). Code: [RECIPES_PY.md](RECIPES_PY.md#oauth-21-middleware---python) and [RECIPES_GO.md](RECIPES_GO.md#oauth-21-verifier---go).

**Discovery - `/.well-known/oauth-protected-resource`** (RFC 9728):

```json
{
  "resource": "https://mcp.example.com",
  "authorization_servers": ["https://auth.example.com"],
  "bearer_methods_supported": ["header"],
  "scopes_supported": ["acme.read", "acme.write"]
}
```

**Token validation pseudocode (server-side, every request):**

```
1. Extract Bearer token from Authorization header.
2. Verify signature against the auth server's JWKS.
3. Verify exp, nbf, iss.
4. Verify aud equals "https://mcp.example.com"  (RFC 8707 audience binding).
5. Verify scope claim covers what this tool/resource requires.
6. Reject with 401 + WWW-Authenticate (RFC 6750) on failure.
```

## 9. Testing - in-process + MCP Inspector

In-process skeletons: [RECIPES_PY.md](RECIPES_PY.md#testing---in-process-python) and [RECIPES_GO.md](RECIPES_GO.md#testing---in-process-go).

**MCP Inspector - interactive:**

```bash
# Visual UI on http://localhost:6274
npx @modelcontextprotocol/inspector node ./build/index.js
npx @modelcontextprotocol/inspector uvx acme-mcp-server
npx @modelcontextprotocol/inspector --url http://localhost:8000/mcp  # Streamable HTTP
```

**MCP Inspector - CLI mode (CI-friendly):**

```bash
npx @modelcontextprotocol/inspector --cli uvx acme-mcp-server --method tools/list
npx @modelcontextprotocol/inspector --cli uvx acme-mcp-server \
    --method tools/call --tool-name search_products --tool-arg query=widget
```

Pin Inspector to `>=0.10` in your `package.json` devDeps to dodge CVE-2025-49596.

## 10. Client quick reference

See [RECIPES_PY.md](RECIPES_PY.md#client-quick-reference---python) and [RECIPES_GO.md](RECIPES_GO.md#client-quick-reference---go).

### Wire example (Streamable HTTP POST)

```http
POST /mcp HTTP/1.1
MCP-Protocol-Version: 2026-07-28
Mcp-Method: tools/call
Mcp-Name: search
Content-Type: application/json

{"jsonrpc":"2.0","id":1,"method":"tools/call",
 "params":{"name":"search","arguments":{"q":"otters"},
 "_meta":{"io.modelcontextprotocol/clientInfo":{"name":"my-app","version":"1.0"}}}}
```

Client responsibilities (2026-07-28):

- Send `Mcp-Method` and `Mcp-Name` headers plus `MCP-Protocol-Version` on every Streamable HTTP request.
- Include `resource=<canonical URI>` in OAuth `/authorize` and `/token` requests (RFC 8707), and validate `iss` before redeeming a code (RFC 9207).
- If a call returns `InputRequiredResult`, resolve every entry in `inputRequests` and re-issue the *same* call with `inputResponses` plus the echoed `requestState`.
- No `initialize`/`notifications/initialized` exchange and no `Mcp-Session-Id`.

## 11. SSRF guard for URL-taking tools

See [RECIPES_PY.md](RECIPES_PY.md#ssrf-guard---python) and [RECIPES_GO.md](RECIPES_GO.md#ssrf-guard---go).

## 12. Schema-driven tool contracts (Go)

See [RECIPES_GO.md](RECIPES_GO.md#schema-driven-tool-contracts-go).

## 13. MCP Apps panel (Go)

See [RECIPES_GO.md](RECIPES_GO.md#mcp-apps-panel-go) and [MCP_APPS.md](MCP_APPS.md).

## 14. Tool surface audit

Run this when a server's tool list has grown, before adding a family, or when an agent's context is dominated by tool schemas. Go skeletons (catalog, groups, paths, output-schema trims, byte budget test): [RECIPES_GO.md](RECIPES_GO.md#tool-surface-audit-skeletons-go).

### 14.1 Measure

```bash
# tools registered, by package
grep -rhoP 'Name:\s+"\K[a-z_]+' --include='*.go' path/to/mcp | sort -u | wc -l

# contract JSON on disk
find contracts/schema -name '*_arguments.json' | wc -l
find contracts/schema -name '*.json' -print0 | xargs -0 wc -c | tail -1

# embedded/generated schema file
wc -c internal/**/schemas*.gen.go
```

Rules of thumb: **~1k tokens per tool** with real schemas (bytes / 3.6), **~50-80 tokens per resource listing**, content paid on read. A surface above ~30 tools or ~35k tokens is a split candidate.

### 14.2 Merge candidates, safest first

| Pattern | Test | Fold |
|---|---|---|
| Read that another read answers | Is `get_X` needed when `list_X` returns every row? | Drop `get_X`; add an `id` filter |
| CRUD over a tiny ordered config list | Is the order the only state that matters? | One replace-all tool |
| Analytics over stored rows | Read-only aggregation with a period? | Aggregate/report key |
| Sub-resource of a fetched parent | Does the parent fetch already exist? | Field on the parent |
| Lifecycle pair | Are both calls destructive already? | `set(plan: [])` |
| Second source for a `diff`/`apply` pair | Same shape, different origin? | One `source` argument |
| Caller identity | Does the list duplicate `whoami`? | Return it from `whoami` |
| Settings quartet | Same object, two pairs? | `get_settings` / `set_settings` |
| Mirror of an existing action | Does the entity already carry the type? | One create with two fields |

### 14.3 Never merge

- Read-only with destructive - `diff`/`apply`, `preview`/`apply`, `delete_*`.
- Per-entity CRUD into `write(entity, op)` - it erases the per-action descriptions and hints.
- Two previews with different payloads - a `oneOf` input validates badly and hides the shape from the model.
- Anything that changes a call's destructive hint.

### 14.4 Refactors that do not change the count

- Catalog file per group + tests: equality, disjoint groups, annotations on every tool, instructions cite only owned tools.
- Grouped registration: `Register(server, deps, groups...)`, so an endpoint is a list, not a fork.
- Endpoint split: one server graph per domain, one binary, one auth chain, one shared caller-keyed state store.
- Shared `$defs` for entity schemas copied across contexts.
- Output schemas without prose, and a large repeated type listed as `object` with a server-side check.
- Per-surface instructions and prompts; each names only its own tools.
- Tool descriptions: move repeated caution text into instructions, once.

### 14.5 Resource eligibility

- Eligible: small (a few hundred rows at most), read-mostly, listable without filters, stable shape.
- Not eligible: large or volatile collections; anything that needs filters or pagination.
- Same shape, same port, same authorization as the list tool; no server-side cache; document freshness and re-read after a write.
- Additive first: keep the list tool until a session shows the client actually reads resources.

### 14.6 Order of operations

1. Catalog + invariants (no behaviour change).
2. Mechanical merges.
3. Endpoint scaffold with every tool still on the original path.
4. First new family on its endpoint - it becomes the template.
5. Remaining families; apply the design-changing folds when each family is designed, never as a retrofit.
6. Measure each surface; take a union read tool only if the thresholds hold, else close it with the number.

### 14.7 Thresholds

- More than ~20 tools -> catalog + invariant tests.
- More than ~30 tools or ~35k tokens on one surface -> split.
- A new analytic request -> aggregate/report key first.
- A new CRUD on a tiny ordered list -> replace-all first.
- A new "read one" -> does the list with an `id` filter suffice?
- A new second source for `diff`/`apply` -> one argument first.
