---
title: Use tsc -b in the sweep, and say so in the skill
priority: p1
section: test-designer
topics:
    - skill
    - typecheck
---
The first `tsc --noEmit -p .` run in the coding-agents web repo reported exit 0 while its sources were broken: that config checks almost nothing. `tsc -b` (the project's typecheck script) is the real check. A lint-level parse error also slipped through once.

Action: Add to test-designer RECIPES and the sweep procedure: run the project's typecheck script (`tsc -b` or equivalent) and lint, never a bare `tsc -p`.

Acceptance: The sweep procedure in the skill names the project's typecheck script, and the recipe uses it.
