---
title: Clean up 3 leftover git worktrees (ui-qy21g1, wro-fe-2027-lint, ralvarez.dev-lint)
priority: p3
section: tech-debt
topics:
    - hygiene
    - git
---
Cross-repo audit 2027-01-01 found 3 non-studio git worktrees still sitting beside their primary repos:

- `libraries/ralvarez-ts/ui-qy21g1`
- `projects/ralvarez-apps/wro-fe-2027-lint`
- `projects/ralvarezdev/ralvarez.dev-lint`

(There are also 13 worktrees under `ralvarez-studio/`.)

Done when merged/obsolete worktrees are pruned via `git worktree remove`.

## Review & Progress (2027-01-01)
- All 3 worktrees are **dirty** — do not remove blindly:
  - `ralvarez-ts/ui-qy21g1` (`feat/landing-primitives` @ `e041a2b`): 2 modified backlog files (`5enjmw`, `86gvgv`)
  - `ralvarez-apps/wro-fe-2027-lint` (`lint/modernise-gate` @ `99101ab`): 1 untracked backlog file (`xrazjx`)
  - `ralvarezdev/ralvarez.dev-lint` (`lint/modernise` @ `10e5def`): 1 untracked backlog file (`k221y0`)

## Resolution (2027-01-01)
- Rescued backlog updates into primary repos (`ui` `6101d18`, `wro-fe-2027` `579b51a`, `ralvarez.dev` `2bccf49`).
- Removed all 3 worktrees cleanly (`ui-qy21g1`, `wro-fe-2027-lint`, `ralvarez.dev-lint`); their branches remain intact (`feat/landing-primitives`, `lint/modernise-gate`, `lint/modernise`).
