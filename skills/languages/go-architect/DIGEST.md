# go-architect (digest)

Go 1.27: enums, structs, generics, interfaces, concurrency, errors, config, HTTP/DB, lint, layout.

## Always-on rules
- Enums: named type, `iota`, `String()` (`1 << iota` bitmasks). Sentinels for `errors.Is`, `errors.Join`, `fmt.Errorf("op: %w")`.
- Package order: type -> const -> var -> func; extract repeated literals. Structs largest-field-first, `New...` + functional options.
- Typed structs over `map[string]any`; prefer `cmp`, `slices`, `maps`, `iter`, `log/slog`, `math/rand/v2` (`crypto/rand` secrets), `net.JoinHostPort`, `encoding/json/v2` on hot paths. Builtin `min`/`max`, `new(expr)`; `slices`/`maps`/`cmp` over local helpers.
- Generics: generic methods for type-scoped helpers (interface methods may not be generic); omit redundant type args; Go 1.27 infers generic funcs assigned to `func` types.
- Config: `knadh/koanf` v2 (env + file + flag); `spf13/viper` only when migrating an existing repo.
- Literals: `0b`/`0o` bases, hex for byte/bit masks, `_` separators for >=5-digit literals, named constants, `time` unit constants for durations.
- Interfaces where used (1-3 methods); accept interfaces, return concrete. `iter.Seq[T]` for large/cursor streams; `[]T` for small bounded sets.
- Embed `sync.RWMutex` above guarded fields; `sync.WaitGroup.Go`; `context.Context` first arg; `signal.NotifyContext`. Set `GOMEMLIMIT` (~80-90%) in containers; drop `automaxprocs`.
- HTTP/DB: `&http.Server{}` explicit timeouts; clone `http.DefaultTransport` + `Client.Timeout`; drain `resp.Body`; `io.LimitReader`/`http.MaxBytesHandler`; bound DB pool/lifetimes, `defer rows.Close()`.
- Batches: `CopyFrom` appends, `UNNEST`/multi-row upserts, `pgx.Batch` mixed; behind tx-mode pooler use PgBouncer prepared statements or pgx `QueryExecModeExec`, not both; set query/lock/idle-in-tx timeouts.
- DB: sqlc committed + drift-checked (`sqlx` + `//go:embed` only when sqlc can't). Constructor DI; container only at composition root; libs export `New(...)`.
- Tests: table-driven, `package x_test`, `t.Parallel()`, `t.Helper()`, `t.TempDir()`, `testing/synctest`. Lint: golangci-lint v2, `gofmt`/`goimports`, `go fix`, `deadcode -test ./...`.
- Layout: thin `cmd/`, composition in `internal/<service>`, binaries in `bin/`; `gen/` beside consumer; no `internal/{app,core,domain,shared}`; adapters `<ctx>/{postgres,client/<proto>,<proto>}/`; typed SDKs over `os/exec`; no hyphens in new module paths or `cmd/` names. `go.work`: relative `use` paths; modules are bounded contexts/clients/contracts, never per package or `cmd/`; never vendor first-party siblings under `third-party/`.

## Hard constraints
- Never embed `context.Context`, force error type assertions, panic outside init, or use `http.DefaultClient` / bare `http.ListenAndServe` / untuned DB pools.
- Never name packages `util`, `common`, `helpers`, `shared`, `types`, `model`; no `init()`, globals, or `adapter`/`adapters` folders.
- Never name another context's type in a port signature; `golangci` `exclusions.rules[].path` is a regex (`(a|b)`, not `{a,b}`).
- Never build SQL by concatenation, use anonymous interfaces, or leave `use .` as sole `go.work` entry.

Full guide: invoke the go-architect skill.
