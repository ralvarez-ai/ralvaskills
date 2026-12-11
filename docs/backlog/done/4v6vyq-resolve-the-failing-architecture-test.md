---
title: Resolve the failing architecture test
priority: p1
section: coding-agents-benchmarks
topics:
    - architecture
    - bug
---
src/architecture.test.ts fails: a feature reaches another feature's code outside its index.ts. It failed before the sweep started, and the suite has not been green since.

Action: Find the import it flags. If it is a real boundary violation, route it through the feature's index.ts. If the rule is wrong, fix the rule and say why in the test.

Acceptance: `pnpm exec vitest run src/architecture.test.ts` passes with no skip, and the full web suite is green.

Result: the flagged import was `features/runs/lib/harness.ts` reaching into `features/jobs/lib/budget`. `budgetText` is now exported from the jobs index, and the import goes through it. The architecture test and the typecheck pass.
