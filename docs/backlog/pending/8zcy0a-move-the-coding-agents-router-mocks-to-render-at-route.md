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

Status (2026-12-12): the count is 42 files that mock @tanstack/react-router, not 33. Not started. Four route test files (web/src/routes/*) have unrelated unstaged edits owned by someone else; leave them out.

Status (2026-12-12, wave 1): two commits landed on feat/label-required (40bb70ad, 2c3736df). Router mocks are down from 42 to 33 files; 32 still mock the router. The remaining files need renderAtRoute to take path and url per file and support rerender. Four web/src/routes files belong to another owner and are skipped.
