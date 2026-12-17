---
title: Finish the comment-hygiene sweep across the active repos
priority: p2
section: comment-hygiene
topics:
    - comments
    - cleanup
    - multi-repo
---
State as of 2026-12-16. The audit lives in `skills/quality/comment-hygiene`
(`audit_comments.py` for Go/Python, `audit_comments_ts.mjs` for TS/TSX), and
the per-item work list is `/tmp/opencode/move-analysis.md` (regenerated from a
fresh scan; `/tmp` may be wiped, the regeneration recipe is in the session
prompt). Note the counts differ from the 2026-12-08 inventory: the old one
reported 50,233 findings / 286 move (different roots and dedupe), the fresh one
is 14,132 tracked+deduped / 109 move (fingerprint-based table, 8 KEEP package docs).

Done:
- `/tmp/opencode/move-analysis.md`: every MOVE item in vtitan is fixed (0 move left,
  was 53 with dedupe); busbar and plc-platform moved rationale into docs.
- The four 2026-12-16 subagent passes are verified and committed: openhands-plc
  `309e0a5c` (not pushed, no upstream), mando `6cc1792`, uns-platform `b759206`,
  nine small repos `be7601d` (openevolve), `2fb8a12` (autoplc), `776cc57` (openplc,
  not pushed), `a7a2623` (explainers), `18a5b82` (apiatlas, not pushed),
  `1afa718` (plc-research), `85492c4c` (benchmarks), `5322eef` (busbar-py).
  esbmc-st-oracle was skipped (lanes.py dirty) and still has 1 move.
- Baselines/gates: ralvarez-go/lib, automation-labs-busbar, -openhands-plc,
  vtitan (`.rsk/comment-baseline.txt`, `task comment:check`).
- Separator comments stripped and pushed in ~35 repos (scada-kit, vtitan, mando,
  codex-atlas, explainers, ralvafi, ralvadocket, ralvarez.dev, insiders, ralvagym,
  claude-design x2, openevolve, ralvasend, kaucrow, planttalk-components,
  uns-platform, plc-workbench, contracts, plc-research, scan-recorder,
  benchmarks, iec-diagrams, plant-sim, autoplc, brand, blackboard, mcp-solver,
  coordination-trials, thesis, vtscada, cdg, identity, busbar-py x2,
  remote-claude-code, chezmoi, agent-runtime, scan-gate, lib, klevor,
  wro-fe-2027, home-wifi, ui, skills). The rewriter is `/tmp/opencode/sep_rewrite.py`:
  full-line comments only, separator run = 4+ of `-=_~*+#` or 3+ box-drawing
  chars adjacent to whitespace/edges, keep the label, delete separator-only
  lines, block-comment aware, skips files with uncommitted changes, never
  touches directives.

Not pushed on purpose (branch already had unpushed work): esbmc-st-oracle
`43dfc1d`, ralvapass `de5a784`, ml-lab `7a01a34`. busbar's projects copy
committed `ca21ae5` but the push was rejected (behind origin).

Still pending:
- ralvaskills itself has 3 separator comments in
  `skills/quality/comment-hygiene/scripts/audit_comments.py` - held because
  pushing `skills/**` publishes.
- agents4plc-harbor: unresolved merge blocks any commit; its duplicated
  docstrings live in the copies too (-main-test, -release, -dataset backup),
  fix the canonical one and skip the copies.
- plc-platform feature worktrees (-plugins, -trace, -mcp-apps): never edit
  them; the plan is a new branch from origin/main with the 11-18 feature
  commits cherry-picked, dropping the `.rsk` ones.

Done when: no MOVE-level comment is left in the active repos with clean files,
and every separator run in a comment is gone (or held back with a recorded
reason).
