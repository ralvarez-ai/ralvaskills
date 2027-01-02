# MCP Apps Panels

Companion to [SKILL.md §3b](SKILL.md#3b-mcp-apps-panels---an-addition-never-the-only-path). Go implementation skeleton in [RECIPES_GO.md](RECIPES_GO.md#mcp-apps-panel-go).

MCP Apps lets a tool point at an interactive HTML panel (`ui://` resource, MIME `text/html;profile=mcp-app`, linked by `_meta.ui.resourceUri` on the tool). Many hosts will never render one: terminal agents and agent libraries advertise no `io.modelcontextprotocol/ui`. Design so both kinds of host are served:

1. **Without the extension the result is complete.** The `content[]` text says what the panel would show, and `structuredContent` carries every field. A host that ignores `_meta.ui` must still be able to act.
2. **With it the panel adds value.** It does something the text cannot do well: a diagram, a trend, a scannable diff, a live value, one place for a guarded action. If you cannot name what it adds, do not build it.
3. **The content does not depend on the host.** The text and structured output are byte-identical either way; the panel is a second view of the same result.
4. **Every capability stays reachable by a model-visible tool.** `visibility: ["app"]` hides a tool from the model, so reserve it for polls and refreshes the model never needs. An action reachable only through such a tool is lost to a host without panels.
5. **Guards belong to the server.** A confirm token or two-step flow lives in the tool, so the text path has it. The panel is the convenient way through the same guard, never the only one.
6. **Detect support from the request, not the session.** Under the stateless core there is no session to hold the initialize capabilities; the client capabilities arrive with each request (2026-07-28). Attach the `_meta.ui` unconditionally - a host without support ignores it - and use detection only to log which hosts render panels.
7. **Give a panel no network origin by default.** It talks to its server through the host; an empty `csp` is the norm, and a `connectDomains` entry needs a reason.

## Testing both paths

Call every tool with a client that advertises no extension and assert the result stands alone, then with one that does and assert the content is the same. Also assert no model-needed tool is `visibility: ["app"]`, that the panel resource reads with `text/html;profile=mcp-app`, and that its size stays under a budget.
