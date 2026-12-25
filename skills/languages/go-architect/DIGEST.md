# go-architect (digest)

Go 1.27: enums, structs, interfaces, concurrency, errors, DB, packages, lint, go.work, layout.

## Always-on rules
- Enums: named type, `iota`, `String()`; `1 << iota` for bitmasks.
- Export sentinel errors for `errors.Is`; `errors.Join` to aggregate; wrap `fmt.Errorf("op: %w")`.
- Package level: one block per kind, type -> const -> var -> func; a literal used twice becomes a constant.
- Structs: largest field first; `New...` constructors; functional options for complex setup.
- Typed structs over `map[string]any`; prefer `cmp`, `slices`, `maps`, `iter`, `log/slog`, `math/rand/v2` (`crypto/rand` for secrets); `net.JoinHostPort`, never `fmt.Sprintf`.
- JSON (Go 1.27): prefer `encoding/json/v2` / `jsontext` with concrete structs on hot paths; 3rd-party JSON engines only after `pprof`.
- Interfaces where used, 1-3 methods; accept interfaces, return concrete types.
- `iter.Seq[T]` for large, short-circuitable or cursor-backed sequences; `[]T` for small bounded results.
- Embed `sync.RWMutex` directly above the fields it guards; `sync.WaitGroup.Go`; `time.Minute`, not `time.Second * 60`.
- `context.Context` first for blocking or I/O; `signal.NotifyContext` for shutdown.
- Containers: rely on native cgroup-aware `GOMAXPROCS` (drop `automaxprocs`); set `GOMEMLIMIT` (~80-90% of container limit) for memory-bounded services.
- HTTP/DB transport: wrap handlers in `&http.Server{}` with `ReadHeaderTimeout`/`ReadTimeout`/`WriteTimeout`/`IdleTimeout`; clone `http.DefaultTransport` (raise `MaxIdleConnsPerHost`) + set `Client.Timeout`; drain `resp.Body` to EOF before close; bound reads with `io.LimitReader` and `http.MaxBytesHandler`; bound `database/sql` & `pgxpool` connections and lifetimes, `defer rows.Close()`, batch bulk writes (`CopyFrom`/`pgx.Batch`).
- Tests: table-driven, `package x_test`, `t.Parallel()`, `t.Helper()`, `t.TempDir()`, `testing/synctest` for async.
- DB: sqlc by default, generated code committed and drift-checked, never hand-edited; sqlx + `//go:embed` only where sqlc cannot express the query; never mix the two.
- Contract code in a `gen/` beside its consumer; split mixed packages; keep sqlc output with its context.
- DI through constructors; container only at the composition root; libraries export `New(deps...)` and never import fx or wire.
- Lint: golangci-lint v2 template, `gofmt` + `goimports`, `go fix` periodically; `deadcode -test ./...` and confirm each hit.
- Packages: short, lowercase, named for what they provide; one top-level vocabulary package; `pkg/*` only when an external module imports it.
- Thin `cmd/` main; composition root in `internal/<service>`; binaries to `<repo>/bin/` (`-o`), `.gitignore` guards them.
- Typed SDKs over `os/exec` (`moby/client`, `go-gh`, `go-git`, `net/http`); keep CLI for `podman` parity, `compose`, or SSH/GPG `git`.
- No layer bucket (`internal/app`, `core`, `domain`, `shared`); `internal/` is privacy, not a layer.
- Adapters: `<ctx>/postgres/`, `<ctx>/client/<protocol>/` outbound, `<ctx>/<protocol>/` inbound; no `remote/`, `transport/` or `handler/`; servers at `internal/api` and `internal/grpcserver`.
- Module paths and `cmd/<name>` carry no hyphens; use lowercase letters and digits.

## Hard constraints
- Never embed `context.Context`; never force an error type assertion (use `ok` or `errors.As`); never panic outside init.
- Ports live in the context root; a `port/` folder only for a cycle or a cross-context contract, named for the contract (`coreapi`); `adapter`/`adapters` are never folder names.
- golangci `exclusions.rules[].path` is a regex: `(a|b)` matches, `{a,b}` matches nothing; a stale path disables the rule.
- Never `http.DefaultClient`, bare `http.ListenAndServe`, or untuned default DB pools in production.
- Never name a package `util`, `common`, `helpers`, `shared`, `types` or `model`; no `init()`, no global state.
- Never name another context's exported type in a port signature; use the shared vocabulary or a consumer-local interface.
- Never build SQL by concatenation; bind parameters. No anonymous interfaces. Never `use .` as the only `go.work` entry.

Invoke the full skill when: writing, reviewing or scaffolding Go code, or placing a Go module and its SPA.

Full guide: invoke the go-architect skill.
