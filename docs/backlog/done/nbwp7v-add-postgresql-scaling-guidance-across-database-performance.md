---
title: Add PostgreSQL scaling guidance across database, performance and Go skills
priority: p2
section: ralvaskills
topics:
    - skills
    - postgres
    - scaling
---
Review the Go + PostgreSQL scaling guidance (Tier 1 single-primary tuning, Tier 2 offload/decouple, Tier 3 sharding) against the catalogue and the active estate libraries/repos. Close the gaps in existing skills: write amplification (fillfactor/HOT, WAL/checkpoints, local NVMe), server guardrails (idle-in-transaction/statement/lock timeouts), PgBouncer transaction-mode sizing and prepared-statement strategy, read-replica routing, 202 async writes with bulk workers, UNLOGGED staging, CDC analytics offload, partitioning operations, and sharding strategies (app hashing, Citus/PgDog, workload isolation, load shedding). Add a dedicated scaling playbook skill and cross-link it from `sql-architect`, `backend-performance-architect` and `go-architect`.

## Resolution (2026-12-31)

- Added `skills/databases/postgres-scaling-architect/` 1.0.0 (`SKILL.md`, `DIGEST.md`): Tier 1 write-path tuning, Tier 2 offload/decouple, Tier 3 sharding and load shedding, anti-patterns, cross-skill links.
- `sql-architect` 1.4.0: write amplification, server guardrails, PgBouncer transaction-mode sizing/prepared statements, partitioning operations, UNLOGGED staging in `SKILL.md` and `POSTGRES.md`.
- `backend-performance-architect` 1.2.0: single-primary write ceiling, explicit replica routing with lag fallback, 202 async writes and bulk workers, UNLOGGED staging, analytics offload, partition-before-shard and sharding options in `SKILL.md`; batch-shape/pooler/replica/async-worker recipes in `RECIPES.md`.
- `go-architect` 1.29.0: pgx batch-write shape, PgBouncer prepared-statement rule, server-side timeout guardrails.
- Estate review found no PgBouncer or read-replica routing yet; pipeline repos use pgkit bounded pools + sqlc batching where it matters, `uns-platform` historian uses TimescaleDB hypertables and multi-row INSERT, and `lib/outbox` + `lib/nats` already cover Tier 2 decoupling.
- Digests trimmed to the 3200-byte limit; `CHANGELOG.md` and `docs/TOKEN_COUNTS.md` regenerated.
