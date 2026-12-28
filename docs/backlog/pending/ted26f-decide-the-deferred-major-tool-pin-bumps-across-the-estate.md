---
title: Decide the deferred major tool-pin bumps across the estate
priority: p3
section: ralvaskills
topics:
    - tooling
    - mise
---

The 2026-12-17 sweep deferred major pins by policy; re-audited 2026-12-18 against live `mise.toml`: **52 rows / 26 dirs** (23 repos + 3 excluded `agents4plc-harbor-*` worktrees). The original 277-row / 102-repo list shrank: 97 rows are pnpm/uv that are not pinned locally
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

16 commits landed 2026-12-18 (5 Go libs, 4 Python, 3 pnpm/node, 4 mixed) adopting **33 of 52 rows**, all
GPG-signed, `mise.toml` only.

**Remaining 19 of 52 rows (not the bumps' fault):** 6 rows sit in the 3 excluded `agents4plc-harbor-*`
worktrees. The other 13 rows / 7 repos are blocked by pre-existing causes: `uns-platform` (terraform 1.15.8 404
upstream, `mise.toml:17`; bump patch saved at `/tmp/opencode/uns-platform-bump.patch`), `openhands-plc` (1413 ruff
errors identical on 0.16 and 0.17, plus uv), `openevolve-plc` (mypy), `st-corpus` (golangci-lint shim unset),
`scada-kit` (foreign dirty `ci.yml`), `ui` (biome debt `ChartDataTable.tsx:29,32` noArrayIndexKey — pnpm 12 itself
verified safe there), `homelab` (ask-first). The original 277-row plan also left 118 rows in 37 dirty repos from
the 2026-12-17 scope; re-visit when that WIP settles. The golangci-lint 2.16.0
gosec calls stay open per repo: G125 `ralvapass internal/probe/probe.go:82`, G301 `m2p internal/chromium.go:193`,
`converter.go:153`, `native.go:60`, G302 `ralvaskills internal/manifest/exclude.go:55`, `internal/tool/claude.go:211`.
The global chezmoi pins (node 26.14→26.15.1, pnpm 11→12, uv 0.12→0.13) await the same calls.

**Resume (2026-12-18), in order:** 1) re-check the 37 dirty repos for settled WIP and land their deferred rows;
2) `st-corpus` — set a golangci-lint version in `mise.toml` (shim unset); 3) `uns-platform` — repin terraform off
the 404-ing 1.15.8 (bump patch saved); 4) `ui` — fix `ChartDataTable.tsx:29,32` then land pnpm 12; 5) get the
pending calls: chezmoi global pins, homelab, ruff 0.17. Test-restructuring follow-ups from this sweep are tracked
separately: commit0-harbor#2kmhgd, vtitan#g2tqx1, finance#x4hk72, ralvaledger#kb8bj9 (all
closed or dropped 2026-12-18; see HANDOFF-PROMPT.md).

**Update 2026-12-18 (dependency-sweep session):** resume step 1 partially done — four repos'
dirty mise.toml rows landed via `chore(deps)` commits (the dirt was the bump itself, now
settled): plc-platform `7fe1b2a6` (go 1.27.5, golangci-lint 2.16.0, node 26.15.1, pnpm 12.29.0,
python 3.15.3, task 3.55.0 + 7 more), openplc `e311b16` (go/task/golangci-lint/buf + ci.yml
version match), autoplc-harbor `12f8447` (uv 0.13.17, harbor 0.28.0, task 3.55.0),
iec-diagrams `b501d6e` (node 26.15.1, pnpm 12.29.0, task 3.55.0). The `@pnpm/exe` +27
lockfile deltas found alongside are pnpm metadata, not dependency updates — left alone.

**Update 2026-12-27 (backlog sweep):** resume step 2 landed — `st-corpus` `f1ca7ac` sets `golangci-lint = "2.16.0"` in `mise.toml` (was unset, falling back to the global 2.15.0 shim); `mise exec -- task lint` runs 2.16.0, 0 issues. Resume step 4 (`ui` ChartDataTable) assessed and deferred: the three `noArrayIndexKey` findings (`ChartDataTable.tsx:29,32,36`) sit in the published `@ralvarez-ts/charts` library, rows carry no stable id (a real fix needs a row-identity product call — `row.join()` keys collide on duplicate rows — and `columns[cellIndex]` is `string | undefined` under `noUncheckedIndexedAccess`), and the step's second half (pnpm 12) is the owner-gated global chezmoi pin, so it is not a clean autonomous fix.

Lists were `~/Dev/major-sweep-2026-12-18/refreshed-defer.json` (52 rows / 26 dirs) and
`~/Dev/sweep-2026-12-17/mise-bump-plan-v2.json` key `defer` (original 277); both folders are gone, the updates above are the record. Done when each family has a
keep-or-adopt decision recorded here and the adopted ones are applied repo by repo with the usual `task check` gate.