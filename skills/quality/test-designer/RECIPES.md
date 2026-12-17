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
