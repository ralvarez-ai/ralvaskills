# PostgreSQL 18 - Engine-Specific Defaults

Patterns, types, and features specific to PostgreSQL 18 (the primary engine targeted by `sql-architect`). Load this reference when designing schemas, choosing types, or reaching for a PG-specific feature.

## Types

- **`timestamptz` over `timestamp`** - always store with timezone; convert on display.
- **`text` over `varchar(n)`** - PG doesn't optimize varchar; `text` + a `CHECK (length(...) <= n)` constraint is cleaner when you need a cap.
- **`citext`** for case-insensitive text (emails, slugs) - eliminates a whole class of bugs.
- **Enums:** prefer **lookup tables** over `CREATE TYPE ... AS ENUM`. Enums can't be modified inside a transaction; lookup tables can. Use enum types only for tiny, truly fixed sets (e.g. `('asc', 'desc')`).
- **Native `uuidv7()`** (PG 18) - no extension needed for UUID v7 primary keys. On PG ≤ 17, use `pg_uuidv7` or generate in app code.

## Features worth reaching for

- **Generated columns** for computed values: `GENERATED ALWAYS AS (price * quantity) STORED`.
- **Declarative partitioning** for time-series at scale - see [Partitioning operations](#partitioning-operations).
- **`LISTEN` / `NOTIFY`** for low-volume pub/sub inside one Postgres deployment - fine for cache invalidation, not a substitute for a real message queue.
- **Row-Level Security** for multi-tenancy: `ENABLE` + `FORCE ROW LEVEL SECURITY` with policies keyed on a transaction-local `tenant_id` (`SET LOCAL` / `set_config('app.tenant_id', $1, true)` inside an explicit tx, failing closed via `NULLIF(current_setting('app.tenant_id', true), '')::uuid`). Never bare `SET` behind transaction-mode PgBouncer. Defense in depth against app-layer mistakes.
- **`IS DISTINCT FROM`** for null-safe comparison: `WHERE a IS DISTINCT FROM b` treats two NULLs as equal.
- **`INSERT ... ON CONFLICT`** for atomic upserts (already covered in §4 of SKILL.md; restated here as a PG-native feature).

## Write path and tuning

- **`fillfactor` 70-85** on heavily updated tables (`ALTER TABLE t SET (fillfactor = 70)`; new pages only). Leaves room for HOT updates - the new tuple version stays on the same page and indexes are not touched, provided no indexed column changes. Watch the HOT ratio in `pg_stat_user_tables.n_tup_hot_upd / n_tup_upd`.
- **WAL and checkpoints.** `wal_compression = 'lz4'` (or `'zstd'` for ratio at more CPU) compresses full-page writes. Raise `max_wal_size` (e.g. `8GB-16GB`) and `checkpoint_timeout` (`15min-30min`) to reduce checkpoint frequency and full-page-write volume; watch `buffers_backend` vs `buffers_checkpoint` and `checkpoint_req`. Never disable `fsync` or `full_page_writes` on a primary that promises durability.
- **Storage:** WAL fsync latency sets the write ceiling. Local NVMe sustains several times the write TPS of network-attached storage (e.g., EBS).
- **Server guardrails as defaults:** `ALTER ROLE app SET idle_in_transaction_session_timeout = '30s'`, plus `statement_timeout` and `lock_timeout` per service role. A leaked `idle in transaction` session holds locks and blocks VACUUM.
- **UNLOGGED staging tables** for high-volume ingest (telemetry, logs): insert into an UNLOGGED table, then promote to the durable table in batches. UNLOGGED is truncated after a crash, so it fits only when the source can replay.

## Partitioning operations

- Partition by time (`RANGE`) or tenant (`LIST`/`HASH`); the query must include the partition key to prune.
- Retention is `DROP TABLE` on the old partition - instant, and no bloat or vacuum debt like bulk `DELETE`.
- Keep the active partitions' indexes small enough for RAM; unique constraints must include the partition key.
- `pg_partman` automates partition creation and retention. TimescaleDB hypertables are the alternative for time-series with continuous aggregates.

## Plan analysis tooling

- `EXPLAIN (ANALYZE, BUFFERS)` for IO-aware plans.
- `pg_stat_statements` extension for production query profiling.
- `pg_stat_user_indexes` to find unused indexes (`idx_scan = 0`).
- `pg_stat_activity` for live session inspection (`state = 'idle in transaction'` leaks, long `statement_timeout` offenders).
- `pg_stat_user_tables` for dead tuples (`n_dead_tup`), autovacuum lag and HOT ratio.

## Search patterns

Stay inside PostgreSQL for catalogs up to ~10k rows; add a dedicated engine only when concrete triggers justify the sync pipeline.

- **Accent-insensitive indexing:** `public.unaccent(text)` is `STABLE`, so expression indexes and `GENERATED ... STORED` columns reject it. Wrap it once:
  ```sql
  CREATE EXTENSION IF NOT EXISTS unaccent;

  CREATE OR REPLACE FUNCTION immutable_unaccent(text)
  RETURNS text
  LANGUAGE sql IMMUTABLE PARALLEL SAFE STRICT
  AS $$ SELECT public.unaccent('public.unaccent', $1) $$;
  ```
- **Weighted full-text search:** combine high-value identifiers and text in a stored generated `tsvector` using the 2-arg `to_tsvector('<lang>'::regconfig, ...)` overload (which is `IMMUTABLE`):
  - Weight `'A'`: exact + normalized alphanumeric codes (`regexp_replace(upper(COALESCE(sku, '')), '[^A-Z0-9]', '', 'g')`).
  - Weight `'B'`: `immutable_unaccent(COALESCE(name, ''))`.
  - Weight `'C'`: `immutable_unaccent(COALESCE(description, ''))`.
  - Index with `USING gin (search_tsv) WHERE deleted_at IS NULL`; query with `websearch_to_tsquery('<lang>'::regconfig, immutable_unaccent($1))` and score with `ts_rank_cd`.
- **Short tokens in long titles (`pg_trgm`):** prefer `word_similarity(q, col)` / `q <% col` over `similarity(col, q)`. Whole-string `similarity()` penalizes short queries (e.g. a single word inside a 60-char product title). Pair with `USING gin (immutable_unaccent(col) gin_trgm_ops) WHERE deleted_at IS NULL`.
- **Normalized code indexes:** if users search dashless/spaced codes (`91207 p0x` -> `91207-P0X-003`), add **both** a partial btree index (for exact normalized tier-2 hits) and a partial GIN `gin_trgm_ops` index (for fuzzy fallback) on **every** table searched by code (e.g. both `products` and `product_variants`, not just variants).
- **Tiered lookup vs. cursor pagination:** keep ranked search (`exact` -> `normalized` -> `FTS/word_similarity`, ordered by `match_tier, match_score DESC`) in bounded `LIMIT` lookup queries. Keep browse/list endpoints on deterministic keyset cursors (`(name, id)` or `(created_at, id)`) - do not mix `ORDER BY ts_rank_cd` with a `(name, id)` cursor.
- **When to leave Postgres:** keep search in Postgres until you hit a real trigger (public storefront, >~10k SKUs, or heavy typo-tolerant faceted search / synonym dictionaries). When triggered, adopt **Typesense** or **Meilisearch**. Treat **`pgvector`** as a hybrid complement for natural-language prose only - never for part numbers or exact codes.
