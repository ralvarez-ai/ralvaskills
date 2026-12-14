---
title: Remove the test sweep plan from the git history
priority: p2
section: ralvaskills
topics:
    - git
    - history
    - docs
---
The sweep plan was removed from the tree in `f882bee` (a copy is at `/tmp/opencode/test-sweep-plan-2026-12-11.md`), but it is still in 18 commits of this repo's history. Its earliest commit (`67c7398`) is already on `origin/main`, so removing it means rewriting history: every later SHA changes and all branches must be force-pushed.

Action: in a fresh clone (`git clone --no-local . /tmp/opencode/rw`), run `git filter-repo --invert-paths --path docs/plans/2026-12-11-test-sweep.md`, inspect the result, then swap it in and force-push once no other session is working in this repo. Never run the rewrite in the live checkout: `--force` can discard uncommitted work.

Acceptance: no commit in any branch contains the file, the remote matches, and the other sessions' work is preserved.
