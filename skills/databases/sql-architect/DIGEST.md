# sql-architect digest

SQL standards: schemas, queries, migrations, database layers. PostgreSQL 18 primary; MySQL 9 and SQLite 3.53 noted.

## Always-on rules

- PK: `id UUID PRIMARY KEY DEFAULT uuidv7()`. Natural keys unique via partial index `WHERE deleted_at IS NULL` on soft-deleted tables.
- Tables snake_case plural; columns singular; FKs `<reftable_singular>_id`. DB FKs (`ON DELETE RESTRICT`), NOT NULL, CHECK constraints.
- Soft delete: `deleted_at timestamptz NULL` + partial indexes/uniques; hard delete only for GDPR or append-only logs.
- Index every FK. Composite B-tree order: ESR (Equality, Sort, Range). Add indexes only when EXPLAIN ANALYZE proves it.
- Explicit columns (no `SELECT *`). RETURNING on writes. ON CONFLICT repeats partial-index `WHERE`. Cursor pagination, not OFFSET.
- Text/code search: stay in Postgres (`immutable_unaccent` + weighted `tsvector` + `pg_trgm` `word_similarity` + normalized codes) to ~10k rows; separate from cursor lists.
- Prevent N+1 (JOIN or batched `WHERE id IN`). Short txs, explicit rollback; retry 40001 under SERIALIZABLE. PgBouncer tx-mode: `pg_advisory_xact_lock`, not session locks.
- Migrations: forward-only, one change, `NNNNNN_snake_case.sql`. Large tables: `lock_timeout = '2s'`, add nullable + backfill, PG 18 `NOT NULL ... NOT VALID` + `VALIDATE`, `CREATE INDEX CONCURRENTLY` outside tx.
- RLS: `ENABLE` + `FORCE ROW LEVEL SECURITY`, tx-local `SET LOCAL`/`set_config(..., true)`, fail closed via `NULLIF(current_setting(..., true), '')`.
- JSONB only for schemaless payloads. Bound pools explicitly; query deadlines; close rows/txs; batch with `COPY`/`UNNEST`/`pgx.Batch`.
- Write amp: drop `idx_scan = 0` indexes, `fillfactor` 70-85 HOT, `wal_compression`, larger checkpoints, local NVMe; never disable `fsync`/`full_page_writes`.
- Defaults: `idle_in_transaction_session_timeout` (30s), `statement_timeout`, `lock_timeout`. PgBouncer tx-mode: prepared stmts or pgx `QueryExecModeExec`, never both.

## Hard constraints

- Parameter binding always. Never concatenate user input into SQL.
- App runtime role: no CREATE, DROP or ALTER. Migrations run as a separate elevated role.
- No secrets in repo connection strings.

Invoke when designing schemas, writing/reviewing queries, migrations, indexing, isolation, or auditing a DB layer. Per-engine detail: ENGINES.md, POSTGRES.md; scaling past one primary: postgres-scaling-architect.

Full guide: invoke the sql-architect skill.
