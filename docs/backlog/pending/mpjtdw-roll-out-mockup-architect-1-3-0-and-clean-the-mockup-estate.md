---
title: Roll out mockup-architect 1.3.0 and clean the mockup estate
priority: p2
section: ralvaskills
topics:
    - skills
    - mockups
    - maintenance
---
`mockup-architect` 1.3.0 is updated in the skill source (shared `mockups/_shared/vN/`, round README/status, lifecycle/pruning, full WCAG 2.2 AA verification, `scripts/check_mockups.py`) but has not been published or pulled into consumer projects; the installed cache is still 1.2.0. `tzzc6d` assumed per-copy pv-bar sync and is superseded by the shared-library approach.

Audit of active projects: 17 canonical repos hold 226.9 MB of mockups, plus 17 worktree copies holding 262.1 MB. Only ralvafi's 2026-12-14 round uses `_shared/v1`. Biggest cleanup targets: ralvasend (59.7 MB, 19 duplicate asset groups), ralvapass (44.4 MB, 15.4 MB canvas; local dirty files), ralvarez.dev (15.5 MB canvas), private-repo (15.2 MB canonical + 11 worktrees), kaucrow (4.7 MB `.vite` preview output), and missing root READMEs / galleries across several repos. Do not touch locally dirty trees without coordination.

Steps: publish/pin 1.3.0; clean worktree copies and build artifacts; add root README + round READMEs/galleries; compress or archive oversized canvases and prune unreferenced captures; seed `_shared/v1` in the active medium/large repos (ralvasend, ralvapass, ralvagym, ralvadocket, ralvarez.dev, kaucrow, benchmarks); run `check_mockups.py` on touched rounds.

Done when 1.3.0 is published/pinned, the first cleanup wave is done, active rounds use `_shared/v1`, stale worktree copies and caches are ignored or removed, and each touched round passes the static and browser checks.

State 2026-12-14 (first wave done, not closed):

- Published/pinned: `mockup-architect@v1.3.0` released and live in `registry/index.json`; every `.rsk/rsk.lock` in the 15 listed repos + ralvaskills + ralvafi is on 1.3.0. Publish commit: `4e15c3e`; CI Pages needed a `workflow_dispatch` rerun after a transient failure.
- Cleanup wave done: root READMEs, round READMEs/galleries, `_shared/v1` seeded in ralvasend/ralvapass/ralvadocket/ralvagym/ralvarez.dev/kaucrow/benchmarks/explainers/brand; canvases compressed in ralvasend/ralvapass/ralvarez.dev/kaucrow/benchmarks/openhands-plc/insiders; captures pruned/compressed; `.gitignore`s added; 13 per-repo items moved to `done/`; `tzzc6d` dropped as superseded.
- Remaining before Done:
  1. Dirty worktrees committed 2026-12-14 and cleaned (not pushed; details in benchmarks `p3hypj`): benchmarks 11 worktrees + both rename worktrees + two overnight worktrees; remaining worktree cleanup: remove the now-clean registered worktrees (e2echeck still has a broken `third-party/agents4plc-harbor/.git` gitfile in plain git status; rename worktrees have untracked `.opencode/`). `...-seam/` contains `agents/team/claude.py`, not empty.
  2. `ralvagym` `gttgsn`: `2026-11-12/` is still untracked and uncommitted (has README/index, 0 axe, favicon console only); decide commit/prune and move its local fonts/pv-bar to `_shared/v1`.
  3. Browser residuals: ralvasend 11-03/11-05 4/2 axe `target-size` in 390px zoomed preview; ralvadocket 11-04 `app-skin-proposal`/`views` 12 axe + 5 overflow; plcverif-viz 18 axe + 6 overflow; openhands 2026-10-19 7 axe; benchmarks 11-12/11-13/11-16 6/53/3 axe plus console/overflow; compressed canvases in kaucrow (30) and benchmarks (10) log SVG `{{...}}` console errors; ralvarez.dev 27-iframe and insiders 22-iframe galleries time out on `networkidle` (file:// smoke passes); brand 2026-12-13 432-variant explore sweep exceeds the time budget.
  4. Known baselines left untouched: whole-tree static errors in old frozen rounds of ralvasend/ralvapass/ralvagym/blackboard; kaucrow dirty `cosmos-preview/index.html` `/main.ts`; unrelated backlog validation errors in ralvaskills/apiatlas/blackboard/benchmarks/explainers/plcverif-viz/brand; ralvafi's 2026-12-14 round/review/Ledger work is the separate ralvafi prompt.
