# MCP Testing

Companion to [SKILL.md §13](SKILL.md#13-testing). Per-language in-process test skeletons in [RECIPES_PY.md](RECIPES_PY.md#testing---in-process-python) and [RECIPES_GO.md](RECIPES_GO.md#testing---in-process-go); Inspector commands in [RECIPES.md](RECIPES.md#9-testing---in-process--mcp-inspector).

- **MCP Inspector** (`npx @modelcontextprotocol/inspector`) is the canonical interactive tester. Visual UI for tools/resources/prompts; CLI mode via `--cli` for scripted assertions. Pin to >=0.10 to avoid CVE-2025-49596 (RCE in older versions); use a spec-2026-07-28-aware release when testing header-based routing and MRTR.
- **Use in-process test transports** (Python: `mcp.shared.memory`; Go: `mcp.NewInMemoryTransports`) for unit/integration tests; spin a real HTTP server only for transport-level checks (auth, header routing).
- **Test the explicit-handle pattern, not session state.** Since there's no protocol session ([TRANSPORT.md](TRANSPORT.md#8-request-model---the-stateless-core)), a stateful workflow test should call your server as if each request could land on a different instance - pass the handle explicitly, don't rely on in-memory state surviving between test calls.
- **Test MRTR round trips.** For any tool that can return `InputRequiredResult`, assert the retry-with-`inputResponses`-and-echoed-`requestState` path actually resumes correctly, including when the two calls are dispatched against separate server instances in a multi-replica test setup.
- **Test MCP Apps both ways** when a tool links a panel: call with and without `io.modelcontextprotocol/ui` and assert identical text/structured output ([MCP_APPS.md](MCP_APPS.md)).
- **Adversarial test cases mandatory** for tools that take URLs (SSRF), file paths (traversal), or user-controlled SQL/shell fragments (injection). At least one negative test per attack class.
- **Schema fuzzing:** feed `tools/call` random payloads against each tool's input schema. The server should always return a tool error or JSON-RPC `-32602`, never crash.
