# ai-ux-designer (digest)

Agentic AI product UX: supervision, safety gates, streaming, steering, and context clarity.

## Always-on rules
- Supervision over raw chat: pair conversation with structured views, layout toggles (`Agent | Split | Focus`), prefill starters, and post-turn action chips.
- Modes & autonomy: separate Ask, Plan (manifest with scope toggles), Agent/Build, and Debug/Verify; pause with structured clarification cards when ambiguous; offer an autonomy dial.
- Risk-tiered HITL: low (silent + trace), medium (inline diff Accept/Revert), high (hard gate with exact payload and inline editing).
- Live traces: concise step rows, completed runs collapsed in `<details>`, prominent Stop, non-hijacking autoscroll (`Jump to latest`), adjacent citations.
- Steering & recovery: queue steering corrections mid-turn, 1-click turn-level Rewind, batch + per-hunk revert, explicit blocked banners.
- Context chips: removable pinned `@` chips separated from implicit context, context-budget cue, explorer sync using `ide-ui-designer` §3 badges (`A`, `M`, `REF`, `FAIL`).

## Hard constraints
- Treat all model output as untrusted: no raw HTML, allowlist `https:`/`mailto:` only (block `javascript:`/`data:`), block or CSP-restrict external Markdown images (`img-src 'self'`), and disable auto-unfurl.

Full guide: invoke the ai-ux-designer skill.
