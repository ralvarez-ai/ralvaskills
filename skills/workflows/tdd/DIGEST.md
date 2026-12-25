# TDD (digest)

Test-driven development with a red-green-refactor loop. Tests verify behavior through public interfaces, not implementation. Language-agnostic.

## Always-on rules
- Plan first: confirm the interface changes and the behaviors to test, prioritized. Get user approval on the plan.
- Vertical slices via tracer bullets: one test, run it in RED and confirm the expected assertion failure (never syntax/import/fixture errors), minimal code to GREEN, refactor while GREEN, repeat. For bug fixes, reproduce with a failing test first.
- Write only enough code to pass the current test. Do not anticipate future tests.
- Match test tier (`test-designer`): in-process logic tests with fakes for the fast TDD loop; real DB in the separate integration tier.
- Test names describe behavior (what), not implementation (how). Use the public interface only. A test should survive an internal refactor.
- Mock only at system boundaries: external APIs, time and randomness, sometimes the database or filesystem.
- Design for testability: inject dependencies, return results instead of side effects, keep the surface small.
- Refactor inside each cycle while GREEN (plus a final cross-slice pass): extract duplication, deepen shallow modules, introduce value objects, apply SOLID where natural. Run tests after each step.
- Per-cycle checklist: verified RED failure reason; behavior not implementation; public interface (or write-only boundary); survives internal refactor; minimal code; no speculative features.

## Hard constraints
- Never write all tests first and then all implementation (horizontal slicing).
- Never refactor while RED. Get to GREEN first.
- Never bypass an existing public read interface to assert internal storage shape (write-only boundaries such as outbox rows, audit logs, emitted events, webhooks, or CQRS commands may be asserted at that contract boundary instead of adding test-only getters).
- Do not mock your own classes, modules or internal collaborators.

Invoke the full skill when: the user wants to build a feature or fix a bug test-first, asks for red-green-refactor, integration tests, or test-first development.

Full guide: invoke the tdd skill.
