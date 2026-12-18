# Test Designer - Recipes

Illustrative skeletons. Adapt names to the stack; the shape is what matters.

## 1. Replace a sleep with a condition poll

Wrong: the test passes only if 2 s is enough.

```python
start_worker()
time.sleep(2)
assert queue.empty()
```

Right: wait on the observable state, bounded by one ceiling.

```python
READY_TIMEOUT = 10.0

def wait_until(condition, timeout=READY_TIMEOUT, interval=0.05):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if condition():
            return
        time.sleep(interval)
    raise TimeoutError("condition not met")

start_worker()
wait_until(queue.empty)
```

Better still: have the worker expose a `done` event or awaitable and await it; poll only when no signal exists.

## 2. Replace a sleep with a fake clock

Production code takes a clock; the test advances it.

```go
type Clock interface{ Now() time.Time }

type FakeClock struct{ t time.Time }
func (f *FakeClock) Now() time.Time          { return f.t }
func (f *FakeClock) Advance(d time.Duration) { f.t = f.t.Add(d) }

func TestSessionExpires(t *testing.T) {
	clk := &FakeClock{t: time.Unix(0, 0)}
	s := NewSession(clk, 30*time.Minute)
	clk.Advance(31 * time.Minute)
	if !s.Expired() { t.Fatal("want expired") }
}
```

No wall-clock time passes; the test is instant and exact at the boundary.

## 3. Test retry/backoff as a sequence of delays

```python
def test_backoff_delays():
    clock = FakeClock()
    call_with_retry(always_fails, clock=clock, attempts=4)
    assert clock.sleeps == [1, 2, 4]
```

Assert what was requested, not how long it took.

## 4. Readiness gate for e2e

```bash
# in the e2e job, before any test
until curl -fsS http://localhost:8080/healthz >/dev/null; do sleep 0.2; done
```

The loop is bounded by the CI job timeout and exits the moment the service is ready. In browser tests use the framework's auto-waiting assertions instead of `waitForTimeout`.

## 5. Layout and commands

```text
tests/
  logic/          # in-process, fakes, no network or real clock
  integration/    # one real dependency, readiness-gated
  e2e/            # full journeys against a running system
```

```yaml
# Taskfile.yml (names follow module:verb)
test:logic:        { cmds: ["<runner> tests/logic"] }
test:integration:  { cmds: ["<runner> tests/integration"] }
test:e2e:          { cmds: ["<runner> tests/e2e"] }
```

CI runs `test:logic`, then `test:integration`, then `test:e2e`, each its own job.

## 6. Finding existing waits

Start a cleanup by listing offenders, then classify each with the section 9 triage:

```bash
grep -rnE "sleep\(|time\.Sleep|setTimeout\(|waitForTimeout|Thread\.sleep" tests/
```

Every hit becomes an awaited signal, a fake clock, or a deadline-bounded poll.

## 7. Audit scan (signals, not verdicts)

Run from a repo root; reads git-tracked test files only. Output feeds SKILL section 10.

