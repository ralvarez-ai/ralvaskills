# postgres-scaling-architect digest

Scaling Go + PostgreSQL from thousands to millions of TPS: tune one primary, then decouple, then shard.

## Always-on rules

- Measure the single-node ceiling first; move tiers only when the current one is saturated (a tuned primary is ~1-2k durable write TPS on SSD, tens of thousands on local NVMe).
- Tier 1: pgx + batching (`CopyFrom`/`UNNEST`/`pgx.Batch`), PgBouncer tx-mode sized for Postgres, drop unused indexes, `fillfactor` 70-85 for HOT, `wal_compression` + larger checkpoints, local NVMe, server timeouts.
- Tier 2: cache + `singleflight` + jitter, explicit read replicas with lag fallback, 202 async writes behind a queue with bulk workers, CDC analytics offload, declarative partitioning.
- Tier 3: shard only after measurement; pick the shard key first; app hashing or Citus/PgDog; isolate by domain before sharding; load shedding, timeouts, circuit breakers in Go.
- Behind tx-mode PgBouncer: pick PgBouncer prepared statements or pgx `QueryExecModeExec`, never both; no session state (`SET`, `pg_advisory_lock`, `LISTEN`, temp tables).

## Hard constraints

- Never shard, add a replica, queue or cache before a single-node measurement says so.
- Never read-after-write on a replica; never put analytics on the OLTP primary.
- Never disable `fsync`/`full_page_writes` on a durable primary; UNLOGGED staging only when the source can replay.
- Never size the Postgres connection budget from Go pool settings when a pooler is in front.

Invoke the full skill when: a service nears the single-primary write ceiling, someone proposes replicas, PgBouncer, partitioning or sharding, a load test targets high write throughput, or a design must scale past one Postgres node.

Full guide: invoke the postgres-scaling-architect skill.
