---
title: Finish the comment-hygiene sweep across the active repos
priority: p2
section: comment-hygiene
topics:
    - comments
    - cleanup
    - multi-repo
---
State as of 2026-12-16 evening. The audit lives in `skills/quality/comment-hygiene`
(`audit_comments.py` for Go/Python, `audit_comments_ts.mjs` for TS/TSX), now 0.4.2 with
`strip_separators.py` for decorative separator runs.

Done:
- MOVE pass: 0 move findings left in vtitan, busbar, plc-platform, uns-platform, mando,
  openhands-plc, openevolve, autoplc, openplc, explainers, apiatlas, plc-research, busbar-py,
  benchmarks and the other small repos. Long rationale moved to docs/, or reduced to a
  pointer when the cited ADR already held it.
- Separator sweep: 3,399 lines in tracked files at the start, 112 left - ASCII art,
  box-drawing inside string literals, RST underlines in docstrings and two-character `──`
  prefixes, all deliberately skipped by the tool. It never touches directives, license
  headers, code lines, coding cookies or a mid-sentence `---`.
- comment-hygiene 0.4.2 is pinned in ralvaskills (refreshed with `rsk update`), and pinned
  in the canonical repos that lacked it: brand, claude-design, plcruntime, rtk, cv,
  agent-runtime-py. Worktrees were skipped on purpose.
- Baselines/gates: ralvarez-go/lib, automation-labs-busbar, -openhands-plc, vtitan.

Left:
- The separator edits in ~20 repos sit next to the operator's uncommitted work and are
  left uncommitted on purpose. Where the whole diff was the rewrite, it was committed.
- esbmc-st-oracle: 1 move finding in `src/esbmc_st_oracle/lanes.py`, which is dirty.
- agents4plc-harbor: its duplicated docstrings also live in -main-test, -release and the
  harbor-datasets backup; fix the canonical repo and skip the copies at the next rebase.

Done when: the dirty trees are committed and rescanned, and the last move in esbmc is handled.
