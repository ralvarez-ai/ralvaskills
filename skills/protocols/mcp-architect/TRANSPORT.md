# MCP Transport & Stateless Request Model

Companion to [SKILL.md §7](SKILL.md#7-transport---streamable-http-first) and [SKILL.md §8](SKILL.md#8-request-model---the-stateless-core). Server skeletons in [RECIPES_PY.md](RECIPES_PY.md#streamable-http-server---python) and [RECIPES_GO.md](RECIPES_GO.md#streamable-http-server---go).

## 7. Transport - Streamable HTTP first

Two transports matter in practice. **stdio** for local subprocess servers; **Streamable HTTP** for remote. Legacy HTTP+SSE is deprecated as of spec 2026-07-28 (twelve-month offramp) - don't build new servers on it; it was already discouraged since 2025-03-26.

### Choosing the transport per feature

The transport is a property of what a feature touches, not of the product.

- **stdio when the feature needs the host:** filesystem paths, local sockets or devices, the user's environment or keychain, a long-lived process, or the launcher's identity. The client spawns it; there is no OAuth (trust is the process), one client per process, logs on stderr.
- **Streamable HTTP when the feature is a backend operation shared by many clients:** no host-local resource, and it needs OAuth 2.1, rate limits, audit or horizontal scaling.
- **A feature that does both** (reads a local file, then calls the backend) is stdio: it runs where the file is and reaches the backend with a token from the environment.
- **Never serve a host-touching feature over HTTP:** a remote caller would operate the server's filesystem.
- **Split the surface, not the process:** a principal HTTP endpoint plus a local stdio entry for host features, each family in exactly one.

### Streamable HTTP (the default for networked servers)

A single endpoint (conventionally `/mcp`) handles both directions. As of spec 2026-07-28 the protocol has **no handshake and no session** ([SEP-2567](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2567), [SEP-2575](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2575)) - every request is self-contained and can land on any server instance behind a plain round-robin load balancer.

Wire example (headers + body) in [RECIPES.md](RECIPES.md#wire-example-streamable-http-post).

- **`MCP-Protocol-Version` header** on every request - pin the version you speak; mismatches return `UnsupportedProtocolVersionError`.
- **`Mcp-Method` and `Mcp-Name` headers are mandatory on Streamable HTTP POST** ([SEP-2243](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2243)) - mirror the JSON-RPC `method` and the tool/prompt/resource name so gateways, rate limiters, and WAFs can route and meter without parsing the body. The same SEP adds `x-mcp-header` for exposing custom headers from tool parameters.
- **Client identity travels in `_meta`**, not a session header - keys `io.modelcontextprotocol/clientInfo`, `/clientCapabilities`, `/protocolVersion`.
- **`server/discover` RPC** - servers MUST implement it; it returns supported protocol versions, capabilities, and server identity. Clients MAY call it up front for version selection, but nothing requires it before the first real call.
- **`DELETE /mcp` session termination is gone** along with `Mcp-Session-Id` - there's no session to terminate.

### stdio (for local subprocess servers)

The client spawns your server; JSON-RPC frames flow over stdin/stdout, newline-delimited. **No JSON-RPC notifications on stderr** - stderr is for logs only.

- Use stdio when the server is bundled with the client (Claude Desktop config, `npx`-launched tools, `uvx`-launched Python tools).
- Single-process, single-client by definition. Don't bolt concurrency on; spawn another process.
- Structured logs go to stderr in NDJSON; never write debug prints to stdout (corrupts the frame stream). `Logging` (`notifications/message`) is deprecated - stderr is the forward-compatible answer ([MIGRATION_2026_07_28.md](MIGRATION_2026_07_28.md)).

## 8. Request model - the stateless core

MCP moved from a bidirectional stateful protocol to request/response stateless ([SEP-2567](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2567) + [SEP-2575](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2575)). There is no `initialize`/`notifications/initialized` handshake and no `Mcp-Session-Id` to track - get this wrong (by still hunting for a session header) and you'll be debugging against a protocol version that no longer exists.

- **Every request carries everything needed to process it** - protocol version, client identity, client capabilities - in `_meta`. Nothing is pinned to a prior handshake, so a request can hit a fresh server instance with zero shared state.
- **`tools/list`, `resources/list`, `prompts/list` no longer vary per connection.** Combined with [SKILL.md §5](SKILL.md#5-resource-design)'s mandatory `ttlMs`/`cacheScope`, this is how clients avoid re-fetching the catalog on every call without needing a session to key the cache on.
- **Need cross-call state anyway?** Use the **explicit-handle pattern**: a tool returns an identifier (`basket_id`, `session_token`, whatever your domain calls it) and the model threads it back as an ordinary argument on later calls. This beats session state hidden in the transport - the model can see the handle and reason about it, and your server can validate/expire it like any other input. Don't reach for out-of-band session storage keyed on a transport-level ID; that ID doesn't exist anymore.
- **Mid-call input needed from the user or an LLM?** That's **Multi Round-Trip Requests (MRTR)**, replacing the old server-initiated `elicitation/create`, `sampling/createMessage`, and `roots/list` calls that required a held-open stream ([SEP-2322](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2322)):
  1. Instead of completing, your `tools/call` (or `prompts/get`/`resources/read`) handler returns an `InputRequiredResult`: `resultType: "input_required"`, an `inputRequests` map (each a full elicitation or sampling request), and an opaque `requestState` blob.
  2. The client resolves the requests (prompts the user, calls its LLM) and re-issues the *original* call with `inputResponses` (keyed identically) plus the echoed `requestState`.
  3. Because all state rides in the payload, the retry can land on a different server instance and still resume correctly. Encode everything you need to continue into `requestState` - don't rely on any server-side memory of the first call.
  - **Protect `requestState` as untrusted client-echoed input:** wrap it in AEAD (e.g. AES-256-GCM or XChaCha20-Poly1305) with rotating server keys (`kid`), or HMAC-SHA256 only if non-secret. Never emit raw unsigned JSON.
  - **Bind continuation context:** include the authenticated caller `sub`, the target `tool` name, and a short `exp` TTL inside the authenticated payload, and verify all three on resume (reject mismatches).
  - **Prevent replay on side-effecting resumptions:** include a single-use nonce (`jti`) atomically consumed in a shared store (Redis `SET NX` or DB unique row) before executing state-changing steps. Pure read-only resumptions may skip the nonce store.
  - One `InputRequiredResult` can batch an elicitation and a sampling request in a single round trip.
  - Sampling stays human-in-the-loop by design: the client picks the model, can edit the prompt, and can deny. Your server never sees API keys.

Deprecated primitives (Roots, server-initiated Sampling, Logging): see [MIGRATION_2026_07_28.md](MIGRATION_2026_07_28.md) for replacements and grace period.
