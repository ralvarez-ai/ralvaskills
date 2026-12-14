---
title: Triage the slow coding-agents suites that time out under load
priority: p2
section: coding-agents-benchmarks
topics:
    - tests
    - flakes
---
In the full web run, 5 failures in 4 slow files (ExploreGraph, LineageTable, LaunchEvolutionForm, RunTaskTable) hit load timeouts. Each passes alone (90/90). The sweep did not raise any timeout.

Triage first (test-designer section 9): hidden wait, shared state, ambient time, real race, or environment. Related: v6jkgt (fix two tests that fail under parallel load).

Status (2026-12-12): the elapsed-time assert in LineageTable.test.tsx is removed (dab0f926, the one suite that measured time). The other three suites are not triaged yet; the baseline run had 5 load timeouts. Related: v6jkgt.

Status (2026-12-12, wave 1): ExploreGraph cause found: ExploreGraph.tsx:47 runs layoutExplore before the >500 branch. The fix is a production change, filed as e9ms2w. EvolutionOverview's findBy (about 310 ms alone against 1 s) is not yet triaged.
