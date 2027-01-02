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

def wait_until(condition, timeout=READY_TIMEOUT, interval=0.05, desc="condition"):
    deadline = time.monotonic() + timeout
    while True:
        if condition():
            return
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"{desc} not met within {timeout:.2f}s")
        time.sleep(min(interval, remaining))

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

No wall-clock time passes; the test is instant and exact at the boundary. In Go 1.25+, `testing/synctest` handles timers and goroutine quiescence without a `Clock` interface:

```go
func TestSessionExpires(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		s := NewSessionWithTimer(30 * time.Minute)
		time.Sleep(31 * time.Minute) // advances bubble clock instantly once blocked
		synctest.Wait()
		if !s.Expired() { t.Fatal("want expired") }
	})
}
```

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
# in the e2e job, before any test (after starting the server with $server_pid)
READY_TIMEOUT="${READY_TIMEOUT:-30}"
deadline=$((SECONDS + READY_TIMEOUT))
until curl -fsS --max-time 2 http://localhost:8080/healthz >/dev/null; do
  if ! kill -0 "$server_pid" 2>/dev/null; then
    echo "server exited before becoming ready" >&2
    exit 1
  fi
  if (( SECONDS >= deadline )); then
    echo "server not ready within ${READY_TIMEOUT}s" >&2
    exit 1
  fi
  sleep 0.2
