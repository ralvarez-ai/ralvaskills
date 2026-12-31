---
name: postgres-scaling-architect
version: 1.0.0
description: PostgreSQL and Go scaling playbook from thousands to millions of TPS - write-path tuning (batching, PgBouncer, write amplification, NVMe), Tier 2 decoupling (caches, read replicas, 202 async writes, analytics offload, partitioning) and Tier 3 horizontal sharding (app-level hashing, Citus/PgDog, workload isolation, load shedding). Use when a single primary nears its write ceiling, a workload needs replicas or sharding, or before adding a pooler, cache, queue or shard.
---

# PostgreSQL Scaling - Thousands to Millions of TPS

How to scale a Go + Postgres service one tier at a time. Each tier is an architectural shift, not a config tweak. Do not move up a tier until the current one is measured at its ceiling. Schema and query design live in [sql-architect](../sql-architect/SKILL.md), general backend order in [backend-performance-architect](../../quality/backend-performance-architect/SKILL.md), Go batching and pooler code in [go-architect](../../languages/go-architect/SKILL.md), event decoupling in [event-driven-architect](../../messaging/event-driven-architect/SKILL.md).

## 1. Decide your tier

| Tier | Sustained write TPS | Move |
|---|---|---|
| 1: single primary | ~1,000-2,000 on standard SSD (up to ~20,000-26,000 on high-end local NVMe) | tune Go + Postgres; squeeze before adding parts |
| 2: offload and decouple | ~10,000-100,000+ | cache and replicas for reads, async queue for writes, analytics out, partition tables |
| 3: shard and isolate | millions | shard writes across N primaries, isolate work by cluster, shed load in Go |

These are orders of magnitude, not benchmarks; measure your own fsync latency, write amplification and CPU. A single Postgres writer cannot promise millions of durable writes per second: at Tier 3 distribute the load.

## 2. Tier 1 - optimize Go + one primary

