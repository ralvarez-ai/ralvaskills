---
title: Decide how to land the ralvafi sweep branch
priority: p2
section: ralvafi
topics:
    - tests
    - git
---
Seven sweep commits sit on test/sweep-sleeps (migration and in-memory helpers, the sleep removals, and the WithClock store option). The branch was created because master is the default branch. Nothing is pushed.

Decide: merge to master, or open a PR for review. The gRPC e2e failure (see p6t3qf) should be settled first.

Status (2026-12-12): still open. test/sweep-sleeps has 9 sweep commits and 2 more from the r7xq3m fix (769ec9e2, 1e607fe2); the gRPC e2e failure is fixed, so the prerequisite is met. Decision needed: merge to master or open a PR.

Status (2026-12-12, wave 1): still open. test/sweep-sleeps now has commit c3399fec on top of the earlier sweep commits. Decision still needed: merge to master or open a PR.

Status (2026-12-14): still open. `f0zdx5` (Go notifier/store sleeps) is now closed; 7 non-sweep commits also landed on `test/sweep-sleeps` (`a6b611a0..fe050d9c`), leaving the branch 19 ahead / 1 behind `master`. Decision still needed: merge to master or open a PR.

Status (2026-12-14, TS sleeps): commits `21d64263` and `1dfa1ced` replaced the 3 remaining TS `setTimeout` test waits (`limiter.test.ts`, `client.test.ts`, `netWorthVersioned.test.tsx`; full web suite 234 files / 1,292 tests pass). Decision still needed: merge to master or open a PR.
