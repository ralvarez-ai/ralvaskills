# go-architect (digest)

Go 1.27: enums, structs, generics, interfaces, concurrency, errors, config, HTTP/DB, lint, layout.

## Always-on rules
- Enums: named type, `iota`, `String()` (`1 << iota` bitmasks). Sentinels for `errors.Is`, `errors.Join`, `fmt.Errorf("op: %w")`.
- Package order: type -> const -> var -> func. Structs largest-first, `New...` + functional options.
- Typed structs over `map[string]any`; prefer `cmp`, `slices`, `maps`, `iter`, `log/slog`, `math/rand/v2` (`crypto/rand` secrets), `net.JoinHostPort`, `encoding/json/v2`, `min`/`max`, `new(expr)`.
- Generics: generic methods allowed (not on interfaces); omit redundant type args; Go 1.27 infers funcs assigned to `func` types.
- Config: `knadh/koanf` v2 (`viper` legacy only). Literals: `0b`/`0o`/hex, `_` for >=5 digits, named constants, `time` units.
- Interfaces where used (1-3 methods); accept interfaces, return concrete. `iter.Seq[T]` for streams; `[]T` for small sets.
- Embed `sync.RWMutex` above guarded fields; `WaitGroup.Go`; `context.Context` first; `signal.NotifyContext`; `GOMEMLIMIT` (~80-90%); drop `automaxprocs`.
- HTTP/DB: explicit `&http.Server{}` timeouts; clone `http.DefaultTransport` + `Client.Timeout`; drain `resp.Body`; `LimitReader`/`MaxBytesHandler`; bound pools, `defer rows.Close()`.
- Batches: `CopyFrom` appends, `UNNEST`/multi-row upserts, `pgx.Batch` mixed. Behind tx-mode pooler: PgBouncer prepared stmts or `QueryExecModeExec`, never both; set server timeouts.
- DB: sqlc committed + drift-checked (`sqlx` + `//go:embed` fallback); forward-only migrations. Constructor DI; container only at composition root.
- Tests: table-driven, `package x_test`, `t.Parallel()`, `t.Helper()`, `t.TempDir()`, `testing/synctest`. Lint: golangci-lint v2, `gofmt`/`goimports`, `go fix`, `deadcode -test ./...`.
- Layout: thin `cmd/`, binaries in `bin/`, `gen/` beside consumer, no `internal/{app,core,domain,shared}`; adapters `<ctx>/{postgres,client/<proto>,<proto>}/`; typed SDKs over `os/exec`; no hyphens in new modules/`cmd/`. `go.work`: relative `use`, bounded-context modules, no `third-party/` forks.

## Hard constraints
- Never embed `context.Context`, force error type assertions, panic outside init, or use `http.DefaultClient` / bare `http.ListenAndServe` / untuned DB pools.
- Never name packages `util`, `common`, `helpers`, `shared`, `types`, `model`; no `init()`, globals, or `adapter`/`adapters` folders.
- Never name another context's type in a port signature; `golangci` `exclusions.rules[].path` is a regex (`(a|b)`, not `{a,b}`).
- Never build SQL by concatenation, use anonymous interfaces, or leave `use .` as sole `go.work` entry.

Full guide: invoke the go-architect skill.
