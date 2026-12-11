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