done
```

The loop enforces `READY_TIMEOUT`, bounds each probe with `curl --max-time`, fails immediately if the server process exits, and returns the moment the service is ready. In browser tests use the framework's auto-waiting assertions instead of `waitForTimeout`.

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
set -euo pipefail
if (( $# < 1 )); then
  echo "Usage: $0 <repo-dir>" >&2
  exit 2
fi
cd -- "$1"
T='(_test\.go|\.test\.[cm]?[jt]sx?|\.spec\.[cm]?[jt]sx?|(^|/)test_[^/]*\.py|_test\.py)$'
files=()
while IFS= read -r -d '' f; do
  if printf '%s\n' "$f" | grep -qE "$T"; then
    files+=("$f")
  fi
done < <(git ls-files -z)
echo "test files: ${#files[@]}"
if (( ${#files[@]} == 0 )); then
  exit 0
fi
sleep_re='(^|[^[:alnum:]_])(sleep|time\.Sleep|time\.sleep|asyncio\.sleep|Thread\.sleep|waitForTimeout|setTimeout)\('
echo "files with sleeps: $({ printf '%s\0' "${files[@]}" | xargs -0 grep -lE "$sleep_re" -- 2>/dev/null || true; } | wc -l | tr -d ' ')"
echo "call-count assert lines: $({ printf '%s\0' "${files[@]}" | xargs -0 grep -hE 'toHaveBeenCalledTimes|toHaveBeenCalledWith|assert_called|AssertCalled|AssertNumberOfCalls' -- 2>/dev/null || true; } | wc -l | tr -d ' ')"
echo "snapshot lines: $({ printf '%s\0' "${files[@]}" | xargs -0 grep -hE 'toMatchSnapshot|toMatchInlineSnapshot' -- 2>/dev/null || true; } | wc -l | tr -d ' ')"
echo "skipped or opt-in files: $({ printf '%s\0' "${files[@]}" | xargs -0 grep -lE 'skipIf|\.skip\(|t\.Skip|pytest\.mark\.skip' -- 2>/dev/null || true; } | wc -l | tr -d ' ')"
echo "top mocked modules:"
{ printf '%s\0' "${files[@]}" | xargs -0 grep -hoE "(vi|jest)\.mock\(['\"][^'\"]+" -- 2>/dev/null || true; } | sed -E "s/.*\(['\"]//" | sort | uniq -c | sort -rn | head -10 || true
echo "titles repeated across files:"
for f in "${files[@]}"; do
  { grep -hoE "^[[:space:]]*(it|test)(\.each)?\([[:space:]]*['\"\`][^'\"\`]+" -- "$f" 2>/dev/null || true; } | sed -E "s/^[[:space:]]*(it|test)(\.each)?\([[:space:]]*['\"\`]//" | tr '[:upper:]' '[:lower:]' | sort -u
done | sort | uniq -c | awk '$1>1' | sort -rn | head -10 || true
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
- Build expensive *immutable/read-only* fixtures (DB container, migrated schema, reference data) by scope (session, package, module), not per test, and isolate each test's *mutable* data (unique IDs/schemas/tenants or rolled-back transactions) inside the test or fixture teardown. Never defer cleanup to a nightly job - dirty state leaks across runs until reset.
- Replace `sleep` with a `wait_*` helper backed by a retry loop (see 1).

### go test
- `go test -short ./...` for the local loop when a test has a long lane; gate the long part on `testing.Short()`.
- Go caches test results: a second run shows `[cached]`. Use `-count=1` when you need a real run, and `go test -race -count=10 ./...` when shaking out an intermittent test or hunting data races (budget extra memory/CPU for `-race`).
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
- Pick the Vitest `pool` honestly: `pool: "vmThreads"` does **not** reuse one environment across files - it creates a new Node `vm.Context` per file (ignoring `isolate: false`), leaks memory heavily with `jsdom` unless `memoryLimit` recycles workers, and causes cross-realm `instanceof` failures (`Error`, `Uint8Array`). Use `pool: "threads"` or `pool: "forks"` for `jsdom` suites; reserve `pool: "threads"` with `isolate: false` strictly for stateless pure-logic projects with no mutable module globals.

## 10. Resource limits

Several agents share one machine. A suite that is fine alone becomes an OOM
when four run at once, so every test command carries its own ceiling.

**Check the load first.** Read `uptime` (load average), `free -h` and how many
agent sessions are running, then pick the cap: a profile is a starting point,
not a mandate. Under load go lower; on an idle box a heavy suite may go higher,
but never above what you measured it needs.

Starting profiles by repo shape:

| profile | shape | MemoryMax | CPUQuota | workers |
|---|---|---|---|---|
| light | docs/skills repo, one small package | 1G | 100% | 2 |
| standard | one-language service or CLI, unit plus some integration tests | 4G | 200% | 4 |
| heavy | simulator, ROS, ML deps, browser e2e, multi-language monorepo | 8G | 400% | 4, heavy tests serial |

A repo can add its own profiles: the three above are starting points, not a
closed list. A repo with a simulator sweep or a browser lane declares a named
profile next to its test task (a `PROFILE` argument, or separate
`test:<lane>` tasks), each with its own ceiling. Whatever the mechanism, the
DEFAULT invocation is capped and any increase is an explicit argument
(`task test:capped PROFILE=heavy MEM=8G`), never whatever the machine happens
to offer.

- **Cap workers per invocation, not per machine.** `pytest -n ${TEST_WORKERS:-4}`
  (never `-n auto` in a repo agents run in: auto reads the host's cores and N
  agents each take them all), `go test -p 2 -parallel 2`, `GOMAXPROCS=2`.
- **Cap memory, not just CPU.** Run the suite in a scope with a hard limit:
  `systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=1G -p CPUQuota=200% -- task test`.
  Without it the kernel OOM-killer picks a victim (often the editor or another
  agent), or the machine thrashes on swap and freezes.
- **A timeout per test and per tier.** `pytest-timeout --timeout=120`,
  `go test -timeout 5m`, `timeout 10m` around the whole command. A hung test
  holds its memory forever.
- **Serialise the heavy ones.** A marker with `-m "not heavy"` in the fast lane
  and a single-worker lane for the rest (`@pytest.mark.serial`, `-n0`). A test
  that starts its own pool inside an already-parallel suite multiplies workers
  twice.
- **Measure once, then cap above it.** `/usr/bin/time -v task test` or the CI
  memory graph gives peak RSS; a cap with no measurement is a guess. Re-measure
  when the suite grows.
