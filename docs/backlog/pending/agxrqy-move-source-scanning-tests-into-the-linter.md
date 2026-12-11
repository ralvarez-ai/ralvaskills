---
title: Move source-scanning tests into the linter
priority: p2
section: coding-agents-benchmarks
topics:
    - lint-as-test
---
Six files scan source text and fail on a pattern (architecture, rawElements, evoStyles, overlayStyles, noArrowGlyph, styles): 53 cases that are lint rules written as tests.

Action: Port each rule to the project's linter where it can express it, or to one script run by `pnpm lint`. Keep only the behaviour the linter cannot see.

Acceptance: Each rule is enforced by lint: a temporary violation makes lint fail. Six test files are removed or reduced to behaviour.