```bash
#!/usr/bin/env bash
# Usage: audit-tests.sh <repo-dir>
set -u
cd "$1" || exit 1
T='(_test\.go|\.test\.[cm]?[jt]sx?|\.spec\.[cm]?[jt]sx?|(^|/)test_[^/]*\.py|_test\.py)$'
files=$(git ls-files | grep -E "$T")
echo "test files: $(printf '%s\n' "$files" | grep -c .)"
echo "files with sleeps: $(printf '%s\n' "$files" | xargs -r grep -lE 'time\.Sleep|[^a-zA-Z_.]sleep\(|waitForTimeout|setTimeout\(|time\.sleep' | wc -l)"
echo "call-count assert lines: $(printf '%s\n' "$files" | xargs -r grep -hE 'toHaveBeenCalledTimes|toHaveBeenCalledWith|assert_called|AssertCalled|AssertNumberOfCalls' | wc -l)"
echo "snapshot lines: $(printf '%s\n' "$files" | xargs -r grep -hE 'toMatchSnapshot|toMatchInlineSnapshot' | wc -l)"
echo "skipped or opt-in files: $(printf '%s\n' "$files" | xargs -r grep -lE 'skipIf|\.skip\(|t\.Skip|pytest\.mark\.skip' | wc -l)"
echo "top mocked modules:"
printf '%s\n' "$files" | xargs -r grep -hoE "(vi|jest)\.mock\(['\"][^'\"]+" | sed -E "s/.*\(['\"]//" | sort | uniq -c | sort -rn | head -10
echo "titles repeated across files:"
printf '%s\n' "$files" | while read -r f; do
  grep -hoE "^\s*(it|test)(\.each)?\(\s*['\"\`][^'\"\`]+" "$f" | sed -E "s/^\s*(it|test)(\.each)?\(\s*['\"\`]//" | tr 'A-Z' 'a-z' | sort -u | sed "s#^#$f\t#"
done | cut -f2 | sort | uniq -c | awk '$1>1' | sort -rn | head -10
```

Read the output, then open only the top offenders. Counts of titles repeated across files are a floor for duplication: a rule re-proved with different wording will not show up here.

## 8. Verify with the project's own scripts

Run the repo's declared scripts, not an ad-hoc invocation. A bare `tsc --noEmit -p .` can exit 0 while checking almost nothing when the root config references other projects without `files`.

```bash
# TypeScript: the project's build-mode typecheck (checks referenced projects)
pnpm typecheck        # or: tsc -b, task typecheck
# never: tsc -p . / tsc --noEmit -p .

# Lint once on the touched files, then the repo's full lint at the end
pnpm lint             # or: task lint, ruff check .
```

Lint catches parse-level errors that a permissive typecheck misses. Then run the touched tests per change set and the full suite once at the end; a mutation check (revert one change at a time and confirm the test fails) proves a new test can actually fail.

## 9. Speed techniques by language

The runner's defaults are rarely the fast path. Measure first (the runner's own duration line, `/usr/bin/time`, `go test -v` timings), change one thing, measure again.

### pytest
- Distribute deliberately. `-n auto` stays banned (several agents share one machine), but the strategy still matters: `--dist loadfile` keeps a file's tests on one worker when they share data, `loadscope` groups by module or class.
- Unique data per test file. Parallel runs collide when two files reuse the same constant entity: give each file its own ids, schema or tenant, and keep shared entities in a session fixture.
- Build expensive fixtures by scope (session, package, module), not per test, and restore a canonical state in a nightly job instead of inside each test.
- Replace `sleep` with a `wait_*` helper backed by a retry loop (see 1).

### go test
- `go test -short ./...` for the local loop when a test has a long lane; gate the long part on `testing.Short()`.
- Go caches test results: a second run shows `[cached]`. Use `-count=1` when you need a real run, and `-count=10` to shake out an intermittent test.
- Narrow with `-run` while iterating.
- `TestMain` for one setup and teardown per package (containers, temp dirs, seeded data) instead of a fixture per test.
- `-p` caps packages in parallel and `-parallel` caps tests within a package; keep both set on a shared machine.

### e2e (Playwright)
- Set `workers` explicitly, sized to the machine, not left at the default.
- Parallelise inside a file only when the tests are independent: `test.describe.parallel`, or `test.describe.configure({ mode: "parallel" })`.
- Reuse the browser and context where the tests allow it, and give each worker its own data.
- Readiness-gate the app (see 4): a worker that starts before the server is ready measures the warm-up, not the test.

### TypeScript
- Pin inferred types with type tests (`expectTypeOf` from Vitest) before optimising a generic type: they catch a quiet `{ a: string }` to `{ a?: string }`.
- Type-check cost is type instantiations, not seconds: profile with `tsc --generateTrace` before rewriting a type, then compare the instantiation count.
- Reuse one environment across test files where the runner allows it: `pool: "vmThreads"` in Vitest avoided creating jsdom 77 times and halved one suite (9.16 s to 4.40 s).
