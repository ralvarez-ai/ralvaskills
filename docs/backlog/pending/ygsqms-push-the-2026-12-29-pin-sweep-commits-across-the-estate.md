---
title: Push the 2026-12-29 pin-sweep commits across the estate
priority: p2
section: ralvaskills
topics:
    - ops
    - rsk
related:
    - ralvaskills#whfkvz
    - ralvaskills#9m3rtc
---
The 2026-12-29 tooling sweep committed `chore(tooling): upgrade rbg/rsk pins and skills` (rsk 3.11.0 and the refreshed skill locks) in most repos, leaving about 96 checkouts one or more commits ahead of their upstream; none was pushed. `ralvafi` is 3 ahead (`217738be`, `2e0cbecd`, `22dbedb5`), `ralvaskills` is 1 ahead (`dbe10c3`), and `ralvarez-ts/ui` and `automation-labs-busbar` are 1 ahead instead of diverged.

Push per repo after owner confirmation, excluding repos with pre-existing dirty WIP or feature-branch commits, and leave branches/worktrees untouched. Record what is pushed and keep `whfkvz` (rollout debris) and `9m3rtc` (rsk rollout) in sync. Never push archived or read-only repos.
