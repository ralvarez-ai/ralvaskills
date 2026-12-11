---
title: Consolidate the run, task, job and sample helpers into builders
priority: p2
section: coding-agents-benchmarks
topics:
    - test-data
---
Local helpers are copied across files: `run` in 17 files, `task` in 12, `sample` in 7, `summary` in 5, `row` in 4, `show` in 4. The shapes differ per file, so some are different models and some are one test's shape.

Action: Move each helper that matches a generated model into builders.ts. Keep a helper local only when its shape is one test file's claim, and say so in a comment.

Acceptance: No two test files define a helper of the same name and shape. The helper count is recorded before and after.
