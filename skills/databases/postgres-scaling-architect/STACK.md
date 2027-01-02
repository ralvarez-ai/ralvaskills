# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `docker-compose.yml` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| postgresql | 18.4 | Primary database (matches [sql-architect](../sql-architect/STACK.md)) |
| pgbouncer | 1.24 | Transaction-mode connection pooler (matches [sql-architect](../sql-architect/STACK.md)) |
| citus | _Verify current patch on adoption_ | Distributed PostgreSQL extension for multi-node sharding (Tier 3) |
| pgdog | _Verify current patch on adoption_ | Sharding/pooling proxy router for PostgreSQL (Tier 3) |
| pg_partman | _Verify current patch on adoption_ | Automated declarative partition creation and retention (Tier 2) |
| timescaledb | _Verify current patch on adoption_ | Hypertables and continuous aggregates for time-series (Tier 2) |
| debezium | _Verify current patch on adoption_ | Log-based CDC streaming WAL changes to analytics/brokers (Tier 2) |
| clickhouse | _Verify current patch on adoption_ | Columnar OLAP store for offloaded analytics (Tier 2) |
| valkey | _Verify current patch on adoption_ | Shared cache (Redis-compatible) for hot-read offloading (Tier 2) |

## Notes

- **Baseline honesty:** only `postgresql` and `pgbouncer` are already pinned in [sql-architect/STACK.md](../sql-architect/STACK.md). All other Tier 2/3 components are intentionally left unpinned here until verified in a real deployment manifest (`_Verify current patch on adoption_`).
- **Go client pins** (`pgx`, `errgroup`, `singleflight`) belong in the consuming service's `go.mod` and [go-architect/STACK.md](../../languages/go-architect/STACK.md).
- **Broker selection** (NATS JetStream, Kafka, Redis Streams) lives in [event-driven-architect/STACK.md](../../messaging/event-driven-architect/STACK.md).

_Last reviewed: not yet verified against live releases (created during v1.1.0 split)_
_Skill version at last review: 1.1.0_
