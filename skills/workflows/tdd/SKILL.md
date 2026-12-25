---
name: tdd
version: 1.2.0
description: Test-driven development with red-green-refactor loop. Use when user wants to build features or fix bugs using TDD, mentions "red-green-refactor", wants integration tests, or asks for test-first development.
---

# Test-Driven Development

_Methodology is **language-agnostic**. Examples in this file and in the supporting references (TESTS.md, MOCKING.md, etc.) are shown in TypeScript, but the principles apply equally to Go, Python, Rust, or any other language._

## Philosophy

**Core principle**: Tests should verify behavior through public interfaces, not implementation details. Code can change entirely; tests shouldn't.

**Good tests** exercise real code paths through public interfaces. They describe _what_ the system does, not _how_ it does it. A good test reads like a specification - "user can checkout with valid cart" tells you exactly what capability exists. These tests survive refactors because they don't care about internal structure. Match the test tier to what you are proving (see [test-designer](../../quality/test-designer/SKILL.md)): use fast in-process logic tests with fakes for rules and branching inside the TDD loop, and reserve a real database for the separate integration tier.

**Bad tests** are coupled to implementation. They mock internal collaborators, test private methods, or bypass an existing public read interface to assert internal storage shape (e.g., querying private table columns when `getUser` exists). **Exception for write-only boundaries:** when the contract itself is an external side effect with no public read API (outbox rows, audit logs, emitted domain events, webhooks, CQRS commands), assert directly on that boundary (persisted outbox row, event sink, or fake) rather than adding test-only getters solely for tests. The warning sign: your test breaks when you refactor, but behavior hasn't changed. If you rename an internal function and tests fail, those tests were testing implementation, not behavior.

See [TESTS.md](TESTS.md) for examples and [MOCKING.md](MOCKING.md) for mocking guidelines.

## Anti-Pattern: Horizontal Slices

**DO NOT write all tests first, then all implementation.** This is "horizontal slicing" - treating RED as "write all tests" and GREEN as "write all code."

This produces **crap tests**:

- Tests written in bulk test _imagined_ behavior, not _actual_ behavior
- You end up testing the _shape_ of things (data structures, function signatures) rather than user-facing behavior
- Tests become insensitive to real changes - they pass when behavior breaks, fail when behavior is fine
- You outrun your headlights, committing to test structure before understanding the implementation

**Correct approach**: Vertical slices via tracer bullets. One test → one implementation → repeat. Each test responds to what you learned from the previous cycle. Because you just wrote the code, you know exactly what behavior matters and how to verify it.

## Workflow

### 1. Planning

Before writing any code:

- [ ] Confirm with user what interface changes are needed
- [ ] Confirm with user which behaviors to test (prioritize)
- [ ] Identify opportunities for [deep modules](DEEP_MODULES.md) (small interface, deep implementation)
- [ ] Design interfaces for [testability](INTERFACE_DESIGN.md)
- [ ] List the behaviors to test (not implementation steps)
- [ ] Get user approval on the plan

Ask: "What should the public interface look like? Which behaviors are most important to test?"

**You can't test everything.** Confirm with the user exactly which behaviors matter most. Focus testing effort on critical paths and complex logic, not every possible edge case.

### 2. Tracer Bullet

Write ONE test that confirms ONE thing about the system:

```
RED:      Write test for first behavior -> run it -> confirm expected assertion failure
GREEN:    Write minimal code to pass -> run it -> passes
REFACTOR: Clean up duplication/structure if needed -> re-run tests
```

This is your tracer bullet - proves the path works end-to-end.

**Verify RED before writing production code.** Run the new test immediately and read the failure output. Confirm it fails on the expected behavioral assertion - not on a syntax error, missing import, typo, or broken fixture (add only minimal compile stubs if needed to reach the assertion). If a brand-new test passes immediately, it is either already satisfied or a tautology; fix it before moving on.

**Bug fixes:** reproduce the bug with a failing regression test first; only edit production code after watching that test fail for the bug's symptom.

### 3. Incremental Loop

For each remaining behavior:

```
RED:      Write next test -> run it -> confirm expected assertion failure
GREEN:    Minimal code to pass -> run it -> passes
REFACTOR: Clean up only when GREEN -> re-run tests
```

Rules:

- One test at a time
- Run every test in RED and verify the failure reason before editing production code
- Only enough code to pass current test
- Don't anticipate future tests
- Keep tests focused on observable behavior
- Never refactor while RED - get to GREEN first

### 4. Final Cleanup Pass

After the slice set is GREEN, scan across slices for [refactor candidates](REFACTORING.md) that only appeared across multiple cycles:

- [ ] Work through cross-slice candidates in [REFACTORING.md](REFACTORING.md) (duplication, deepening modules behind simple interfaces, what the new code reveals about existing code)
- [ ] Apply SOLID principles where natural
- [ ] Run tests after each refactor step

## Checklist Per Cycle

```
[ ] Test ran before production code and failed for the expected behavioral assertion
[ ] Test describes behavior, not implementation
[ ] Test uses public interface only (or write-only boundary contract)
[ ] Test would survive internal refactor
[ ] Code is minimal for this test; refactored only while GREEN
[ ] No speculative features added
```

---

_Adapted from [mattpocock/skills `tdd`](https://github.com/mattpocock/skills/tree/62f43a18177be6ec82da242e59ffbc490a4c22ea/skills/engineering/tdd) by Matt Pocock (MIT). Changed for this workspace._
