---
title: 'Site build broken on main: gen-data greps removed mutatingAnnotations literals'
priority: p1
section: landing
related:
    - ralvaskills#ptgww4
---
The site build cannot run on main: commit 449739f (refactor(mcp): use shared tool annotation helpers) removed the `mutatingAnnotations("` literals from internal/mcp, but site/scripts/gen-data.mjs:118 still asserts on them ("expected exactly three mutating tools"). prebuild fails, blocking any landing refresh - the open landing SEO gaps (orphaned og:image pair, 199ch description, h1 run-on) cannot ship until this is fixed.

Fix: count the mutating annotations from the shared-helper shape instead (or derive the mutating-tool list from the tool definitions another way), keeping the assertion's intent. CI gap: check-site does not run the site build, so this broke silently - wire the site build (or at least gen-data) into CI. Effort: S each.

Done (2026-12-26): Verified `site/scripts/gen-data.mjs:118` already matches
`mcpserver.WriteAnnotations("` (`node site/scripts/gen-data.mjs` outputs
`catalog.json <- 81 skills, 15 bundles, 566 releases, 16 domains (rsk 3.11.0)`),
and added a lightweight `Site data check` (`node site/scripts/gen-data.mjs`) step
to the `go` job in `.github/workflows/check-site.yml` so Go MCP refactors catch
drift without needing `NODE_AUTH_TOKEN`.
