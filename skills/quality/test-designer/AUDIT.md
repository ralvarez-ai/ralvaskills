# Test Designer - Audit an Existing Suite

Signal table and step-by-step audit procedure for [SKILL.md §10](SKILL.md#10-audit-an-existing-suite). Run the scan in [RECIPES.md §7](RECIPES.md#7-audit-scan-signals-not-verdicts) first, then read only the top offenders.

Measure before cutting. A number points at a test; it does not condemn it.

## Signal table

| Signal | Smell | Usual fix |
|---|---|---|
| Cases per tier (count cases, not files) | Browser or e2e cases outside the e2e lane, or a tier that rivals the logic count | Move the journey to e2e; keep the rule in logic |
| Call-count asserts on a mocked collaborator (`expect(fetchX).toHaveBeenCalledWith`, `assert_called`, `AssertCalled`) | Breaks on refactor while behaviour is unchanged | Assert output or state; use a fake. Callback props (`expect(onRun).toHaveBeenCalledWith`) are the component's output: keep them |
| Mocks of your own modules (`vi.mock('../lib/api')`, `jest.mock` of app code) | The mock sits inside the system under test | Mock at the network edge, or use the real module over a fake transport |
| Framework mocks (router, query client) | Tests couple to framework internals | Render with the real in-memory router or provider |
| Same title in several files (`has no accessibility violations` x36) | One rule re-proved per component | One table-driven test over the component list |
| Sleeps or fixed waits | Hidden wait | [SKILL.md §3](SKILL.md#3-no-time-based-waiting) |
| Skipped or opt-in suites (`skipIf`, env flag) | Dead weight unless a job runs them | Run on a schedule with an owner, or delete |
| Snapshots nobody reviews | Mirror the output | Assert the fields that matter |
| Casts standing in for a model (`as Job`, `as unknown as`, `# type: ignore`) | Hides missing fields and schema drift | One typed builder from the generated model; [LANGUAGES](LANGUAGES.md) section 1 |
| Same helper or mock copied across files (`run`, `job`, `Layout` mock) | Each file reinvents the fixture; changes miss copies | Shared builder and shared mock module; [LANGUAGES](LANGUAGES.md) sections 1 and 3 |
| Tests that scan source text for a pattern | Lint rules written as tests: slow, break on formatting | Move the rule into the linter; [LANGUAGES](LANGUAGES.md) section 4 |

Thresholds are judgement. Thousands of distinct logic cases are not waste by count; the cost is in the coupling signals (call-count asserts, own-module and framework mocks, sleeps) and in browser tests living in the unit tier.

## Procedure

1. Map tiers by path and runner config; record the command and CI job for each tier, and the tier-to-task map in the repo's `AGENTS.md` so an agent runs only the tier a change needs (format: `repo-tooling-architect`). Test commands beyond the tiers get typed into the map by hand.
2. Count cases per tier, not files.
3. Run the signal scan ([RECIPES.md §7](RECIPES.md#7-audit-scan-signals-not-verdicts)).
4. For each top offender (at most 15 per signal), decide keep, merge, move tier, or delete.
5. Delete mirror tests first (lowest risk), then move tiers, then merge duplicates.
6. Measure again: case count, call-count asserts, slowest-tier runtime. Keep each change set green per file.
7. Verify each change set with the project's own scripts ([RECIPES.md §8](RECIPES.md#8-verify-with-the-projects-own-scripts)): the project's typecheck script (`tsc -b` or the repo's typecheck task, never a bare `tsc -p`), lint on the touched files, and the touched tests. A lint-level parse error can slip past a permissive typecheck. Full suite and full lint once at the end.
