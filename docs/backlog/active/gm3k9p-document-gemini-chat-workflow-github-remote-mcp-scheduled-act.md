---
title: 'Document Gemini Chat workflow: GitHub remote MCP, Scheduled Actions, and Canvas-to-mockup handoff'
priority: p3
section: ralvaskills
topics:
    - mcp
    - skills
related:
    - ralvaskills#b00csq
    - ralvaskills#k3r9wd
---

Document the non-code delegation split between Gemini Chat (`gemini.google.com` + mobile) and local OpenCode sessions so coding sessions keep their context and prompt cache warm.

Scope:
- Wire GitHub's managed remote MCP (`https://api.githubcopilot.com/mcp/readonly` first, `/mcp/` when creating issues/PR comments) via a dedicated GitHub OAuth App in Gemini Connected Apps, paired with Scheduled Actions for recurring PR/issue triage.
- Define the Canvas-to-`mockup-architect` handoff: use Gemini Canvas for early layout/flow exploration and quick interactive HTML/React previews, then convert chosen concepts into `docs/mockups/` HTML with `@ralvarez-ts/tokens`, `pv-bar`, `freeze`, and axe/390px capture checks.
- Evaluate mirroring generic personal workflow `SKILL.md` skills into Gemini Chat Skills alongside `rsk` (`b00csq`) without leaking private project/business details into public `skills/**`.

Done when the workflow is written up under `docs/guides/` and one GitHub MCP triage + Canvas-to-mockup round-trip is verified.

Progress (2026-12-14):
- Documented the non-code delegation split, GitHub managed remote MCP (`api.githubcopilot.com/mcp/readonly` vs `/mcp/`) + Scheduled Actions, Gemini Canvas → `mockup-architect` handoff, and public vs private `SKILL.md` mirroring boundaries in `docs/guides/gemini-chat-workflow.md`.
- Remaining: verify one live GitHub MCP triage + Canvas-to-mockup round-trip in `gemini.google.com`.
