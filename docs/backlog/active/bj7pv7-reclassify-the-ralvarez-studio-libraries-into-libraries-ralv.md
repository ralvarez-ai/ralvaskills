---
title: Reclassify the ralvarez-studio libraries into libraries/ralvarez-studio
priority: p1
section: lib
topics:
    - migration
    - libraries
---
Move the studio library clones from `~/Dev/active/projects/ralvarez-studio/`
to `~/Dev/active/libraries/ralvarez-studio/<name>`, one repo at a time, each
owner-confirmed, with a safety-net backup and both GitHub mirrors pushed to
parity.

Standing rule (owner, stated 3x): MOVE the whole folder, never a fresh clone.
`.venv`, `.codegraph`, `.agents`, `.claude`, `.opencode`, untracked and
gitignored content travel with the clone. After the move: `mise trust` at the
new path; rebuild Python venvs on mise Python 3.15.3, never uv's 3.15.0b3
beta (mypy 2.4.1 segfaults, exit 139); run the repo's gates; push both
mirrors (origin + automation-labs) with tags and live branches; verify
`ls-remote` parity; append to the backup SHAS.txt and the continuation note.

Never touch user commits/branches, never force push, never delete or move
without approval. Leave the user's dirty WIP unstaged. Lint fixes are
behaviour-preserving, in their own commit, proven pre-existing vs
merge-introduced.

Done (2026-12-28), all pushed, mirrors identical:

1. busbar (Go) — merge fd1cf33 + lint fixes 1235a91/c8dbf02; projects clone
   retired to the backup dir.
2. busbar-py (Py) — merge ff41796 + lint c09a9fc; 499 tests; retired.
3. plcruntime (Go) — fresh clone 1f04f0f (no pre-existing libraries clone);
   lint fix; 11 packages ok.
4. plc-platform-py (Py) — MOVE ae36b2b; venv rebuilt on 3.15.3; lint fix;
   50 tests; second mirror ralvarez-studio/automation-labs-plc-platform-py
   created private via the API.
5. blackboard-py (Py) — MOVE 55e62aa (branch master); 606 tests; venv rebuilt
   on 3.15.3; live branch release/v0.1.1 copied to origin.
6. idebridge (Go) — MOVE 4908f99 + lint fix 46c5ce3: 27 pre-existing findings
   across the four modules fixed behaviour-preservingly (task lint aborts at
   the first module, which masked the server/agent ones); gates lint 0 issues
   + test:capped 29 packages ok.
7. st-corpus (Go) — MOVE 5ad8309, no lint fixes needed; origin is the personal
   old-name repo ralvarezdev/automation-labs-st-stdlib, fast-forwarded 6
   commits + tag v0.1.0; gates task check green (pinned golangci-lint 2.16.0
   resolves via `mise exec`, bare PATH hits a stale 2.15.0 dir).
8. plcopenxml-py (Py) — MOVE 869eddb; venv rebuilt on 3.15.3; 3 lint findings
   (PTH123 x2, D103) in scripts/bake-diagram-bg.py introduced by unpushed wave
   commit 8a6ba5c, fixed by copying the lint-clean busbar-py shared baker;
   pushed ac8cfce..869eddb to both mirrors (origin =
   ralvarez-studio/automation-labs-plcopenxml-py), 7 tests pass.
9. plcopenxml-ts (TS) — MOVE 63cd3bb; 6-commit ff push d01a75f..63cd3bb to
   both mirrors; pnpm node_modules symlinks survived the move; committed HEAD
   gate-proven clean (lint 0, typecheck 0, 13 tests) — the only `task check`
   failure is the user's dirty opencode.json WIP (biome format conflict), left
   untouched; owner decision pending on that WIP.
10. plc-memories (Go) — MOVE 01d6ed6, no lint fixes; gate memcheck green;
    origin is the personal-namespace repo ralvarezdev/automation-labs-plc-memories
    (not studio org), ff'd 6 commits + tag v0.1.0; mirrors identical.
11. plcopenxml (Go) — MOVE 2fd2f08, no lint fixes; gate vet+race-test green;
    4-commit ff push 224976e..2fd2f08 to both mirrors (standard convention);
    0 dependents in the estate graph, moved on owner's explicit choice.

scada-kit (TS) was already in libraries/ — no move needed.

Remaining queue (in projects/ralvarez-studio/, owner confirms each before the
move): iec-st-lsp, blackboard
(1 dependent each); planttalk-components (>=1 direct import; worktrees need
care: biome/preview-all/select-escape + preservation branch
wip/overnight-docker-refresh-20261209); explainers (0
dependents — verify before moving).

Backups: `~/Backups/<name>-migration-2026-12-28/` (SHAS.txt). State records:
`~/Backups/sweep-records-2026-12-27/continuation-2026-12-28.md`.

Not in the queue: projects/ralvarez-studio/automation-labs-plc-platform (Go,
1.7G, 39 dirty, 2 stashes, 5 local branches — untouched, owner handles).
