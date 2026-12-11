---
title: Add tests where a suite is too thin to trust
priority: p3
section: thin-suites
topics:
    - coverage
---
kaucrow (19 files for 79 sources), ralvaledger (6 for 8), ralvarez-go finance (15 for 31), repokit (3 for 5), stylekit (2 for 1), charts (7 for 12), tokens (3 for 5). Low counts, not too many.

Action: For each repo, cover the logic that changes most (by git log) first. Do not add tests for generated or trivial code.

Acceptance: Each repo's changed-most files have a logic test.
