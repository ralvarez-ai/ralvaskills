---
title: Reduce call-count asserts and mock use
priority: p2
section: repuestos-edge-insiders
topics:
    - mocks
    - typescript
---
26 mock files and 45 call-assert lines. The e2e suite under web/e2e is separate and sound.

Action: Same pattern as ui-release: assert results and keep mocks at boundaries. Start with the top files by call-asserts.

Acceptance: Call-count asserts on collaborators fall, and the suite is green.
