---
name: go-architect
version: 1.29.0
description: Go 1.27 architectural standards - memory-aligned structs, typed enums, interface design, goroutine safety, iterators, idiomatic errors, package and adapter naming (client/<protocol>, postgres/, inbound <protocol> packages) with the shared cross-context vocabulary package, co-located gen/ layout for generated contract code, sqlc (default) and sqlx + //go:embed SQL patterns, pgx batching and pooler rules, go.work multi-module layout, and the two app-repo shapes for a Go module with a SPA (module at the root + web/, or backend/ + frontend/, module path, cmd/internal pairing). Use when writing, reviewing, or scaffolding Go code, naming or placing a shared package, or deciding where a Go module, its generated code and its frontend live in a repo.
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

- **Naming:** Short, lowercase, single-word, and named for what it *provides*, not what it contains. `util`, `common`, `helpers`, `shared`, `types`, `model` and `core` are catch-alls: [Go's package-name guidance](https://go.dev/blog/package-names) and the Google style guide call them uninformative, and the name becomes a permanent prefix at every call site (`jwt.Sign`, not `util.Sign`). A helper used once stays unexported next to its caller; promote it only when a second package needs it, and split a growing bucket by concept.
- **Layout:** Organize by domain/feature, not by technical layer.
- **Cross-context vocabulary (single-module repo):** when several contexts genuinely share value types or pure rules, give them one top-level package named for the vocabulary it provides - `money` (`money.Currency`), `permission` (`permission.EntryRead`), or the domain word itself (`finance.Money`, `finance.Action`). DDD's `kernel`/`domain` are acceptable but generic; `shared`/`common` are not. Prefer the focused name when the domain word is already a context. Keep it to value objects and pure functions - no DB, no identity, no behaviour one context would want to change alone - and split it when it holds unrelated clusters. `pkg/` stays vocabulary-free and technology-shaped, and exists only when an external module imports it - otherwise the code is `internal/`; do not mix the two.
- **A `port/` folder is not a package shape.** The interfaces a context declares belong in its root package (`ledger/sale` declares `Sales` in `inbound.go` and `Repository` in `port.go`), where the implementations already import the domain types. A separate `port` package survives only when a cycle or a cross-context contract forces it, and then it is named for the contract, not the role: `coreapi`, not `port`. The same rule rejects `adapter/` and `adapters/` as folder names - every entry inside them is already named for what it adapts (`artifactstore`, `jobstore`, `workerio`), and the bucket hides the dependency direction the rank test ranks on.
- **Ports never name another context's type.** A port (an interface or func type in a context root) may use the shared vocabulary, `pkg` and the standard library; a sibling context's exported type couples the models and belongs either in the shared package or in a consumer-local interface. Enforce it with an AST test over port signatures, not only the import rank test - an allowlisted import can still leak a type.
- **No layer bucket at the root.** `internal/app`, `internal/application`, `internal/services`, `internal/core`, `internal/domain` and `internal/shared` name a category, not the work; name each package for what it does and let `internal/` be the privacy boundary. A layer folder belongs inside a feature (`<feature>/core`), not above unrelated contexts. See [LAYOUTS.md](LAYOUTS.md#cross-cutting-rules-all-layouts).
- **Directory = package.** Splitting a package to hit a file count changes the import path, package name, and exported surface - split on a real seam, not on size. Many well-named files in one package is normal (`net/http`, `go/types`); the folder's navigability, not the count, is the trigger. See [code-design-refactor §4](../../refactoring/code-design-refactor/SKILL.md#4-extract).
- **Generated contract code lives in `gen/` beside its consumer.** A package that is partly generated and partly hand-written must be split: the hand-written code stays in the parent (`internal/api/client/`), the generated code moves to `gen/` (`internal/api/gen/client/`). Never move hand-written code into `gen/` to keep a package together. `gen/` is the directory name, not the package name: name the package for what it provides (`apigen`, `wire`, `schemas`). Generated packages are leaves: hand-written code imports them, never the reverse. Split server and client types when both exist (`internal/api/gen/server/`, `internal/api/gen/client/`). See [LAYOUTS.md](LAYOUTS.md#generated-code-and-sql).
- **Domain modeling & interface placement:** See [hexagonal-architecture](../../design/hexagonal-architecture/SKILL.md) for ports/adapters and [ddd-architect](../../design/ddd-architect/SKILL.md) for aggregates/bounded contexts. For `go.work` multi-module layout, see §16.

## 11. Dependencies & Logging

- **Injection:** Pass dependencies via constructors. No global state, no package `init()` setups. For larger graphs use `uber-go/fx` or `google/wire`.
- **The container lives at the composition root, never in a library.** A library exposes `New(deps...)` and never imports `fx`/`wire` - doing so drags the container into every consumer. When a graph is large, the *deployable* owns the container (`internal/<service>`, `internal/bootstrap`, `cmd/`); libraries stay constructor-only. Optional courtesy for `fx` users: ship an `fx.Module` in a dedicated subpackage (`<pkg>/fxmod`) that groups the `fx.Provide`s for the library's constructors - whoever uses `fx` includes it, whoever doesn't calls `New` by hand, and the library stays DI-agnostic.
- **Ports and constructors live in the packages; the container lives at the edge.** The rest of the code sees only interfaces - the DI framework never leaks past the composition root (see [hexagonal-architecture §2](../../design/hexagonal-architecture/SKILL.md#2-dependency-direction---always-inward)).
- **Config:** `knadh/koanf` (v2) for layered env + file + flag configuration - typed, provider-based (file, env, flag), no global registry. `spf13/viper` is legacy: keep it only while migrating an existing repo, never in new code.
- **Logging:** `log/slog` (stdlib), see §5. Structured, context-aware.

## 12. Database access - sqlc (default), sqlx + `//go:embed` (alternative)

**Default: `sqlc`.** Schema-first, code-generated queries - write named queries in `.sql` files against your real migrated schema, run `sqlc generate`, get back typed Go row structs and query methods, checked at generate-time against the actual database. No ORM magic, no hand-written scanning code, queries stay plain auditable SQL in git.

Examples (query file, `sqlc.yaml`, repo method, layout): [RECIPES.md](RECIPES.md#sqlc-default).

- **Migrations:** `goose` or `golang-migrate` - versioned up/down pairs in `migrations/`. `sqlc`'s `schema:` reads the same migration files, so schema drift between the two is impossible by construction.
- **Regeneration:** run `sqlc generate` in CI (or a pre-commit hook) and fail the build if the generated tree differs from what's committed - generated code is committed, not built on the fly.
- **sqlc output lives in `<ctx>/postgres/gen/`.** Keep it next to the queries that own it under `gen/`, matching contract-derived code (OpenAPI, protobuf, JSON Schema) so one rule covers all generated output (`**/gen/**`). Name the Go package for what it provides (`package db` or `sqlcgen`), since `gen/` is a directory convention, not a package name. Existing repos using `<ctx>/postgres/db/` may keep it until migrated.

**Alternative: `jmoiron/sqlx` + `//go:embed`.** Reach for this when a query needs genuine runtime composition sqlc's static named-query model can't express (e.g. an arbitrary number of optional filter clauses), or when a package deliberately avoids a codegen step. Write raw SQL in `.sql` files, embed at compile time, execute via `sqlx`'s struct-tag scanning. Example and layout: [RECIPES.md](RECIPES.md#sqlx--goembed-alternative).

- **Dynamic queries:** even here, write the static fragments in `.sql` files and join them in Go rather than building SQL by string concatenation against user input - always use parameter binding.
- Don't mix the two within one repository package - pick per-package, not per-query, so a reader knows which scanning convention to expect from the file layout alone.

## 13. Generics

- **Usage:** Data structures and utility functions only. If an interface would serve, prefer it.
- **Generic methods (Go 1.27):** a method may declare its own type parameters - `func (b Box[T]) Grab[U any](f func(T) U) U` - while interface methods may not. Use them for type-scoped helpers instead of duplicating a free function per type.
- **Self-referential constraints (Go 1.26):** `type Adder[A Adder[A]] interface { Add(A) A }` is valid - useful for fluent-style domain types.
- **Type aliases with type params (Go 1.24):** `type IntMap[V any] = map[int]V`.
- **Inference first:** omit explicit type arguments when inference works (`Append(s, x)`, not `Append[Item](s, x)`).
- **Function-type inference (Go 1.27):** assigning or converting a generic function to a `func` type infers its type parameters - with `func Map[T, U any](s []T, g func(T) U) []U`, then `var f func([]int) []string = Map`. No hand-written adapter needed.

## 14. Tooling

- **`exclusions.rules[].path` is a regex, not a glob.** `identity/(a|b)/` matches; `identity/{a,b}/` matches nothing and silently disables the rule, so a brace list reads as an exemption that never applies. The same is true of a path that no longer exists after a directory rename: when you move a package, retarget every `path:` that named it and prove the rule still bites (deny a package the code imports and watch the finding appear). `exclusions.paths` (the plain list) is a glob and takes `**`.
- **Lint:** `golangci-lint` **v2** - a single binary that aggregates `staticcheck`, `govet`, `gofmt`, `goimports`, `revive`, and dozens more. Pin via `.golangci.yml` (v2 config schema). Run on every commit and in CI. Treat warnings as errors. Drop-in template: [`assets/golangci.yml`](assets/golangci.yml) - copy to your project root as `.golangci.yml` and set `goimports.local-prefixes` to your module path.
  - **Essential linters:** `govet`, `staticcheck`, `unused`, `gocritic`, `revive`, `errorlint`, `gosec`, `misspell`, `sloglint`, `godoclint`.
  - **Code quality:** `nolintlint` validates that `//nolint` directives are specific and actually suppress something - enforces intentional, clean ignores. `varnamelen` enforces minimum variable name length (catches `x`, `i` outside loops; configure `max-distance: 5, min-name-length: 1`). `errname` ensures error types follow convention (`ErrFoo`, `FooError`) - complements §1's sentinel error pattern.
  - **Idiomatic patterns:** `prealloc` detects slices that could pre-allocate capacity - idiomatic Go performance practice. `reassign` flags package variable reassignment in favor of const/new-var idiom. `makezero` catches unintended zero-length slice declarations. `predeclared` prevents shadowing Go builtins. `recvcheck` ensures method receiver types are consistent within an interface. `dogsled` flags excessive blank identifiers (e.g., `_, _, _, v := ...` suggests destructuring instead). `mirror` catches bytes/strings type mismatches (e.g., comparing `[]byte` to `string` idiomatically). `exptostd` replaces `golang.org/x/exp` packages with stdlib equivalents - use stdlib for idiomatic Go. `modernize` suggests modern Go simplifications (range-over-int, slices API, etc.).
  - **Duplication & magic values:** `dupl` (structural clones), `goconst` (repeated string literals), `mnd` (magic numbers) - all push toward named constants/enums (see §1).
  - **Complexity & size:** `nestif`, `gocognit` (cognitive complexity), `maintidx` (maintainability index), plus revive's `file-length-limit` and `argument-limit` rules - catch functions/files that should be split before they rot.
  - **Declaration structure:** `decorder` enforces file-level `type → const → var → func` ordering (decorder's default). Set `disable-dec-order-check: false` in your `.golangci.yml` to enable (see §1). `gochecknoinits` flags `init()` outright (see §11).
  - **Interfaces & enums:** `interfacebloat` caps interface method count, `ireturn` enforces concrete returns (see §4); `exhaustive` forces enum-typed `switch` statements to cover every value; `forbidigo` bans `map[string]interface{}`/`map[string]any` in favor of typed structs (see §2) - requires careful regex tuning for your codebase (consider enforcing struct typing via code review if regex patterns get unwieldy; reference patterns live inline under `linters.settings.forbidigo` in `assets/golangci.yml`).
  - **modernize** (standalone linter, golangci-lint v1.57+): all checks on by default - catches `range n` (Go 1.22+), `slices.Sort`, `slices.Contains`, `maps.Keys`, `maps.Values`, etc. If too noisy, constrain via `modernize.settings` (e.g., `forRangeInts: true` only).
  - **intrange** (standalone linter): opt-in (not enabled in `assets/golangci.yml`, since `modernize` already covers `forRangeInts`) - flags `for i := 0; i < n; i++` where `range n` is cleaner. Lightweight alternative to the `modernize` coverage.
  - **copyloopvar** / **perfsprint**: modernization nudges - `copyloopvar` flags now-redundant `x := x` loop-variable copies (Go 1.22+ semantics), `perfsprint` suggests faster alternatives to `fmt.Sprintf`/`fmt.Errorf` (e.g. `strconv`, `err.Error()`). Both low-noise, safe to enable by default.
  - **Optional: Scoped Linters** (enable when appropriate for your project):
    - `depguard`: Controls allowed imports (e.g., no test frameworks in prod code). Requires careful allowlist configuration per project structure - enable after establishing import boundaries.
  - **Cleanup & ordering:**
    - `unparam`: Reports unused function parameters - aids cleanup (can be noisy during refactoring).
    - `funcorder`: Enforces consistent function/method/constructor ordering within types.
  - **Template:** The [`assets/golangci.yml`](assets/golangci.yml) template includes sane defaults for all recommended linters with tested configuration values for `linters.settings`. Copy it to `.golangci.yml` and customize thresholds (e.g., `gocognit.min-complexity` for cognitive complexity) to match your project's complexity profile.
- **Dead code (`deadcode`, opt-in, not golangci-lint):** `unused` only flags unused *unexported* symbols, so an exported function no `main` reaches passes the lint gate forever. Run `deadcode -test ./...` (`golang.org/x/tools/cmd/deadcode`) so tests count as roots - without `-test` every test helper looks dead. It does not follow dynamic dispatch (cobra `RunE`, handler funcs stored in maps), so confirm each hit before deleting. Re-run after a deletion pass: removing one function can be the last use of another. Wire it into its own task target rather than the lint gate, since it needs a `main` to root from. For a shared library with several consumers, run it per consumer with `-filter` and cross-check with `go list -deps`; see [codebase-hygiene-reviewer](../../quality/codebase-hygiene-reviewer/SKILL.md).

- **Doc-comment coverage (opt-in):** the main config disables revive's `exported`/`package-comments` rules - doc coverage isn't part of the standard gate (see §15). Run it on demand with the secondary config [`assets/golangci.doccheck.yml`](assets/golangci.doccheck.yml): `golangci-lint run -c golangci.doccheck.yml ./...`.
- **Repo-level style guards (opt-in, not golangci-lint):** three conventions golangci-lint has no linter for - no one-line function bodies, no decorative separator comments (`// ──`, `# ═══`), no anonymous interfaces (see §4; `interfacebloat` and `ireturn` count methods, they do not ask for a name). Ship as scripts, not lint rules, since existing codebases likely have violations needing a separate cleanup pass first: [`assets/check-no-oneline-functions.sh`](assets/check-no-oneline-functions.sh), [`assets/check-no-separator-comments.sh`](assets/check-no-separator-comments.sh), [`assets/check-no-anonymous-interfaces.sh`](assets/check-no-anonymous-interfaces.sh) (this one is a `go/ast` walker, because a grep cannot tell `type X interface` from an inline one). Wire each into its own task-runner target (see `repo-tooling-architect` §4 for Task/just setup) rather than the main lint gate, so a legacy-codebase failure doesn't block unrelated CI.
- **Generated-location guard (opt-in, not golangci-lint):** a script fails when `*.gen.go`, `*.pb.go`, `*.sql.go`, `*.gen.ts` or `schema.d.ts` sits outside `**/gen/**`. `<ctx>/postgres/gen/` satisfies the rule directly; allowlist tool scaffolding explicitly (`routeTree.gen.ts`, `vite-env.d.ts`, and `**/postgres/db/` only in repos not yet moved to `gen/`). The guard keeps a later hand-written file from drifting into `gen/` and keeps generated output from scattering again.
- **Modernization:** Run `go fix` periodically (revamped in Go 1.26 as push-button modernizers; Go 1.27 adds the `atomictypes`, `embedlit`, `slicesbackward` and `unsafefuncs` modernizers). It rewrites legacy patterns toward current stdlib APIs and respects `//go:fix inline` directives for local refactors. The vet `waitgroup` analyzer was renamed `waitgroupgo` and `fmtappendf` was removed - retarget any config, script or `nolint` directive that names them. Ongoing hygiene, not a one-off.
- **Format:** `gofmt` (built-in) plus `goimports` and `golines` (`max-len: 120`, enabled via `assets/golangci.yml`) - no other formatter, no debate.
- **Build/run:** `go build`, `go test`, `go vet`, `go work` for multi-module repos. Stdlib only - avoid Make/Task wrappers unless multi-language CI demands it.
- **Build output:** binaries land in `<repo>/bin/<name>` (`go build -o bin/<name> ./cmd/<name>`, or the repo's build task when it has one), never a bare `go build ./cmd/<name>` at the root, which writes the binary there under the package name. `.gitignore` holds `/bin/`, `*.exe` and one `/<name>` line per `main` package as a guard, so a stray root build can never be committed. A Windows build keeps its `.exe` suffix in `bin/`.

## 15. Documentation

- **Format:** Exported names get full-sentence comments starting with the identifier name. Include a package-level comment.
- **Style:** Weave parameter and return names into prose (no `@param`). Document specific error conditions.
- **Focus:** Explain *why* (business rules, edge cases) - code already shows *what*.

## 16. Multi-module workspaces (`go.work`)

For repos where `go.work` ties together independently-versioned modules - one per bounded context, plus shared libraries - rather than a single `go.mod`.

- **Module boundary is the real privacy/reuse unit.** Once something is its own module (own `go.mod`), nesting it under a directory named `internal/` adds nothing - Go's `internal/` import restriction is a single-module-tree mechanism and does nothing extra for something already module-isolated. Treat the directory name as organizational labeling, not enforcement. If a service module needs a genuine internal-only boundary, nest a further `internal/` inside that module (`internal/order/internal/wire/`).
- **`pkg/*`** - each subdirectory its own module, for code genuinely shared by 2+ service modules (validation, observability, an RFC 9457 problem-detail mapper). Don't default to creating `pkg/`; per [hexagonal-architecture §7](../../design/hexagonal-architecture/SKILL.md#7-when-not-to-use-it), a shared seam is only real once two consumers need it.
- **Root-level `domain`** - only for value objects/types genuinely shared *across* bounded contexts (e.g. a `Money` type used by both Order and Payment). Most contexts should keep their domain private inside their own service module. A shared root `domain` module is a deliberate Shared Kernel (see [ddd-architect's context-mapping table](../../design/ddd-architect/PATTERNS.md#1-context-mapping-patterns)), not a default.
- **`internal/<service>`** - one bounded context = one module. Structure per [hexagonal-architecture](../../design/hexagonal-architecture/SKILL.md) dependency direction without an `adapters/` bucket (see §10): place implementations as sibling packages named by role and protocol (`postgres/`, `client/<protocol>/`, and inbound `<protocol>/` packages like `rest/`, `grpc/`, `mcp/`). For domain-heavy modules, pair `domain/` and `usecase/` with those sibling implementation packages; keep the composition root in `bootstrap/` (or `internal/wire/`) inside the service module, not a root `app/` bucket. "Service" here means the deployable module itself, not [ddd-architect's Domain/Application Service patterns](../../design/ddd-architect/SKILL.md#7-domain-vs-application-services) - a single `internal/<service>` module typically contains several Application Services inside its `usecase/` layer (e.g. `PlaceOrderService`).
- **`cmd/<service>` vs `internal/<service>`** - keep distinct rather than merging composition into `cmd`. `cmd/<service>/main.go` stays minimal: parse flags/env, wire `signal.NotifyContext`, call into `internal/<service>`, handle the exit code. `internal/<service>` is the actual composition root - DI graph, adapter wiring, server lifecycle - so it's exercisable independently of process-level concerns.
- **Cross-context calls never reach into another context's `domain/` or `adapters/`.** They go through that context's public API (HTTP/gRPC, since each service is a separate deployable in a multi-module workspace). The calling context defines its *own* ports shaped for what it needs (`OrderCreator`, not `order.Repository`) - the same "define interfaces where used" rule from §4, applied across a context boundary. This is the Go-flavored version of [ddd-architect's Customer/Supplier or Open Host Service patterns](../../design/ddd-architect/PATTERNS.md#1-context-mapping-patterns).
- **Scaling past a handful of contexts** - grouping, flat-by-default features, the rank rule and what large Go projects do: see §17.
- **`use` paths are relative.** A `go.work` `use` entry names a module directory relative to the workspace root (`use ./services/order`). A machine-specific absolute path (`use /home/<user>/...`) breaks every other checkout and CI; never commit one.
- **Never an empty `go.work` or a single `use .`** - a workspace with one entry changes how versions resolve and buys nothing; delete it and keep the module's own `go.mod` (see §17 and [LAYOUTS.md](LAYOUTS.md#app-repo-with-a-spa---two-shapes)).
- **A module is a bounded context, a client or a contract - never a package or a binary.** One module per package or per `cmd/` over-splits: every split multiplies `go.mod`/`go.sum`, tags and CI work. Split only for an independent release cadence, a dependency firewall, a team boundary or an extractable context ([LAYOUTS.md module count](LAYOUTS.md#module-count-and-versioning)).
- **Never vendor a first-party sibling repo under `third-party/`.** Depend on it as a module - a workspace `use` locally, a versioned `require` otherwise. A copied tree under a third-party name hides the real dependency and forks the code.
- **The module path names the directory that holds `go.mod`** (see §17 and [LAYOUTS.md](LAYOUTS.md#app-repo-with-a-spa---two-shapes)).
- **Full worked example** - an order-owning service plus a checkout orchestrator service, with code - lives in [RECIPES.md](RECIPES.md).

## 17. Layout at scale (large repos)

§16 is the default. For a repo that has outgrown it, **there is no single correct layout - only better fits for a project's shape.** [LAYOUTS.md](LAYOUTS.md) is the catalogue (library, flat by concept, feature-first, escalated, grouped at the root, multi-module, layer-first), each with its trade-off, plus sections on module count, process types, generated code, cross-context communication, tests, ownership and layout smells, and a per-project review checklist. Review it per project and re-review when contexts, binaries or teams change.

Principles that hold across them:

- **Default to the lightest layout that fits.** Feature/context first, flat by default; escalate to `core/` + use cases + sibling role/protocol packages (`postgres/`, `client/<proto>/`, `<proto>/`) only when a feature is domain-heavy.
- **Implementations are sibling subpackages named by role and protocol** (`postgres/`, `client/rest`, `client/grpc`, and `mcp/` for inbound handlers); interfaces are declared next to their consumer. See [LAYOUTS.md adapter names](LAYOUTS.md#adapter-names-role-and-protocol).
- **Enforce the dependency direction with a test**, not prose - see [LAYOUTS.md cross-cutting rules](LAYOUTS.md#cross-cutting-rules-all-layouts).
- **Group contexts at the root by area** (not a generic `contexts/`) past ~7; extract a group as a module past ~8-10 or with its own team.
- **No infrastructure in the model; wire schemas in `contracts/`; no stutter; name the composition root for what it is, not `app`.**
- **Layer-first (`core/<ctx>`, `services/<ctx>`, `adapters/<ctx>`) is a valid but suggestive option** - it trades context extractability for a trivial rank rule.
- **App repo with a SPA: two shapes, pick one per repo and record it.** (A) the module at the repo root with the SPA in `web/`, the ecosystem majority; (B) `backend/` with a sibling `frontend/`, for monorepos where the SPA is the product. Both: the module path names the directory that holds `go.mod`, one composition root per binary with a wiring-only `main.go`, operational dirs (`config/`, `bin/`, `scripts/`) only at the root, `go.work` only for real second modules (never a single `use .`), binaries named for the process, and a `.gitkeep` for every directory an embed or a bind mount needs. Trees, the choice table, the frontend-directory naming rule and the embed routes are in [LAYOUTS.md](LAYOUTS.md#app-repo-with-a-spa---two-shapes).
- **An adapter never imports another adapter's SDK** - a REST client shared with a CLI must not pull the MCP SDK for a helper; the caller owns credential resolution.
- **No hyphens in new module paths or in any `cmd/<name>` directory.** Use lowercase letters and digits, so the imported path and the binary name read as one word (`cmd/registrygen`, not `cmd/generate-registry`). Hyphenated module paths that already exist are grandfathered - do not rename one just to satisfy the rule; the ban binds new modules, and `cmd/` names always. The host and owner keep their own names; the check skips them. A dash inside a file (comments, strings, prose) is fine. Check: [`assets/check-no-dash-names.sh`](assets/check-no-dash-names.sh) audits `cmd/*` by default; `--modules` adds the module-path audit for new modules.

## 18. Production HTTP, Database Pools & Transport

- **`http.Server` timeouts:** Never call bare `http.ListenAndServe` or a framework's `.Run()` in production. Wrap the handler in `&http.Server{}` with explicit `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, and `IdleTimeout` (be mindful of SSE/streaming routes before setting a tight `WriteTimeout`).
- **Outbound `http.Client`:** Never use `http.DefaultClient` (no timeout) or leave `Transport: nil` under concurrency (`DefaultMaxIdleConnsPerHost` is `2`). Clone `http.DefaultTransport.(*http.Transport).Clone()`, raise `MaxIdleConns`, `MaxIdleConnsPerHost`, and `IdleConnTimeout`, and set an explicit `Client.Timeout`.
- **Body limits & draining:** Always drain `resp.Body` to EOF (`io.Copy(io.Discard, resp.Body)`) before closing on non-2xx/early-return paths so keep-alive sockets are reused. Wrap `io.ReadAll(resp.Body)` with `io.LimitReader`, and cap inbound request bodies with `http.MaxBytesHandler` / `http.MaxBytesReader`.
- **Database pools (`database/sql` & `pgxpool`):** Always bound pools explicitly (`SetMaxOpenConns`, `SetMaxIdleConns`, `SetConnMaxLifetime`, `SetConnMaxIdleTime` or `pgxpool` `MaxConns`, `MinConns`, `MaxConnLifetime`, `MaxConnIdleTime`). Pass `context.Context` with deadlines to every query, `defer rows.Close()` right after checking the error, and use bulk `COPY` (`pgx.CopyFrom`) or `pgx.Batch` instead of looped single inserts.
- **Batch write shape:** `pgx.CopyFrom` (`COPY`) for large appends (no `ON CONFLICT`/`RETURNING`/`WHERE`, fires triggers); `UNNEST($1::t[], ...)` or multi-row `INSERT` when upserts or returned rows are needed; `pgx.Batch`/`SendBatch` for heterogeneous statements in one round trip. Keep batches to hundreds or ~1,000 rows on a live request; move huge backfills to a worker.
- **Pooler & server guardrails:** behind a transaction-mode pooler (PgBouncer), either enable its prepared-statement support (`max_prepared_statements > 0`) or set pgx `DefaultQueryExecMode = pgx.QueryExecModeExec` to skip the statement cache - never mix; keep session state out (bare `SET`, `pg_advisory_lock`, `LISTEN`, temp tables). Set `statement_timeout`, `lock_timeout` and `idle_in_transaction_session_timeout` as database/role defaults, not only via context deadlines.

## Canonical libraries

See [STACK.md](STACK.md) for the full pinned list - koanf (config), validator, cobra/pflag, gin, sqlc (default), sqlx (fallback), grpc, protobuf-go, testify, fx, golang-migrate, buf.
