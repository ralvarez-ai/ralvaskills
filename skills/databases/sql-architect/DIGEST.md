# sql-architect digest

SQL standards for schemas, queries, migrations and database layers. PostgreSQL 18 primary; MySQL 9 and SQLite 3.53 noted.

## Always-on rules

- PK: `id UUID PRIMARY KEY DEFAULT uuidv7()` on every table. Natural identifiers stay unique (use partial unique indexes `WHERE deleted_at IS NULL` on soft-deleted tables).
- Tables snake_case plural; columns snake_case singular; FKs `<reftable_singular>_id`.
- Declare FKs in the DB, `ON DELETE RESTRICT` by default. NOT NULL by default. Push invariants into CHECK constraints.
- Soft delete: `deleted_at timestamptz NULL`, paired with partial indexes and partial unique indexes so deleted natural keys can be reused. Hard delete only for GDPR/compliance or append-only event tables.
- Index every FK column. Composite B-tree order is ESR (Equality, Sort, Range), not most-selective first. Add other indexes only when EXPLAIN ANALYZE proves the need.
- Explicit column lists, never `SELECT *`. Use RETURNING on writes. Use ON CONFLICT with matching partial-index WHERE predicate for upserts.
- Paginate by cursor `(created_at, id)`, not OFFSET.
- Text/code search: stay in Postgres (`immutable_unaccent` + weighted `tsvector` + `pg_trgm` `word_similarity` + normalized code indexes) until public storefront / ~10k+ rows; keep ranked lookup separate from cursor list endpoints.
- Prevent N+1: one JOIN or a batched `WHERE id IN (...)`.
- Keep transactions short. Roll back explicitly on error. Retry 40001 under SERIALIZABLE. Behind PgBouncer tx-mode, use `pg_advisory_xact_lock` (not session `pg_advisory_lock`).
- Migrations: forward-only, idempotent where possible, one change each, named `NNNNNN_snake_case_description.sql`.
- Large tables: `SET lock_timeout = '2s'`; add nullable, backfill in batches; PG 18 `ADD CONSTRAINT ... NOT NULL col NOT VALID` + `VALIDATE CONSTRAINT`; `CREATE INDEX CONCURRENTLY` outside a tx.
- RLS: `ENABLE` + `FORCE ROW LEVEL SECURITY`, explicit tx with `SET LOCAL` / `set_config(..., true)`, fail closed via `NULLIF(current_setting(..., true), '')`.
- JSONB only for genuinely schemaless payloads. Structured data gets columns.
- Read EXPLAIN ANALYZE before optimising.
- Bound in-app connection pools explicitly (max open, max idle, max lifetime, max idle time); pass context deadlines to every query; close rows/txs promptly; batch bulk writes with `COPY` / multi-row inserts / `pgx.Batch` instead of looped `INSERT`s.

## Hard constraints

- Parameter binding always. Never concatenate user input into SQL.
- App runtime role: no CREATE, DROP or ALTER. Migrations run as a separate elevated role.
- No secrets in connection strings stored in the repo.

Invoke the full skill when: designing schemas, writing or reviewing queries, writing migrations, indexing, choosing transaction isolation, or auditing a database layer. Per-engine detail (MySQL, SQLite, PostgreSQL types) is in the skill's ENGINES.md and POSTGRES.md.

Full guide: invoke the sql-architect skill.
