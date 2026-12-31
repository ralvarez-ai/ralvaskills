# sql-architect digest

SQL standards: schemas, queries, migrations, database layers. PostgreSQL 18 primary; MySQL 9 and SQLite 3.53 noted.

## Always-on rules

- PK: `id UUID PRIMARY KEY DEFAULT uuidv7()` on every table. Natural identifiers unique via partial unique index `WHERE deleted_at IS NULL` on soft-deleted tables.
- Tables snake_case plural; columns snake_case singular; FKs `<reftable_singular>_id`.
- Declare FKs in the DB, `ON DELETE RESTRICT` by default. NOT NULL by default. Push invariants into CHECK constraints.
- Soft delete: `deleted_at timestamptz NULL` with partial indexes and partial unique indexes so deleted natural keys are reusable. Hard delete only for GDPR or append-only event tables.
- Index every FK column. Composite B-tree order is ESR (Equality, Sort, Range), not most-selective first. Add indexes only when EXPLAIN ANALYZE proves the need.
- Explicit column lists, never `SELECT *`. Use RETURNING on writes. ON CONFLICT must match the partial-index `WHERE` predicate.
- Paginate by cursor `(created_at, id)`, not OFFSET.
- Text/code search: stay in Postgres (`immutable_unaccent` + weighted `tsvector` + `pg_trgm` `word_similarity` + normalized code indexes) to ~10k rows; keep ranked lookup separate from cursor lists.
- Prevent N+1: one JOIN or a batched `WHERE id IN (...)`.
- Keep transactions short; roll back explicitly on error. Retry 40001 under SERIALIZABLE. Behind PgBouncer tx-mode use `pg_advisory_xact_lock` (not session `pg_advisory_lock`).
- Migrations: forward-only, idempotent where possible, one change each, named `NNNNNN_snake_case_description.sql`.
- Large tables: `SET lock_timeout = '2s'`; add nullable, backfill in batches; PG 18 `ADD CONSTRAINT ... NOT NULL ... NOT VALID` + `VALIDATE CONSTRAINT`; `CREATE INDEX CONCURRENTLY` outside tx.
- RLS: `ENABLE` + `FORCE ROW LEVEL SECURITY`, explicit tx with `SET LOCAL` / `set_config(..., true)`, fail closed via `NULLIF(current_setting(..., true), '')`.
- JSONB only for genuinely schemaless payloads. Structured data gets columns.
- Read EXPLAIN ANALYZE first.
- Bound in-app pools explicitly (max open/idle, lifetime, idle time); deadlines on every query; close rows/txs promptly; batch writes with `COPY`/`UNNEST`/multi-row/`pgx.Batch`, not looped `INSERT`s.
- Write amp: drop unused indexes (`idx_scan = 0`), `fillfactor` 70-85 for HOT, `wal_compression = lz4|zstd`, larger `max_wal_size`/`checkpoint_timeout`, local NVMe; never disable `fsync`/`full_page_writes` on a durable primary.
- Defaults: `idle_in_transaction_session_timeout` (30s), `statement_timeout`, `lock_timeout`. PgBouncer tx-mode: size `default_pool_size` for PG; pick PgBouncer prepared statements or pgx `QueryExecModeExec`, never both.

## Hard constraints

- Parameter binding always. Never concatenate user input into SQL.
- App runtime role: no CREATE, DROP or ALTER. Migrations run as a separate elevated role.
- No secrets in repo connection strings.

Invoke when designing schemas, writing/reviewing queries, migrations, indexing, isolation, or auditing a DB layer. Per-engine detail: ENGINES.md, POSTGRES.md; scaling past one primary: postgres-scaling-architect.

Full guide: invoke the sql-architect skill.
