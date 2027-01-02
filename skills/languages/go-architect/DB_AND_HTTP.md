# Go Database Access, HTTP & Pool Guardrails

Companion to [SKILL.md §12](SKILL.md#12-database-access---sqlc-default-sqlx--goembed-alternative) and [SKILL.md §18](SKILL.md#18-production-http-database-pools--transport). Cross-cutting references:
- Migration policy, schema design, and query rules: [sql-architect](../../databases/sql-architect/SKILL.md)
- PostgreSQL engine tuning (`fillfactor`/HOT, WAL, NVMe, server guardrails): [sql-architect POSTGRES.md](../../databases/sql-architect/POSTGRES.md)
- Scaling past a single primary (replicas, decoupling, sharding): [postgres-scaling-architect](../../databases/postgres-scaling-architect/SKILL.md)

## 1. Database access: `sqlc` (default) vs `sqlx` + `//go:embed`

**Default: `sqlc`.** Schema-first, code-generated queries - write named queries in `.sql` files against your real migrated schema, run `sqlc generate`, get back typed Go row structs and query methods, checked at generate-time against the actual database. No ORM magic, no hand-written scanning code, queries stay plain auditable SQL in git.

Worked query file, `sqlc.yaml`, repo method, and layout: [RECIPES.md](RECIPES.md#sqlc-default).

- **Migrations:** `goose` or `golang-migrate` - **forward-only** numbered SQL files in `migrations/` per [sql-architect §7](../../databases/sql-architect/SKILL.md#7-migrations) (no `down` migrations in production; revert with a new forward migration; maintain legacy up/down pairs only when a project explicitly requires them). `sqlc`'s `schema:` reads the same migration files, so schema drift between the two is impossible by construction.
- **Regeneration:** run `sqlc generate` in CI (or a pre-commit hook) and fail the build if the generated tree differs from what's committed - generated code is committed, not built on the fly.
- **sqlc output lives in `<ctx>/postgres/gen/`.** Keep it next to the queries that own it under `gen/`, matching contract-derived code (OpenAPI, protobuf, JSON Schema) so one rule covers all generated output (`**/gen/**`). Name the Go package for what it provides (`package db` or `sqlcgen`), since `gen/` is a directory convention, not a package name. Existing repos using `<ctx>/postgres/db/` may keep it until migrated.

**Alternative: `jmoiron/sqlx` + `//go:embed`.** Reach for this when a query needs genuine runtime composition sqlc's static named-query model can't express (e.g. an arbitrary number of optional filter clauses), or when a package deliberately avoids a codegen step. Write raw SQL in `.sql` files, embed at compile time, execute via `sqlx`'s struct-tag scanning. Example and layout: [RECIPES.md](RECIPES.md#sqlx--goembed-alternative).

- **Dynamic queries:** even here, write the static fragments in `.sql` files and join them in Go rather than building SQL by string concatenation against user input - always use parameter binding.
- Don't mix the two within one repository package - pick per-package, not per-query, so a reader knows which scanning convention to expect from the file layout alone.

## 2. Production HTTP server & outbound client

- **`http.Server` timeouts:** Never call bare `http.ListenAndServe` or a framework's `.Run()` in production. Wrap the handler in `&http.Server{}` with explicit `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, and `IdleTimeout` (be mindful of SSE/streaming routes before setting a tight `WriteTimeout` - keep `WriteTimeout: 0` on streaming servers and enforce per-RPC/request deadlines).
- **Outbound `http.Client`:** Never use `http.DefaultClient` (no timeout) or leave `Transport: nil` under concurrency (`DefaultMaxIdleConnsPerHost` is `2`). Clone `http.DefaultTransport.(*http.Transport).Clone()`, raise `MaxIdleConns`, `MaxIdleConnsPerHost`, and `IdleConnTimeout`, and set an explicit `Client.Timeout`.
- **Body limits & draining:** Always drain `resp.Body` to EOF (`io.Copy(io.Discard, resp.Body)`) before closing on non-2xx/early-return paths so keep-alive sockets are reused. Wrap `io.ReadAll(resp.Body)` with `io.LimitReader`, and cap inbound request bodies with `http.MaxBytesHandler` / `http.MaxBytesReader`.

## 3. Database pools, `pgx` batching & pooler rules

- **Explicit pool bounds (`database/sql` & `pgxpool`):** Always bound pools explicitly (`SetMaxOpenConns`, `SetMaxIdleConns`, `SetConnMaxLifetime`, `SetConnMaxIdleTime`, or `pgxpool.Config` `MaxConns`, `MinConns`, `MaxConnLifetime`, `MaxConnIdleTime`). Never rely on driver defaults (Go's `database/sql` defaults to unlimited open / 2 idle connections). Pass `context.Context` with deadlines to every query and `defer rows.Close()` right after checking the error.
- **Batch write shape (use `pgx` directly on hot write paths, not an ORM):**
  - `pgx.CopyFrom` (`COPY`) for large appends (no `ON CONFLICT` / `RETURNING` / `WHERE`, fires triggers).
  - `UNNEST($1::t[], ...)` or multi-row `INSERT` when upserts or returned rows are needed.
  - `pgx.Batch` / `SendBatch` for heterogeneous statements pipelined in one round trip.
  - Keep batches to hundreds or ~1,000 rows on a live request; move huge backfills to a worker. One round trip and one transaction amortize network latency and WAL fsync across N rows.
- **Behind a transaction-mode pooler (PgBouncer):**
  - Choose **one** prepared-statement strategy and never mix: either enable PgBouncer's prepared-statement support (`max_prepared_statements > 0`) **or** set pgx `cfg.ConnConfig.DefaultQueryExecMode = pgx.QueryExecModeExec` to skip the statement cache.
  - Keep session state out of pooled connections (no bare `SET`, `pg_advisory_lock`, `LISTEN`, or temp tables). Use `SET LOCAL` / `pg_advisory_xact_lock` inside explicit transactions.
  - Size PgBouncer `default_pool_size` per DB/user for Postgres, not for Go goroutines (`MaxConns` is not the DB budget when a pooler sits in front).
- **Server guardrails:** set `statement_timeout`, `lock_timeout`, and `idle_in_transaction_session_timeout` as database/role defaults, not only via Go context deadlines. Engine-level tuning details live in [sql-architect POSTGRES.md](../../databases/sql-architect/POSTGRES.md#write-path-and-tuning).

```go
// pgxpool baseline with explicit bounds and optional PgBouncer tx-mode exec mode.
cfg, err := pgxpool.ParseConfig(dsn)
if err != nil {
    return nil, err
}
cfg.MaxConns = 25
cfg.MinConns = 5
cfg.MaxConnLifetime = 5 * time.Minute
cfg.MaxConnIdleTime = time.Minute
// Pick ONE behind transaction-mode PgBouncer:
// cfg.ConnConfig.DefaultQueryExecMode = pgx.QueryExecModeExec
pool, err := pgxpool.NewWithConfig(ctx, cfg)
```
