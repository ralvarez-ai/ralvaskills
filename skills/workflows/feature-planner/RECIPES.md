# Feature Planner - Recipes

## Horizontal vs vertical slicing

**Wrong (horizontal slicing - common, painful):**

1. Add the database migration.
2. Add the repository code.
3. Add the service code.
4. Add the HTTP handler.
5. Add the tests.

**Right (vertical slicing):**

1. **Tracer bullet:** a stub endpoint gated behind a feature flag, unexposed internal route, or non-production harness returns a hardcoded response; one test passes end-to-end (proves the wire works without exposing stub data on a continuously deployed `main`).
2. **Riskiest assumption:** a single happy-path slice runs the real logic, hits the real DB, returns real data; one test.
3. **Edge case A** - one more test, the smallest amount of code to make it pass.
4. **Edge case B** - same.
5. **N. Refactor the now-duplicated bits** as the third occurrence appears ([logic-cleaner §6](../../refactoring/logic-cleaner/SKILL.md#6-duplication-rule-of-three)).

## Expand-contract for breaking migrations

When a vertical slice touches a live database schema or public API, split the change so every merge stays backward compatible with currently deployed code:

1. **Expand:** add the new nullable column, table, or optional API field alongside the old one; keep existing readers and writers working.
2. **Migrate:** dual-write new records, backfill existing rows, and switch readers to the new shape (flag-gated if needed).
3. **Contract:** in a later slice after all clients and running instances have moved, remove the old column, field, or compatibility shim.
