---
title: Decide the ExploreGraph layout change behind the 500-program threshold
priority: p2
section: coding-agents-benchmarks
topics:
    - production
    - performance
---
The ExploreGraph "above 500 programs" test takes 413 ms alone because ExploreGraph.tsx:47 runs layoutExplore for every program before the branch that shows a table only for more than 500. The layout is wasted work on that branch. Moving the layout behind the threshold is a production change, so it needs approval.

Related: d5lm7r (slow suites) and v6jkgt (tests that fail under load).
