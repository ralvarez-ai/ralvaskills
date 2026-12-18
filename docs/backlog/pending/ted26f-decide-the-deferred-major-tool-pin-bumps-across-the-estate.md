---
title: Decide the deferred major tool-pin bumps across the estate
priority: p3
section: ralvaskills
topics:
    - tooling
    - mise
---

The 2026-12-17 sweep deferred major pins by policy; re-audited 2026-12-18 against live `mise.toml`: **52 rows /
23 repos actionable**. The original 277-row / 102-repo list shrank: 97 rows are pnpm/uv that are not pinned locally
(those repos inherit the global chezmoi `~/.config/mise/config.toml` pin, out of scope) and 10 rows already landed
in wave 3b.

**Family decisions (2026-12-18), all adopted where the gate was green:**

- trivy 0.70/0.72→0.77 — **adopt** (6 repos green)
- goimports + deadcode 0.53→0.54 — **adopt** (7 repos green)
- uv 0.9/0.11/0.12→0.13.17 — **adopt** (6 repos green, no `uv.lock` rewrites)
- pnpm 9/10/11→12.29.0 — **adopt** (6 repos green; pnpm 12 consumes the existing lockfile, zero migrations)
- node 22→26 / 22.14.0→26.15.1 — **adopt** (go-vanity, uns-thesis green)
- ruff 0.16→0.17 — **defer** (openhands-plc red identical on 0.16 and 0.17, 1413 errors; blocked by pre-existing
  ruff debt, not the bump)

16 commits landed 2026-12-18 (5 Go libs, 4 Python, 3 pnpm/node, 4 mixed), all GPG-signed, `mise.toml` only.

**Still blocked (not the bump's fault):** 37 repos hold uncommitted mise bumps behind proven pre-existing reds
(118 defer rows); re-visit when other sessions' WIP settles. New blockers found today: `ralvarez-ts/ui`
(pre-existing biome debt, `packages/charts/src/adapters/ChartDataTable.tsx:29,32` noArrayIndexKey — pnpm 12 itself
verified safe there), `automation-labs-scada-kit` (foreign dirty `ci.yml`), `uns-platform` (terraform 1.15.8 404
upstream, `mise.toml:17`; bump patch saved at `/tmp/opencode/uns-platform-bump.patch`). The golangci-lint 2.16.0
gosec calls stay open per repo: G125 `ralvapass internal/probe/probe.go:82`, G301 `m2p internal/chromium.go:193`,
`converter.go:153`, `native.go:60`, G302 `ralvaskills internal/manifest/exclude.go:55`, `internal/tool/claude.go:211`.
The global chezmoi pins (node 26.14→26.15.1, pnpm 11→12, uv 0.12→0.13) await the same calls.

Lists: `~/Dev/major-sweep-2026-12-18/refreshed-defer.json` (52 actionable rows) and
`~/Dev/sweep-2026-12-17/mise-bump-plan-v2.json` key `defer` (original 277). Done when each family has a
keep-or-adopt decision recorded here and the adopted ones are applied repo by repo with the usual `task check` gate.