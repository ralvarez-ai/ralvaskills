---
title: Fix two tests that fail under parallel load
priority: p2
section: coding-agents-benchmarks
topics:
    - flaky
    - tests
---
EvolutionOverview.test.tsx ('say not recorded for the best program') fails on a missing `dt` label, and ExploreGraph.test.tsx ('shows only the table above 500 programs') hits the 5 s timeout. Both pass alone, so they are load-sensitive.

Action: Triage with the flake classes in test-designer section 9. Do not raise the timeout first: find the wait or the shared state, then fix it.

Acceptance: Both files pass in a full parallel run five times in a row.

Status (2026-12-12, wave 1): not reproduced in the full wave 1 run (413 files, 4248 tests passed). No timeout raised, no retry added.
