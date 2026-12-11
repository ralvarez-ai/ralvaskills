---
title: Move the coding-agents router mocks to renderAtRoute
priority: p3
section: coding-agents-benchmarks
topics:
    - tests
    - react
---
33 test files mock `@tanstack/react-router` directly (`vi.mock`). The test-designer method says to render under the real router with a helper (`renderAtRoute`) and assert the URL or output instead.

Start with the files that assert on the mock's call arguments, and check the shared helper in web/src/test before writing a new one.
