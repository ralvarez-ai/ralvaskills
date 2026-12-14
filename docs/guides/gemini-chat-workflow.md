---
status: active
project: ralvaskills
date: 2026-12-14
related: [backlog/active/gm3k9p-document-gemini-chat-workflow-github-remote-mcp-scheduled-act.md, backlog/pending/b00csq-decide-the-private-source-for-estate-specific-skills.md, backlog/pending/k3r9wd-verify-the-converted-mockups-and-the-new-family-credit.md]
---

# Gemini Chat Workflow: Remote MCP, Scheduled Actions, and Canvas Handoff

## When to use

Use **Gemini Chat** (`gemini.google.com` and mobile) to offload non-code work — GitHub triage,
Scheduled Actions, remote read-only queries, early UI/Canvas exploration, and brand copy — so local
OpenCode coding sessions keep their context and prompt cache focused on repository changes.

## 1. GitHub Remote MCP + Scheduled Actions

1. **Create a dedicated GitHub OAuth App** for Gemini Connected Apps (`gemini.google.com` ->
   Custom Apps / Connectors -> Additional settings -> Show more -> Client ID + Secret).
2. **Start read-only:** point the connector to `https://api.githubcopilot.com/mcp/readonly` so
   triage and summary prompts cannot mutate repositories by accident. Switch to
   `https://api.githubcopilot.com/mcp/` only on a separate connector when issue/PR comments are
   explicitly wanted.
3. **Pair with Scheduled Actions:** configure recurring Gemini Scheduled Actions for morning PR/issue
   triage, stale branch checks, or backlog summaries.
4. **Internal remote MCPs (`ralvagym`, `ralvafi`, `ralvadocket`):** register pre-registered OAuth
   clients in `ralvapass` (`ralvapass oauth resource` / `ralvapass oauth client`), paste Client ID +
   Secret under Additional settings, and prefer `/mcp/readonly` for Scheduled Actions and Q&A.

## 2. Gemini Canvas → `mockup-architect` Handoff

1. **Explore in Gemini Canvas:** iterate rapidly on information architecture, flow, and interactive
   HTML/React prototypes from desktop or mobile.
2. **Freeze/port chosen concepts locally:** once a concept is selected, convert it in the target
   repository using `mockup-architect`:
   - Place the proposal under a dated `mockups/` folder and register it in the gallery index.
   - Replace ad-hoc CSS with `@ralvarez-ts/tokens` variables and mount `pv-bar` (palette, corners,
     accent, mark variants persisted in `data-*`, `localStorage`, and `?query`).
   - Run the verification gates before sign-off: parser check, axe-core (`0` violations across
     variants), and 390 px / 1440 px light+dark captures.

## 3. Mirroring Generic `SKILL.md` Skills Safely

- **Public generic skills (`ralvaskills/skills/**`):** skills with zero private business, client,
  or infrastructure details (such as `feature-planner`, `ui-ux-architect`, `web-app-planner`,
  `unslop`, `demo-script-designer`, `ml-explainer`) can be mirrored directly into Gemini Chat Gems /
  Skills alongside `rsk` installs.
- **Private skills (`@ralvarezdev/skills`, `@repuestos-edge/skills`):** keep private estate workflows
  and business brand rules (like Repuestos Edge) in their private skill repositories (`b00csq`).
  Never copy private project names, prices, customer data, or internal URLs into `ralvaskills/skills/**`.

## Troubleshooting

- **Connected App fails OAuth discovery:** verify `/.well-known/oauth-protected-resource` returns
  `200 application/json` (not `200 text/html` SPA HTML or `302` Cloudflare Access redirect) and
  `401` includes `WWW-Authenticate: Bearer resource_metadata="..."`.
- **Handshake fails:** verify the remote MCP server keeps `2025-11-25` handshake compatibility
  alongside `2026-07-28`.
