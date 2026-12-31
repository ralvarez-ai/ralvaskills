---
name: sql-architect
version: 1.4.0
description: SQL standards - UUID v7 PKs, snake_case, soft delete, forward-only migrations, parameter binding, N+1 prevention, EXPLAIN-driven indexing, write amplification (fillfactor/HOT, WAL) and server guardrails. PostgreSQL 18 primary; MySQL 9 and SQLite 3.53 noted. Use when designing schemas, writing queries, or auditing a database layer.
---

# SQL Architecture & Database Standards

Targets **PostgreSQL 18** as the primary engine; MySQL 9 and SQLite 3.53 noted where they differ. See [STACK.md](STACK.md) for pinned tool versions.

## 1. Schema design

- **Primary key:** `id UUID PRIMARY KEY DEFAULT uuidv7()` on every table. UUID v7 is sortable, distributed-friendly, and doesn't leak counts via URLs. PG 18 has native `uuidv7()`; on earlier engines use an extension or app-generated UUID v7.
- **Natural identifiers stay UNIQUE:** the surrogate `id` is for joins; domain meaning lives in uniqueness on natural keys (`email`, `slug`, `iso_code`). On soft-deleted tables, use a partial unique index (`CREATE UNIQUE INDEX users_email_active_key ON users (email) WHERE deleted_at IS NULL`) so deleted values can be reused; reserve plain `UNIQUE` for hard-deleted or append-only tables.
- **Foreign keys:** always declared at the DB level (`REFERENCES other(id) ON DELETE RESTRICT` by default). Never enforce relationships in app code alone.
- **NOT NULL by default.** Make NULL an explicit, justified choice - every nullable column should have a documented reason.
- **CHECK constraints:** push invariants into the DB (`CHECK (price >= 0)`, `CHECK (status IN (...))`). They survive bad code paths.
- **Audit columns (opt-in):** `created_at` + `updated_at` (`timestamptz NOT NULL DEFAULT now()`) on tables whose rows change after creation. Skip on pure lookup tables (`countries`, `currencies`) and event/log tables (where `event_at` alone is enough).
- **Soft delete (default):** `deleted_at timestamptz NULL`. Pair with partial indexes (`CREATE INDEX ... WHERE deleted_at IS NULL`) and partial unique indexes on natural keys (above) so queries stay fast and natural keys stay reusable. Use **hard delete** only when GDPR/compliance requires it, or for append-only event tables where deletion never makes sense.

## 2. Naming conventions

- **Tables:** `snake_case`, **plural** (`users`, `order_items`).
- **Columns:** `snake_case`, **singular** (`email`, `created_at`).
- **PK:** always `id`.
- **FKs:** `<reftable_singular>_id` (`user_id`, `order_id`).
- **Indexes (PostgreSQL):** `<table>_<cols>_idx`; unique `<table>_<cols>_key`; partial `<table>_<cols>_active_idx` - matches Postgres's own auto-generated names. MySQL and SQLite differ - see [ENGINES.md](ENGINES.md).
- **Constraints:** `<table>_<purpose>_check`, `<table>_<purpose>_fkey`.
- **Sequences:** PG generates them; rename only if necessary, never reference manually - UUID v7 PKs avoid the need.

## 3. Indexing strategy

- **Index every FK column** - JOINs without indexes are silent killers.
- **B-tree** is the default. **GIN** for arrays / JSONB containment. **GiST** for ranges / geometry. **BRIN** for huge append-only tables sorted by time.
- **Composite index column order (ESR):** **Equality, Sort, Range** regardless of selectivity - put equality predicates (`=`) first, then `ORDER BY` sort columns, then range predicates (`<`, `>`, `BETWEEN`). Placing a high-selectivity range column before an equality column breaks index scans and cursor sort order. Use selectivity and prefix reuse only to break ties among equality columns. The composite index `(a, b)` can serve `WHERE a = ?` and `WHERE a = ? AND b = ?` - not `WHERE b = ?` alone.
- **Partial indexes** for soft-deleted rows (`... WHERE deleted_at IS NULL`) and other common filters.
- **Don't over-index.** Each index slows writes and consumes RAM. Add one only when `EXPLAIN ANALYZE` proves a real query needs it.
- **Drop unused indexes.** PG: query `pg_stat_user_indexes` periodically; remove any with `idx_scan = 0`.

## 4. Query patterns

