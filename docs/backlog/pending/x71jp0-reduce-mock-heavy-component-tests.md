---
title: Reduce mock-heavy component tests
priority: p2
section: ui-release
topics:
    - mocks
    - typescript
---
68 test files use vi.mock or vi.fn and 51 assert on call counts. It is the shared component library, so the coupling reaches every app.

Action: Start with the files that assert calls on their own modules. Use shared mock helpers for repeated stubs and assert on rendered output.

Acceptance: Own-module mocks fall to the boundary cases only, and the library suite is green.
