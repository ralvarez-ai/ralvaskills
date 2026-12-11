---
title: Run the test audit on the registry's own test suite
priority: p3
section: ralvaskills
topics:
    - review
---
The registry (Go CLI and skills) has 96 test files with no sleep or mock signal found in the first pass. It has not been reviewed for duplication or fixtures.

Action: Run the scan in test-designer RECIPES section 7 and the Go checks in LANGUAGES.md. Fix only what the signals show.

Acceptance: A short review note exists, and any fix is a separate change.