- **Parameter binding always.** `WHERE id = $1` - never string-concatenate user input. It is the most common SQL injection vector.
- **Explicit columns.** `SELECT id, email, created_at FROM users` - never `SELECT *` in production code (breaks on schema additions, returns extra bytes).
- **`RETURNING` on writes.** `INSERT ... RETURNING id, created_at` saves a round-trip and surfaces server defaults.
- **`ON CONFLICT` for upserts.** `INSERT ... ON CONFLICT (email) WHERE deleted_at IS NULL DO UPDATE SET ...` - atomic, no race. When targeting a partial unique index, include the exact index `WHERE` predicate or Postgres fails with `no unique or exclusion constraint matching the ON CONFLICT specification`.
- **Pagination = cursor, not OFFSET.** `WHERE (created_at, id) < ($1, $2) ORDER BY created_at DESC, id DESC LIMIT 20`. OFFSET is O(N) on every page.
- **Text & code search:** stay inside Postgres (`immutable_unaccent` + weighted `tsvector` + `pg_trgm` `word_similarity` + normalized code indexes) up to ~10k rows; keep ranked lookup queries separate from keyset-cursor list endpoints - see [POSTGRES.md](POSTGRES.md#search-patterns).
- **CTEs (`WITH`) for readability**, but be aware PG ≤ 11 materializes them (perf cliff). PG 12+ inlines unless `MATERIALIZED` is forced.

## 5. JOINs & N+1 prevention

- **N+1 is the single most common perf bug.** One query that fetches parents followed by N queries for children = always wrong.
- **Detect it:** log every SQL statement in dev with timings; any list endpoint emitting more than 2-3 queries per request is suspect.
- **Fix it:** single JOIN, or batched `WHERE id IN (...)` for the children, or DataLoader-style batchers if behind an API layer.
- **JOIN vs subquery:** different shapes, similar plans in modern PG - let `EXPLAIN ANALYZE` decide. Prefer JOINs when both sides return many rows; correlated subqueries when the inner table is small or you want a scalar.
- **`LEFT JOIN` only when you genuinely need rows from the left without a match.** A `LEFT JOIN` filtered by `WHERE right.x = ?` silently becomes an INNER JOIN - clearer to write it that way.

## 6. Transactions & isolation

- **Wrap related writes in a transaction.** Anything that must succeed or fail together.
- **Isolation default:** `READ COMMITTED` (PG default). Bump to `REPEATABLE READ` for multi-statement reads that need a consistent snapshot, and `SERIALIZABLE` when reads-then-writes need true linearizability - handle `40001` (serialization failure) by retrying.
- **Keep transactions short.** Holding a transaction across a network call or user input is a deadlock waiting to happen.
- **Advisory locks** for distributed coordination that doesn't fit a row-level lock (singleton workers, leader election, idempotent jobs): use **transaction-scoped `pg_advisory_xact_lock`** (released automatically on commit/rollback). Never use session-scoped `pg_advisory_lock` behind transaction-mode PgBouncer - the lock leaks onto the pooled backend connection for subsequent callers; if you truly need session-scoped locks, route them through a dedicated session-mode pool or direct connection.
- **Roll back explicitly on error.** Application drivers should bracket every transaction in begin/commit/rollback - never leak open transactions.

## 7. Migrations

- **Forward-only.** No `down` migrations in production. Revert by writing a new forward migration. Down migrations rot fast and lie about what they restore.
- **Idempotent where possible:** `CREATE TABLE IF NOT EXISTS`, `ADD COLUMN IF NOT EXISTS`. Lets a half-applied migration re-run safely.
- **One change per migration.** Easier to review, easier to revert, atomic in CI.
- **Naming:** `NNNNNN_snake_case_description.sql` (e.g. `000023_add_orders_paid_at_index.sql`). Number monotonically; pad enough to last.
- **Large-table changes:** set `SET lock_timeout = '2s';` (so waiting DDL fails fast instead of piling up lock queues). Add the column as nullable first and backfill in batches. To enforce `NOT NULL` without a full-table `ACCESS EXCLUSIVE` scan on **PostgreSQL 18**, run `ALTER TABLE t ADD CONSTRAINT t_col_not_null NOT NULL col NOT VALID;` followed by `ALTER TABLE t VALIDATE CONSTRAINT t_col_not_null;` (`SHARE UPDATE EXCLUSIVE` - does not block reads/writes). On PG <= 17, validate a `CHECK (col IS NOT NULL) NOT VALID` constraint before `SET NOT NULL`. Always build indexes with `CREATE INDEX CONCURRENTLY` **outside** a transaction block; if a build fails, drop the resulting `INVALID` index (`DROP INDEX CONCURRENTLY`) and rebuild.
- **Tools:** `golang-migrate` (Go) and `alembic` (Python) - both run raw `.sql` files. STACK.md pins versions.

## 8. Security

- **Least-privilege roles.** The app's runtime role can `SELECT/INSERT/UPDATE/DELETE` but should not `CREATE/DROP/ALTER`. Migrations run as a separate, elevated role.
- **Row-Level Security (PG)** for multi-tenant: enable both `ENABLE ROW LEVEL SECURITY` and `FORCE ROW LEVEL SECURITY` (so table owners cannot bypass policies), and key policies on a **transaction-local** setting set inside an explicit transaction with `SET LOCAL app.tenant_id = ...` or `SELECT set_config('app.tenant_id', $1, true)` (never bare `SET`, which leaks `tenant_id` across tenants under transaction-mode PgBouncer). Fail closed when unset: `tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid` returns zero rows instead of throwing or widening access. Defense in depth against app-layer mistakes.
- **No secrets in connection strings stored in repo.** Pull from env / secret manager. PG supports `~/.pgpass` for local dev.
- **Encrypted at rest** is a deployment concern, but flag it: enable at the volume / disk layer.

## 9. Performance & EXPLAIN

- **`EXPLAIN ANALYZE` is the only honest perf tool.** Don't optimize without it.
- **Read the plan top-to-bottom.** Look for `Seq Scan` on large tables (missing index?), high `actual rows` vs `plan rows` (stale stats - run `ANALYZE`), nested loops over huge inputs (wrong index).
- **Slow query logging:** `log_min_duration_statement = 200` (ms) in dev. Tighter in prod, but at least log the 99th percentile offenders.
- **Write amplification.** Every secondary index and every `UPDATE` costs WAL and tuple rewrites. Drop unused indexes (`pg_stat_user_indexes.idx_scan = 0`), set `fillfactor` 70-85 on heavily updated tables so HOT updates keep the new tuple on the same page without touching indexes (no indexed column may change), enable `wal_compression = lz4|zstd`, and raise `max_wal_size` and `checkpoint_timeout` to spread checkpoints and avoid full-page-write storms. WAL fsync latency is the real ceiling - local NVMe beats network-attached storage by several times.
- **Server guardrails.** Set database/role defaults for `idle_in_transaction_session_timeout` (e.g. `30s`; leaked transactions hold locks and block VACUUM), `statement_timeout`, and `lock_timeout` (`2s` on DDL). App context deadlines alone leave a pooled connection sitting idle in a transaction.
- **Connection pooling.** Postgres pays a real cost per connection (an idle backend costs 1.5-14.5 MB of RAM). Use `pgbouncer` (transaction-mode for OLTP) in front - under transaction mode, avoid session-scoped state (bare `SET`, `pg_advisory_lock`, `LISTEN`, temp tables; see §6 and §8). A transaction-mode pooler multiplies app connections onto a small backend pool (`default_pool_size` per user/database pair); size that backend ceiling for Postgres, not for Go goroutines. Prepared statements either use PgBouncer's protocol support (>= 1.21 with `max_prepared_statements > 0`) or are disabled client-side (pgx: `DefaultQueryExecMode = pgx.QueryExecModeExec`); pick one, don't mix. In-app pools (e.g. `database/sql`, `pgxpool`, `psycopg`) **must be explicitly bounded** - never rely on driver defaults (Go's `database/sql` defaults to unlimited open / 2 idle connections). Set max open, max idle, max lifetime, and max idle time (e.g., `SetMaxOpenConns(25)`, `SetMaxIdleConns(25)`, `SetConnMaxLifetime(5*time.Minute)`, `SetConnMaxIdleTime(time.Minute)` or `pgxpool` equivalents), starting around DB CPU core count or 20-25 per instance and tuning from pool stats.
- **Query timeouts & prompt close.** Always pass a context/deadline to every query (`QueryContext` / `ExecContext` / `pgx` context) so a locked query never pins a pooled connection indefinitely. Close result sets and roll back transactions immediately on error (`defer rows.Close()` right after checking `err`).
- **Bulk writes.** Avoid looping single `INSERT` statements for large batches; use bulk `COPY` (e.g., `pgx.CopyFrom`), `UNNEST($1::t[], ...)`, multi-row inserts, or `pgx.Batch`. One round trip and one transaction beat N commits.
- **`VACUUM ANALYZE`** runs automatically (autovacuum) - be aware of bloat on heavy `UPDATE`/`DELETE` tables and tune autovacuum thresholds for them.

## 10. JSON columns - when (and when not)

- **Use JSONB only for genuinely schemaless payloads:** raw webhook bodies, opaque third-party event blobs, user-defined opaque config.
- **Never for structured domain data.** If you find yourself querying `data->'order'->>'status'` repeatedly, it's a column, not a JSON field. Normalize.
- **Index with GIN** if you must query JSONB: `CREATE INDEX ... USING GIN (data jsonb_path_ops)` for containment queries.

## 11. Engine-specific guidance

Per-engine references are split out to keep this skill focused:

- **PostgreSQL-specific types and features** (timestamptz, text, citext, generated columns, partitioning, RLS, native `uuidv7()`, write-path tuning) - see [POSTGRES.md](POSTGRES.md).
- **MySQL 9 and SQLite 3.53 notes** (charset, primary key strategies, JSON support, concurrency caveats) - see [ENGINES.md](ENGINES.md).
- **Scaling past one primary** (sustained thousands of write TPS, read replicas, partitioning, sharding toward millions) - see [postgres-scaling-architect](../postgres-scaling-architect/SKILL.md).
