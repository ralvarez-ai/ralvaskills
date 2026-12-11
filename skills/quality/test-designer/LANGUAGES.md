# Test designer - per language

Companion to [SKILL.md](SKILL.md). The design rules (tiers, waits, redundancy, audit) are the same in every language; this file gives the idioms for test data, builders, boundary mocks and lint-as-test. Runner, linter and CI wiring stay in the language skills: [go-architect](../../languages/go-architect/SKILL.md) section 9, [python-architect](../../languages/python-architect/SKILL.md) section 7, [react-architect](../../frameworks/react-architect/SKILL.md) section 10.

## 1. Test data: builders from the real model

A test builds the domain value it needs through one builder per model, defined once, typed by the model the code uses. Each test passes only the fields that matter to its claim.

- **Never cast a literal to the model.** `{...} as Job`, `as unknown as Job`, `struct{...}{}` with fields missing, `dict` with `# type: ignore`: each hides missing fields and schema drift. Build the full value in the builder and let the compiler check it.
- **One builder per model, in a shared test package.** The builder sets every required field to a valid default and takes overrides. Two files that each define `job(...)` are a smell.
- **Derive from the generated type, not a copy.** When the API types come from a schema (OpenAPI, protobuf, JSON Schema), the builder's return type is the generated type, so a schema change breaks the build instead of passing silently.
- **Name the claim, not the data.** `failedJob()` or `jobWithNoRuns()` beats `job({status: 'failed', run_id: undefined})` repeated across tests.

| Language | Builder | Type-checked model |
|---|---|---|
| TypeScript | `function makeJob(over: Partial<Job> = {}): Job` in `src/test/builders.ts`; `satisfies` for literal shapes | generated `components['schemas']['Job']` |
| Go | `func newJob(opts ...func(*Job)) Job` (functional options) in a `testfixtures` package; `t.Helper()` | the struct the code returns |
| Python | `def make_job(**over) -> Job` returning a pydantic or dataclass model; `polyfactory` only where the project already uses it | the same model the code uses |

## 2. Hardcoded data: where literals are fine

- Inline literals are fine for a value that is the point of the test (an input, an expected output). They are not fine when the same object appears in five files.
- Ids and timestamps that the code does not interpret can be constants in the builder (`const testJobID = "…"`), not copied into each file.
- Golden files and recorded payloads (`testdata/` in Go, `fixtures/` in Python, `testdata/` in TS) are fine when they are real captures; check they still match the schema in the schema-drift test.

## 3. Boundary mocks, per language

Mock at a system boundary only: network, clock, filesystem, randomness, a third-party SDK. Never a collaborator of the unit under test.

- **TypeScript:** `vi.mock` of the HTTP client module (the boundary), not of app modules. Do not mock the framework router or query client to read its hooks: render under the real one with a helper (`renderAtRoute` in this repo's pattern) and assert the URL or the rendered output.
- **Go:** pass a fake `Clock` or `Sleeper` interface; use a fake in-memory implementation of the port, not `mockgen` call expectations.
- **Python:** inject the clock and the client; use `respx`/`httpx.MockTransport` at the transport, not `unittest.mock.patch` on app modules. Avoid `MagicMock` on your own classes.

## 4. Lint-as-test is a lint rule in disguise

A test that reads source files and fails when a pattern appears (raw HTML elements, forbidden imports, `arrow glyphs`, style strings) tests the code's text, not behaviour. It is slow to read, breaks on formatting, and grows one case per rule.

- Move each rule to the linter: a custom rule, a `depguard`/`no-restricted-imports` entry, a `forbidigo` pattern, a `ruff` `banned-api` entry.
- If no linter can express it, keep one script or one test file that runs every rule, not one file per rule.
- Architecture checks (imports across feature folders) belong in the linter's import rules; keep at most one test as a backstop.

## 5. Loops and tables

- A table-driven test (`t.Run` over a slice, `pytest.mark.parametrize`, `it.each`) is one behaviour across many inputs. Use it for a rule matrix.
- A loop that asserts the same thing for every field of a list is a table with one row per field. Count those rows as cases in any metric; they are cheap but still need one reason each.
- Do not loop over the *implementation's* list (`for field of CONDITION_FIELDS`) when the claim is a fixed set; name the set in the test.

## 6. Accessibility and per-component checks

- One axe check per page or route, in the e2e tier with a real browser (contrast needs a layout engine). Component tiers check the role and name of their controls, not a full axe run per component.
- Repeated "has no accessibility violations" titles across files are the signal to move the check to a table or to the page tier.

## 7. Enforcement

A pattern the audit found once is a check to add so it cannot come back.

- Casts to a model in test files: use the linter's type-assertion rule where the project has one (`@typescript-eslint/no-unsafe-type-assertion` if the project runs typescript-eslint; this repo runs oxlint and biome, which do not have an equivalent verified here). Where no rule applies, a CI grep for `as unknown as` and `as <ModelName>` in test files, with an allowlist. Go has no struct-cast smell; a Go test that builds a partial struct is caught by the compiler only if the builder is used.
- Python has no verified rule for casts-to-model; use the CI grep for `cast(` and `# type: ignore` in test files.
- Builder duplication: a CI check that fails when two test files define a helper with the same name and body (a grep on the function name plus `diff`).
