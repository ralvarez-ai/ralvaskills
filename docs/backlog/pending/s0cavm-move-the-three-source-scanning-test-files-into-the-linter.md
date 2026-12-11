---
title: Move the three source-scanning test files into the linter
priority: p2
section: plc-workbench
topics:
    - lint-as-test
---
architecture, inlineCopy and noRawButtons tests scan source text (8 cases).

Action: Port to lint rules or one script wired into `pnpm lint`.

Acceptance: Each rule is enforced by lint and the three files are removed.
