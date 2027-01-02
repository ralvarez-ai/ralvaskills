---
name: go-architect
version: 1.30.0
description: "Go 1.27 architectural standards: memory-aligned structs, typed enums, small interfaces, goroutine safety, iterators, idiomatic errors, package/adapter naming, co-located gen/ layouts, sqlc/sqlx + pgx pooler rules, go.work workspaces, and Go+SPA repo shapes. Use when writing, reviewing, or scaffolding Go code, naming packages, or organizing modules and generated code."
---

# Go Architecture & Domain Modeling

Targets **Go 1.27**. See [STACK.md](STACK.md) for pinned dependency versions.

## 1. Constants & Enums

- **Enums:** Custom types with `iota` and an implemented `String()` method. Avoid bare primitives. Use `1 << iota` for bitmasks.
- **Errors:** Export package-level sentinel errors (`var ErrNotFound = ...`) for `errors.Is()`. Use `errors.Join` to aggregate multiple errors.
- **Grouping:** When a file declares multiple `type`, `const`, or `var` at package level, consolidate each kind into a single parenthesized block (`type (...)`, `const (...)`, `var (...)`) rather than repeating the keyword. Keep unrelated groups separated by a blank line inside the block.
- **File-level ordering:** type → const → var → func (decorder's default order). Enforced by the `decorder` linter (see §14).
- **Magic values:** a bare numeric or string literal used more than once becomes a named constant. Enforced by `mnd` (numbers) and `goconst` (strings) (see §14).
- **Literal style:** no magic numbers in logic - name every threshold, limit and count. Write bitmasks in `0b` and other octal values in `0o`; use hex for byte and bit masks (`0xFF`, `0b1010`). Separate digit groups with `_` in literals of five or more digits (`1_000_000`, `0xDEAD_BEEF`). Express durations with `time` unit constants (`90 * time.Second`), never bare multiplied numbers (`90000`).

## 2. Structures & Memory

- **Design:** Explicit struct tags, standard audit fields, composition via embedding. Keep tag casing (`json`, `yaml`) consistent across the codebase - `tagliatelle` is enabled by default in `assets/golangci.yml` (`json`/`yaml`: `snake`); disable or scope it per package when legacy tags cannot be renamed without a breaking change (see §14).
- **Optimization:** Order fields largest → smallest to minimize padding.
- **Semantics:** Pointers for mutation or mutex-protected state; values for small, immutable payloads.
- **Validation:** `Validate() error` for structs taking external input; tag-based validation via `go-playground/validator`.
- **Ordering:** Use `cmp` (`cmp.Compare[T]`, `cmp.Or`, `cmp.Less`) as the default ordering toolkit.
- **Typed models over maps:** Prefer a defined struct to `map[string]any`/`map[string]interface{}` for shaped data - the compiler catches typos and missing fields a map silently swallows. `forbidigo` flags the anti-pattern (see §14); `exhaustruct` (opt-in, scoped to specific structs) catches incomplete struct literals once you've made the switch.

## 3. Instantiation

- **Constructors:** Always provide `New...` to initialize maps, slices, channels safely.
- **`new(expr)` (Go 1.26):** the builtin accepts an expression and returns a pointer to a copy of it (`new(42)`, `new(time.Second)`, `new(Point{1, 2})`). Use it instead of writing local `intPtr`/`ptrOf`-style helpers; when a family genuinely needs one, share a single generic pointer helper rather than one per package.
- **Struct literal keys (Go 1.27):** any valid field selector - including fields promoted through embedded structs - may be a key in a composite literal. Keep field names explicit; positional literals stay reserved for tiny, obvious structs.
- **Configuration:** Functional Options pattern for complex setup; never large config structs passed by value.

## 4. Interfaces

- **Design:** Define interfaces where they're *used*, not where implemented. Keep them small (1-3 methods) - enforced by `interfacebloat` (see §14).
- **Signatures:** Accept interfaces (for easy mocking); return concrete structs - enforced by `ireturn` (see §14).
- **No anonymous interfaces:** an interface written inline (`x.(interface{ Policy() Policy })`, a parameter, a struct field) has no name to document, reuse, or grep, and the capability it describes never appears in the package's API. Declare `type PolicyProvider interface { Policy() Policy }` next to its consumer (or where the capability lives) and assert that. `interface{}`/`any` in a genuinely unconstrained position is fine; the smell is a *capability* left unnamed. Check with [`assets/check-no-anonymous-interfaces.sh`](assets/check-no-anonymous-interfaces.sh) - AST-based, skips generated code, `-tests` to include tests (see §14).
- **Wrapping an external program or SDK** (a CLI run as a subprocess, a vendor library): the domain owns the request and result types and a one-method port; the adapter is an anti-corruption layer, so the vendor's flags, files and structs never cross its edge. Have it *report* through an event sink instead of the caller scanning output afterwards, carry a cancel's who and why in `context.WithCancelCause`, give the port a second in-process fake adapter (a fake is the second adapter that makes the seam real), and run one conformance suite against every adapter. Pin the vendor's output formats with golden fixtures of real output at the adapter's edge. Don't add a port per concept (a "grader", a "scorer") until a second implementation exists. Worked code: [RECIPES.md](RECIPES.md#an-external-program-behind-a-port).

## 5. Stdlib defaults

Prefer stdlib over hand-rolled or third-party when stdlib now covers it.

- `slices`, `maps` - collection helpers (`Sort`, `Contains`, `Index`, `Clone`, `Equal`, `Concat`, etc.)
- `cmp` - `Compare`, `Less`, `Or`, `Ordered` - the default ordering toolkit.
- **Stdlib over local helpers:** builtin `min`/`max` replace `clamp`; `slices.Contains`/`Index`, `slices.Sorted(maps.Keys(m))` and `slices.Compact` replace local `contains`, `sortedKeys` and `unique` helpers. Delete the local copy when the stdlib call reads the same.
- `iter` - `iter.Seq[T]`, `iter.Seq2[K,V]` for sequence-shaped returns (see §6).
- `log/slog` - structured logging; **default for new code**. Reach for `zap`/`zerolog` only when slog's allocator perf is provably insufficient.
- `errors` - `errors.Is`, `errors.As`, `errors.Join`.
- `net.JoinHostPort` / `net.SplitHostPort` - idiomatic host:port assembly (enforced by `nosprintfhostport` linter). Never `fmt.Sprintf("%s:%d", host, port)`.
- `math/rand/v2` - non-cryptographic randomness; never legacy `math/rand`. Use `crypto/rand` for tokens, nonces, and secrets.
- **JSON (Go 1.27):** prefer native `encoding/json/v2` and `encoding/json/jsontext` on hot paths over legacy `encoding/json` v1, and unmarshal into concrete structs instead of `any` / `map[string]any`. Reach for third-party engines (`goccy/go-json`, `bytedance/sonic`) only after `pprof` proves JSON is a CPU bottleneck.
- **Typed SDKs over `os/exec`:** prefer an official client or library over shelling out to a CLI (`github.com/moby/moby/client` with `stdcopy.StdCopy` instead of `docker inspect|stats|logs|network|version`; `github.com/cli/go-gh/v2` instead of `gh`; `github.com/go-git/go-git/v5` for local or read-only git metadata instead of `git ls-tree`/`rev-parse`; `net/http` for REST APIs instead of shelling out to `uv run python`). Keep `os/exec` only for multi-engine CLIs that need `podman` parity, `docker compose` orchestration, or `git` operations tied to host SSH config (`core.sshCommand`, `BatchMode`), `git archive`, or GPG tag signing.

## 6. Iterators (Go 1.23+)

- **Range-over-func:** `for x := range seq { ... }` where `seq` is `iter.Seq[T]`.
- **Return `iter.Seq[T]` when:** the sequence is large/unknown-size, consumer might short-circuit, or it's backed by an underlying cursor (DB pagination, HTTP pages).
- **Return `[]T` when:** the result is small, bounded, and the caller almost always wants the whole thing.
- **Anti-pattern:** wrapping a `[]T` in `slices.Values` just to look modern. Round-tripping back to `slices.Collect` is wasted ceremony.

## 7. Concurrency

- **State:** Embed `sync.RWMutex` directly above the fields it protects. `sync/atomic` for simple counters.
- **Context fields:** Never embed `context.Context` in structs (`containedctx` linter enforces this). Pass it as a parameter; contexts are designed as function arguments, not persistent state.
- **Duration:** Use `time.Duration` primitives; never multiply durations (`durationcheck` catches `time.Second * 60` - use `time.Minute` instead).
- **Context nesting:** Avoid nested contexts in loops or closures (`fatcontext` catches this anti-pattern).
- **WaitGroup:** Use `sync.WaitGroup.Go(fn)` (Go 1.25+) - replaces `Add(1) / go func() { defer Done(); ... }()` boilerplate.
- **Context:** Pass `context.Context` as the first parameter for any blocking or I/O. Use `signal.NotifyContext` for shutdown; the cancellation cause now records which signal fired (Go 1.26).
- **Containers:** `GOMAXPROCS` respects cgroup CPU limits since Go 1.25 - don't hardcode it or keep `automaxprocs` in containerized deploys. Set `GOMEMLIMIT` (~80-90% of the container memory limit) for memory-bounded services, and keep `net/http/pprof` bound to loopback/admin-only when enabled.

## 8. Errors & Panics

- **Checking:** `errors.As` for custom types; `errors.Is` for sentinels. Never force type assertions on error results - use `ok` check or `errors.As` (`forcetypeassert` enforces this).
- **Aggregation:** `errors.Join(errs...)` when collecting multiple errors (validation, parallel fan-out).
- **Wrapping:** `fmt.Errorf("op: %w", err)` to add context while preserving the chain. When wrapping external package errors, use `wrapcheck` to verify proper context addition (prevents "swallowing" errors).
- **Panics:** Restrict to initialization (`MustCompile` style). Never as control flow.

## 9. Testing

- **Patterns:** Table-driven tests and black-box testing (`package mypkg_test`). Parallelize tests with `t.Parallel()` - checked and enforced by `paralleltest` and `tparallel` linters. Avoid deprecated testing APIs (`ioutil.TempDir` → `t.TempDir()`); `usetesting` enforces modern stdlib testing functions.
- **Helpers:** `t.Helper()` as the first line in any custom assertion - enforced by `thelper`.
- **Concurrent code:** Use `testing/synctest` (GA in Go 1.25) - virtualizes time, waits for goroutines to quiesce, makes async tests deterministic.
- **Library:** `stretchr/testify` for assertions/mocks/suites when stdlib alone is awkward. Use `testifylint` to catch incorrect assertion patterns (`assert` vs `require`).
- **Integration tests against Docker dependencies:** `testcontainers-go` - spins up real Postgres/Redis/Kafka/etc. containers per test run instead of mocking the driver or relying on a shared dev instance. Gate behind a build tag (e.g. `//go:build integration`) or `testing.Short()` check so `go test ./...` stays fast by default.

## 10. Packages

- **Naming & layout:** short, lowercase, single-word, named for what it *provides* (never `util`, `common`, `helpers`, `shared`, `types`, `model`, `core`). Organize by domain/feature, not technical layer; no root layer buckets (`internal/app`, `application`, `services`, `core`, `domain`, `shared`) and no `port/`, `adapter/`, or `adapters/` folders. Name sibling implementations by role and protocol (`postgres/`, `client/<protocol>/`, inbound `<protocol>/`).
- **Ports & boundaries:** ports never name another context's exported type (enforce with an AST test). Split on real seams, not file count (`directory = package`). Generated contract code lives in `gen/` beside its consumer (`gen/` is a folder name, never the package name; generated packages are leaves).
- **Cross-context vocabulary, `pkg/` rules & full naming guidance:** [LAYOUTS.md](LAYOUTS.md#package--workspace-rules-from-skillmd-10-16-17). Domain modeling: [hexagonal-architecture](../../design/hexagonal-architecture/SKILL.md) and [ddd-architect](../../design/ddd-architect/SKILL.md). For `go.work` multi-module layout, see §16.

## 11. Dependencies & Logging

- **Injection:** Pass dependencies via constructors. No global state, no package `init()` setups. For larger graphs use `uber-go/fx` or `google/wire`.
- **The container lives at the composition root, never in a library.** A library exposes `New(deps...)` and never imports `fx`/`wire` - doing so drags the container into every consumer. When a graph is large, the *deployable* owns the container (`internal/<service>`, `internal/bootstrap`, `cmd/`); libraries stay constructor-only. Optional courtesy for `fx` users: ship an `fx.Module` in a dedicated subpackage (`<pkg>/fxmod`) that groups the `fx.Provide`s for the library's constructors - whoever uses `fx` includes it, whoever doesn't calls `New` by hand, and the library stays DI-agnostic.
- **Ports and constructors live in the packages; the container lives at the edge.** The rest of the code sees only interfaces - the DI framework never leaks past the composition root (see [hexagonal-architecture §2](../../design/hexagonal-architecture/SKILL.md#2-dependency-direction---always-inward)).
- **Config:** `knadh/koanf` (v2) for layered env + file + flag configuration - typed, provider-based (file, env, flag), no global registry. `spf13/viper` is legacy: keep it only while migrating an existing repo, never in new code.
- **Logging:** `log/slog` (stdlib), see §5. Structured, context-aware.

## 12. Database access - sqlc (default), sqlx + `//go:embed` (alternative)

- **Default: `sqlc`** (committed output in `<ctx>/postgres/gen/`, drift-checked in CI; package named `db` or `sqlcgen`, never `gen`). **Alternative: `jmoiron/sqlx` + `//go:embed`** for runtime-composed queries (parameter binding always; never mix `sqlc` and `sqlx` in one package).
- **Migrations:** `goose` or `golang-migrate`, **forward-only** per [sql-architect §7](../../databases/sql-architect/SKILL.md#7-migrations) (no `down` migrations in production; revert with a new forward migration; legacy up/down pairs only when explicitly required).
- Full rules, worked layouts, and `pgx` details: [DB_AND_HTTP.md](DB_AND_HTTP.md) and [RECIPES.md](RECIPES.md#sqlc-default).

## 13. Generics

- **Usage:** Data structures and utility functions only. If an interface would serve, prefer it.
- **Generic methods (Go 1.27):** a method may declare its own type parameters - `func (b Box[T]) Grab[U any](f func(T) U) U` - while interface methods may not. Use them for type-scoped helpers instead of duplicating a free function per type.
- **Self-referential constraints (Go 1.26):** `type Adder[A Adder[A]] interface { Add(A) A }` is valid - useful for fluent-style domain types.
- **Type aliases with type params (Go 1.24):** `type IntMap[V any] = map[int]V`.
- **Inference first:** omit explicit type arguments when inference works (`Append(s, x)`, not `Append[Item](s, x)`).
- **Function-type inference (Go 1.27):** assigning or converting a generic function to a `func` type infers its type parameters - with `func Map[T, U any](s []T, g func(T) U) []U`, then `var f func([]int) []string = Map`. No hand-written adapter needed.

## 14. Tooling

- **Lint & format:** `golangci-lint` **v2** (includes `modernize`, `copyloopvar`, `perfsprint`, `decorder`, `interfacebloat`, `ireturn`, `exhaustive`, `forbidigo`; `exclusions.rules[].path` is a regex, not a glob) + `gofmt`, `goimports`, `golines` (`max-len: 120`). Template: [`assets/golangci.yml`](assets/golangci.yml).
- **Hygiene & build:** `go fix` periodically; `deadcode -test ./...` (opt-in target); doccheck via [`assets/golangci.doccheck.yml`](assets/golangci.doccheck.yml); style guards in `assets/check-*.sh`. Use stdlib `go build`/`go test`/`go vet`/`go work` directly for simple single-language repos, and add task-runner targets when multi-language CI, codegen, or opt-in guards warrant them. Binaries go to `<repo>/bin/<name>`.
- Full linter list, regex/guard notes, and config details: [TOOLING.md](TOOLING.md).

## 15. Documentation

- **Format:** Exported names get full-sentence comments starting with the identifier name. Include a package-level comment.
- **Style:** Weave parameter and return names into prose (no `@param`). Document specific error conditions.
- **Focus:** Explain *why* (business rules, edge cases) - code already shows *what*.

## 16. Multi-module workspaces (`go.work`)

One bounded context = one module (never per package or `cmd/`); `use` paths are relative; never an empty `go.work` or a single `use .`; never vendor first-party siblings under `third-party/`. Full rules (including `internal/` vs module boundaries, `cmd/<service>` vs composition root, cross-context calls, no `adapters/` bucket, and no hyphens in new module paths/`cmd/` names): [LAYOUTS.md](LAYOUTS.md#multi-module-workspaces-gowork-16). Worked order+checkout example: [RECIPES.md](RECIPES.md).

## 17. Layout at scale (large repos)

Default to the lightest layout that fits (feature/context first, flat by default; escalate only for domain-heavy features). Enforce dependency direction with a test, group contexts past ~7, pick Shape A (root + `web/`) or Shape B (`backend/` + `frontend/`) for Go+SPA repos, keep adapters free of other transports' SDKs, and avoid layer-first except as a legacy single-team exception. Full catalogue and review checklist: [LAYOUTS.md](LAYOUTS.md).

## 18. Production HTTP, Database Pools & Transport

- Never use bare `http.ListenAndServe`, `http.DefaultClient`, or untuned DB pools; set explicit `http.Server` timeouts, clone `http.DefaultTransport` + `Client.Timeout`, drain `resp.Body`, bound reads/bodies (`io.LimitReader`, `http.MaxBytesHandler`).
- Bound `database/sql`/`pgxpool` pools explicitly; use `pgx.CopyFrom` (appends), `UNNEST`/multi-row `INSERT` (upserts/`RETURNING`), or `pgx.Batch` (mixed); behind transaction-mode PgBouncer pick PgBouncer prepared statements or `pgx.QueryExecModeExec` (never both) with no session state; set DB/role timeouts.
- Full details, `pgxpool` snippet, and cross-links to `sql-architect`/`postgres-scaling-architect`: [DB_AND_HTTP.md](DB_AND_HTTP.md).

## Canonical libraries

See [STACK.md](STACK.md) for the full pinned list - `log/slog` (stdlib logging), `koanf` (config), `validator`, `cobra`/`pflag`, `gin`, `connectrpc` (see [connectrpc-architect](../../protocols/connectrpc-architect/STACK.md)), `sqlc` (default), `sqlx` (fallback), `grpc`, `protobuf-go`, `testify`, `testcontainers-go`, `fx`, `golang-migrate`, `buf`, `moby/moby/client`, `go-git/go-git/v5`, `cli/go-gh/v2`.
