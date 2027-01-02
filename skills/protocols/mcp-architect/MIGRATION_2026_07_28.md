# MCP Spec Versioning & 2026-07-28 Migration

Companion to [SKILL.md §12](SKILL.md#12-versioning--deprecation).

- **Spec revisions are dated** (`2024-11-05`, `2025-03-26`, `2025-06-18`, `2025-11-25`, `2026-07-28`). Servers declare the version they support via the `MCP-Protocol-Version` header (per-request, since there's no `initialize` response to declare it in anymore - see [TRANSPORT.md](TRANSPORT.md#8-request-model---the-stateless-core)) and via the mandatory `server/discover` RPC.
- **SDKs lag the spec.** Pin your SDK and pin the spec target in [STACK.md](STACK.md); don't claim a spec version you haven't tested against. All four Tier-1 SDKs (TypeScript, Python, Go, C#) speak 2026-07-28 as of the stable release. For Go, pin the official SDK at v1.7.0+ (first 2026-07-28 tag; the module stayed on v1, no v2) - see [STACK.md](STACK.md).
- **Feature Lifecycle Policy is formal** ([SEP-2596](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2596)): three states - Active -> Deprecated -> Removed - with a minimum **twelve-month** window in Deprecated before a feature is eligible for removal (an expedited path exists for published security advisories, minimum ninety days). Check the deprecation registry before assuming a "removed" feature is actually gone.

## What's Deprecated as of 2026-07-28

Still works; twelve-month clock started at this release ([SEP-2577](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2577)):

| Deprecated | Replace with |
|---|---|
| Roots | Tool parameters, resource URIs, or server config |
| Sampling (server-initiated push) | Direct integration with your LLM provider's API, or MRTR (see [TRANSPORT.md](TRANSPORT.md#8-request-model---the-stateless-core)) for the in-band case |
| Logging (`notifications/message`) | `stderr` for stdio servers; OpenTelemetry for structured observability |
| Legacy HTTP+SSE transport | Streamable HTTP ([TRANSPORT.md](TRANSPORT.md#7-transport---streamable-http-first)) |
| Dynamic Client Registration (RFC 7591) | Client ID Metadata Documents (CIMD) - see [AUTH.md](AUTH.md) |

New servers shouldn't adopt any row on the left. If you're maintaining an existing server, budget the migration before the window closes rather than waiting for a forced removal.

## Other breaking/structural changes

- **Error code change:** "resource not found" moved from `-32002` to `-32602` in spec 2026-07-28 - grep your codebase for `-32002` and update it if you shipped against 2025-11-25.
- **Tasks moved out of core into an extension.** What shipped experimentally in 2025-11-25 as `tasks/*` core methods is now `io.modelcontextprotocol/tasks` - an opt-in extension negotiated via the new `extensions` field on `ClientCapabilities`/`ServerCapabilities`. The blocking `tasks/result` is gone, replaced by poll-based `tasks/get` plus a new `tasks/update` for client-to-server input; `tasks/list` is removed; task change notifications flow over `subscriptions/listen` rather than a held-open GET. If you adopted the experimental Tasks API, this is a required migration, not an optional one.
- **Extensions are a first-class framework**, not a one-off. `Tasks`, **MCP Apps** (interactive HTML UIs rendered in a sandboxed iframe, Final since January 2026), and **Enterprise Managed Authorization (EMA)** all ship as extensions under the same negotiation mechanism. If you're building something that doesn't fit tools/resources/prompts, check whether it belongs in an extension before proposing a core change.
- **Don't break tool schemas in-place.** Adding optional fields is safe. Renaming, removing, or changing types is breaking - add a new tool and deprecate the old (`description` prefixed with `[DEPRECATED]`).
