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
