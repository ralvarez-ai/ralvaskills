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

## Outcome 2026-12-17

Done in the working tree (test-designer 1.6.2): RECIPES section 8 runs the project's own typecheck script (`tsc -b`/`pnpm typecheck`, never a bare `tsc -p`) and lint; SKILL section 10 procedure step 7 and the review checklist name the same. Publish needs the registry index regeneration and a push.
