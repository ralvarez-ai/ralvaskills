# MCP Architect (digest)

Spec 2026-07-28 MCP servers: tools, resources, prompts over JSON-RPC 2.0, stateless core.

## Always-on rules
- Pick primitive by caller: model -> tool; read-only data -> resource; user menu -> prompt.
- Tools: one verb, narrow scope, typed JSON Schema, action-first description (<300 tok); set `title`, `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint` explicitly.
- Tool budget (~1k tok/tool): >20 tools -> catalog tests; >30 tools / ~35k tok -> split endpoints (or defer via `tools/list_changed`); >20 ops with large payloads -> Code Mode (`search` + destructive `execute` sandbox).
- Trim output schemas (no prose, hoist `$defs`; test-cap `tools/list` bytes). Merge reads (`list(id)`), tiny config lists, aggregates, parent fields, `set`/`clear` pairs, and duplicate `diff`/`apply` sources.
- Resources: no schema, `mimeType`, `ttlMs` + `cacheScope`, deterministic order; keep list tool until clients read resources.
- With `outputSchema`, emit `structuredContent` plus JSON text in `content[]`; tool errors use `isError: true` (JSON-RPC errors = protocol only); long calls emit `notifications/progress`.
- Stateless: no `initialize`/`Mcp-Session-Id`; client info in `_meta`, `server/discover` RPC, `MCP-Protocol-Version`/`Mcp-Method`/`Mcp-Name` headers; Go HTTP handler requires `StreamableHTTPOptions{Stateless: true}`; explicit handles for cross-call state.
- MRTR `requestState`: AEAD-encrypt (or HMAC if non-secret), bind `sub` + `tool` + short `exp`, and consume single-use `jti` nonces for side-effecting resumptions.
- Auth: OAuth 2.1 + PKCE, RFC 8707 `resource`/`aud`, RFC 9207 `iss`, CIMD over DCR. Local bearer HTTP: secret-file token (>=32 chars, fail startup) + `Host` allow-list (loopback default).
- Transport per feature: stdio for host access (no auth, logs on stderr); HTTP for shared backends (no host paths). MCP Apps panels only add to a complete text result.
- Test via Inspector, in-process transports, MRTR round trips, and URL/path/injection negative tests.

## Hard constraints
- Never leak stack traces/DB errors/internal hosts; never print debug logs to stdio stdout.
- Never break schemas in place; cap batch JSON-encoded bytes as well as item count.
- Never declare `outputSchema` for prose; never merge read-only with destructive tools or generic `write(entity, op)`.
- Never remove tools from the original endpoint when splitting (or use disjoint owned groups); never mutate descriptions from untrusted input.
- Never send unsigned/unencrypted MRTR `requestState` or skip caller/tool/expiry binding.
- Never skip `aud` validation, hand-roll OAuth, bolt OAuth onto stdio, or build new onboarding on DCR.
- Never auto-chain destructive tools off untrusted text; block private/link-local/loopback/IMDS for SSRF.

Full guide: invoke the mcp-architect skill.
