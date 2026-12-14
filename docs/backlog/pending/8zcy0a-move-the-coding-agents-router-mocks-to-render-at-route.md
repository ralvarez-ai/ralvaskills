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

Outcome (2026-12-14): 28 more suites migrated (c48d9a9c, bd758323, 72cdd1f4, 2bb2c483, 811740b1 on feat/label-required); `renderAtRoute` now returns the render result and a rerender that swaps UI through a subscribed slot, and takes an optional `validateSearch`. Router mocks 32 to 3, and the 3 left are the excluded owner files (JobPage, QueuePage, QueuesPage). tsc -b and oxlint clean; the 29 touched suites pass 267/267; full web run 4247/4248 (api.regrade.test.tsx passes alone, untouched cross-file flake).
