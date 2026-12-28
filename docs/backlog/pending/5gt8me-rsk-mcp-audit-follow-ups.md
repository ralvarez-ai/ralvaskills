---
title: rsk MCP audit follow-ups
priority: p2
section: ralvaskills
topics:
    - mcp
---
Follow-up of the MCP audit in ~/Dev/active/projects/ralvarez-ai/ralvaskills/docs/reviews/2026-12-20-rsk.md.

## Recommendation
1. Dedupe batch input schemas with `$defs`/`oneOf`.
2. Trim tool descriptions.
3. Add the `setup-project` prompt (optional).
4. No merges, no new resources.

Status 2026-12-20: Added the `setup-project` prompt (`internal/mcp/prompt.go`, registered in `server.go`) and trimmed the repeated trust flow in `add_source`. Remains: `$defs` dedupe is a proposal only (the SDK infers schemas from Go structs).

## Second pass: advanced capabilities (2026-12-20)

| capability | current state (file:line) | worth adding? |
|---|---|---|
| Tool annotations | Present on all 9 tools: reads via `ReadOnlyAnnotations`, writes via `WriteAnnotations` (tools.go:87, :96, :109; sources_tools.go:109, :121, :144, :165, :176, :202). install_skills also sets the Claude Code interaction meta (tools.go:111). | No - complete. |
| `notifications/tools/list_changed` / deferred loading | None; the tool set is fixed per process (server.go:81-92; tools.go:80-114). | No - 9 tools fit the context budget. |
| Structured output | No explicit `outputSchema`, but typed handlers (tools.go:116, :134; install_tool.go:43) make go-sdk infer the schema and fill `structuredContent` plus a JSON text fallback (go-sdk mcp/server.go:410-412, :493). | No - already emitted; the text copy is the spec's fallback. |
| `resource_link` blocks | None; profile output is one large text result (tools.go:40-50). | No - no matching resource to point at. |
| Resource subscriptions | None; `rsk://catalog` and `rsk://sources` are static registrations (resource.go:31, :74). | Low - sources/trust change rarely and the stdio process is short-lived. |
| MRTR | None. Install approval is a client permission, not elicitation (install_tool.go:20-25, :43-65). | No - an elicitation would double-prompt. |
| `notifications/progress` | None. install_skills resolves/clones over the network (install_tool.go:43-65); scan_source walks directory trees (sources_tools.go:137-158). | Yes - when `_meta.progressToken` is present. |
| Roots | Not used; deprecated in 2026-07-28. | No - recommend against. |

- Highest value: progress on `install_skills` and `scan_source` - emit `notifications/progress` while the network or tree walk runs; the final result stays in the tool result.
- Everything else is either already present (annotations, structuredContent) or wrong for this server's scale (list_changed, subscriptions, MRTR, roots).