- **Use pgx directly, not an ORM, on hot write paths**, and batch every write path. `pgx.Batch`/`SendBatch` pipelines heterogeneous statements; `UNNEST($1::t[], ...)` or multi-row `INSERT` handles batches needing upserts/`RETURNING`; `pgx.CopyFrom` (`COPY`) handles large appends (no `ON CONFLICT`/`WHERE`/`RETURNING`). One round trip and one transaction amortize network latency and WAL fsync across N rows. See [go-architect §18](../../languages/go-architect/SKILL.md#18-production-http-database-pools--transport).
- **Put PgBouncer in transaction mode when app connections outgrow Postgres.** Go spawns goroutines cheaply, so a fleet opens thousands of connections; each idle backend costs 1.5-14.5 MB of RAM and extra backends cause CPU and lock contention. Size `default_pool_size` per DB/user for Postgres, not for Go. Choose one prepared-statement strategy (PgBouncer `max_prepared_statements > 0`, or pgx `DefaultQueryExecMode = pgx.QueryExecModeExec`); avoid session state.
- **Cut write amplification.** Drop unused indexes (`pg_stat_user_indexes.idx_scan = 0`); every index adds WAL and CPU. Set `fillfactor` 70-85 on heavily updated tables for HOT updates (no indexed column may change). Enable `wal_compression = lz4|zstd`; raise `max_wal_size` and `checkpoint_timeout` to reduce full-page writes. Watch `n_tup_hot_upd / n_tup_upd` and dead tuples.
- **Guardrail the server.** Database/role defaults for `idle_in_transaction_session_timeout = '30s'` (leaked transactions hold locks and block VACUUM), `statement_timeout` and `lock_timeout` (`2s` on DDL). App context deadlines are not enough.
- **Use local NVMe for the WAL and data volume.** Write throughput is usually bound by WAL fsync latency; moving from network block storage (EBS) to local NVMe can raise single-primary write TPS by 4-5x. Do not disable `fsync` or `full_page_writes` on a durable primary.
- **Measure before Tier 2.** Per-write latency, `pg_stat_statements`, wait events (`pg_stat_activity.wait_event`), checkpoint stats, pool saturation, `EXPLAIN (ANALYZE, BUFFERS)`. If the primary is not saturated, adding parts only adds failure modes.

## 3. Tier 2 - offload and decouple

- **Cache hot reads** in-process (bounded LRU + TTL) and shared (Valkey/Redis). Coalesce misses with `singleflight`, jitter TTLs, cache negatives briefly, version keys or delete on write. Never cache an authorization decision without revocation.
- **Read replicas for read-heavy paths.** Route with a distinct read handle, never silently; track replication lag and fall back to the primary past the staleness budget. Never send read-after-write flows to a replica. Protect replicas from analytics workloads.
- **Decouple writes.** If the client does not need immediate read-after-write consistency, write a row + outbox event in the same transaction, return `202 Accepted`, and let a worker consume and bulk-insert (`COPY`/`UNNEST`) in batches. For telemetry and logs, staging in UNLOGGED tables and promoting in batches can exceed 100,000 rows/sec when the upstream can replay. The broker (NATS JetStream, Kafka, Redis Streams) absorbs bursts; the worker owns the batch size.
- **Evict analytics from the OLTP primary.** Reporting scans evict the OS page cache and hold snapshots that block VACUUM. Stream changes via CDC (Debezium) to a columnar store (ClickHouse) or a dedicated analytics replica.
- **Partition large tables.** Native declarative partitioning by time or tenant keeps active indexes in RAM and prevents VACUUM from falling behind. Retention is `DROP TABLE` on old partitions, not bulk `DELETE`. Queries must filter on the partition key. `pg_partman` automates maintenance; TimescaleDB hypertables are the time-series alternative.
- **Use `SKIP LOCKED` queues** for background workers sharing a table, and keep worker pools bounded with `errgroup.SetLimit` or semaphores.

## 4. Tier 3 - horizontal sharding and isolation

| Strategy | How it works | Trade-offs |
|---|---|---|
| Application-level sharding | Go hashes a shard key (`tenant_id`, `user_id`) and routes to one of N independent Postgres primaries | Maximum control and linear write scaling; cross-shard joins and distributed transactions become hard; shard key is expensive to change |
| Sharding proxy or extension | Citus or a router such as PgDog distributes queries across dozens of Postgres shards | Less routing code in Go; still needs a clean shard key and schema design; the proxy is another component to operate |
| Workload isolation | Split monolith tables into separate Postgres clusters by domain/service | Easier than full sharding; a spike in one feature cannot starve another; does not fix a single hot table that outgrows one node |
| Load shedding in Go | Strict context timeouts, circuit breakers and per-endpoint rate limits in middleware | Essential to stop retry storms from taking down the DB; rejects work instead of scaling it |

- **Choose the shard key first.** It decides routing, colocation and future joins. Pick the highest-volume natural partition (tenant, account, user) so most queries touch one shard; avoid cross-shard transactions and global unique sequences; use UUID v7 or per-shard sequences.
- **Keep cross-shard operations asynchronous.** Fan-out reads, scatter-gather queries and cross-shard consistency belong behind a queue or a read model, not a distributed transaction. Rebalance is a data migration, not a config change.
- **Isolate by domain before sharding.** Workload isolation buys most of the blast-radius win at a fraction of the complexity; do it when one domain's load threatens another.
- **Load shedding is part of the architecture.** Cap concurrent DB operations, set per-endpoint rate limits and circuit breakers, and shed low-priority work (analytics, prefetch, exports) before the core path fails. Protect against retry storms with budgets and jitter.

## 5. Anti-patterns

- Sharding, adding replicas or adding a queue before a single-node measurement says so.
- Batching in the app but committing per row, or looping single `INSERT` in a worker.
- Treating `MaxConns` as the database connection budget when a transaction-mode pooler is in front.
- Sending analytics or read-after-write traffic to a replica.
- Using `OFFSET` pagination or unbounded scans on a table you then shard.
- Session-scoped state (`SET`, `pg_advisory_lock`, `LISTEN`, temp tables) behind transaction-mode PgBouncer.

## 6. Cross-skill ties

- [sql-architect](../sql-architect/SKILL.md) - schema, indexing, write amplification details, server guardrails.
- [backend-performance-architect](../../quality/backend-performance-architect/SKILL.md) - impact ladder, caching and tail-latency controls.
- [go-architect](../../languages/go-architect/SKILL.md) - pgx batching, pool bounds, pooler config.
- [event-driven-architect](../../messaging/event-driven-architect/SKILL.md) - outbox, idempotency, partitioning, DLQ.
- [observability-architect](../../infra/observability-architect/SKILL.md) - pool, replication lag and wait-event signals.
