---
title: Record the 2026-12-27 backlog sweep state
priority: p2
section: ralvaskills
topics:
    - sweep
    - backlog
---

Durable state record for the multi-repo backlog sweep across
`/home/ralvarezdev/Dev/active/{libraries,projects}` (phases: A autonomous code/test
items, B dirty-tree follow-ups, C owner-gated). Continuation sessions start here:
the working session's context was compacted on 2026-12-27 and the original Phase-A
item list was not persisted anywhere else.

## Landed 2026-12-27 (all GPG-signed, local only, nothing pushed)

- ralvaskills `2669a9e` — backlog `skc1an`: 13 studio origins still pre-transfer
- ralvaskills `b58d7ed` — `ted26f` update: st-corpus pin done, ui ChartDataTable deferred
- st-corpus `f1ca7ac` — `golangci-lint = "2.16.0"` pin in `mise.toml` (was unset,
  falling back to the global 2.15.0 shim); `mise exec -- task lint` runs 2.16.0, 0 issues
- vtitan `b6a60f40` — deviation root-cause diagnosis in
  `docs/backlog/pending/vt-deviation-recovery-budget.md` (clockwise corner-tracking
  divergence on a static path; 150-step budget correctly detects it)
- scada-kit — `origin` re-pointed to `ralvarez-studio/automation-labs-scada-kit`
  (git config only; `ls-remote` + `fetch` verified, `HEAD == origin/main == cf165ca`)

## Blocked / owner-gated (recorded, do not action autonomously)

- vtitan x4 (`vt-deviation-recovery-budget`, `vt-obstacles-blind-sign-discovery`,
  `vt-obstacles-challenge-collisions`, `vt-obstacles-sign-reengagement`) — need
  controller redesign, perception debugging, or the 256-case corpus eval; all four
  already carry Progress notes (2026-12-26/27)
- `wro-fe-2027` `4exryk` — entirely inside untracked user WIP (design doc,
  `tests/concept.test.ts`, `src/robot/`, Concept scene parts)
- `ralvagym` `tp7p71` — axe gate green 2026-12-26 (0 violations); Playwright e2e
  needs a live stack + PAT-seeded credentials (`seed-demo.mjs --token`,
  `E2E_EMAIL`/`E2E_PASSWORD`) + root for WebKit deps

## Parallel activity — do not touch (observed 2026-12-27 late)

- Repo-audit workstream (`/tmp/opencode/repo-audit-2026-12-27/`, 25 read-only
  subagents, `distribute.py`) is distributing theme items into repo backlogs:
  autoplc x6 (incl. p0 `c8p7rk` hardcoded credential), repuestos-edge-brand x4,
  claude-design x1, ralvaskills x6.
- autoplc is mid-fix on `c8p7rk` (untracked `src/autoplc/common/secrets.py` +
  `tests/test_secrets.py`, backlog item rename in flight). Stay off it.
- ralvaskills carries 6 untracked audit items (`5kv8tc`, `5t2pg4`, `kkkmxy`,
  `m3waxe`, `rb1jzv`, `wrp32m`) and a dirty `docs/backlog/project.md`. Never stage
  them; commit with explicit pathspecs only.

## Remaining

- Phase-A minor cleanups: re-derive from clean repos (dirty:0) with pending items.
  Survey candidates: `ralvarez-kt/{charts,compose,identity,shared}`,
  `ralvarez-ts/{charts,tokens}`, `ralvacommerce`, `ralvamedia`, `git-hooks`, `zed`,
  `finance`, `automation-labs-snap`. Skip any repo showing parallel-agent edits.
- Phase-B dirty-tree follow-ups only where they do not collide with WIP.
- End-of-sweep verification per repo touched: `git diff --cached --name-only` empty,
  `git log -1 --show-signature` valid, backlogs updated; report
  closed/progressed/skipped/blocked and repos ready to push. Never push.

Update 2026-12-29 (state delta):

- Library migration: `explainers`, `iec-st-lsp`, `plcopenxml`, `plcopenxml-py`, `plcopenxml-ts`, `plc-memories`, `busbar`, `busbar-py`, `plcruntime`, `scada-kit`, `st-corpus`, `blackboard-py`, `idebridge`, `plc-platform-py` now live under `libraries/ralvarez-studio/`; `blackboard` moved during this check. Still queued in `projects/ralvarez-studio/`: `planttalk-components` (plus the owner-held `plc-platform`). Active item: `bj7pv7`.
- Publication: `ralvabacklog` is PUBLIC; `ralvarez-go/identity`, `notifier`, `fx`, `kt/shared`, `ts/tokens`, `ts/charts`, `apis/contracts` (private by decision) and the earlier waves are settled; `ralvarez-ts/ui` is the last open private-vs-public decision; `ralvafi` has 3 unpushed commits.
- Estate pin sweep 2026-12-29: about 96 repos carry an unpushed `chore(tooling): upgrade rbg/rsk pins and skills` commit (rsk 3.11.0 + refreshed skill locks); no push was made.
- Backlog/audit updates: the 2026-12-27 audit items were progress-annotated; `m3waxe` is still open (digest still hardcodes 3 skill folders); `q7m2xd` was corrected to the 4000-token budget (92/111 checkouts over); new items were added for the landing `og:image` duplicate, the pin-sweep push, notifier README, brand-kit/ralvarez.dev LICENSE, tokens/charts Dependabot critical alerts, ui publication, and the repuestos-edge lightningcss notice.
- Parallel activity: another active session is moving backlog items and repos (`backlog-sync` worktrees, logo work, blackboard move); re-check `git status` and paths before touching any repo. `vtitan` is archived as `~/Dev/archived/projects/teamvoltimor/vtitan.zip` (the ROS 2 note is moot).
- Continuation prompt lives in the session reply of 2026-12-29; start from this item plus `ymr61y`, `whfkvz`, `9m3rtc`, and the new items above.
