---
title: Replace the remaining model casts in web tests with builders
priority: p1
section: coding-agents-benchmarks
topics:
    - test-data
    - typescript
status: done
---
About 110 casts remain in web test files: `as unknown as` and `as <Model>` for EvolutionReplay (23), RunUsage, TaskResult, Dataset, Run, SampleRunSummary, DatasetBest and Gate. Each hides missing required fields, the same way the Job casts did (the Job builder found 23 required fields the casts skipped).

Action: Add builders for each model in src/test/builders.ts, typed from src/api/types.ts. Fixtures that come from JSON files are assigned to the model type, not cast. Use the bracket-aware conversion from the job-builder commit, with a word boundary on the type name.

Acceptance: No `as unknown as` or `as <Model>` left in web test files except DOM types (HTMLElement, DOMRect). `tsc -b` and lint pass, and the changed test files pass.

Outcome (2026-12-12): explicit casts in plc-workbench web tests removed (51 files, commit 158b4d5). Four casts kept with reasons: useVarsSplit partial mouse event, thread Omit spread, and browser-side casts inside page.evaluate.
