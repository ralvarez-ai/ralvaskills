# backend-performance-architect digest

Impact-ordered latency/throughput playbook: remove work, query shape, hops, tail control, transport.

## Always-on rules

- Order: remove work (cache, precompute, async) → query/index shape → hops → tail controls → transport → micro-opt.
- Measure first: p50/p95/p99 per endpoint, `EXPLAIN (ANALYZE, BUFFERS)`, `pg_stat_statements`, pprof, trace. No profile, no change.
- Stop a rung when the profile stops showing it; never swap transport while a query dominates.
- Cache in layers: in-process (bounded+TTL), shared (Valkey/Redis), CDN/HTTP; version keys; never cache authz without revocation.
- Coalesce misses (`singleflight`), jitter TTLs, cache negatives briefly.
- Move email, push, audit, exports, webhooks behind queue/outbox (`202` + worker). Same for writes without read-after-write (`COPY`/`UNNEST`); UNLOGGED staging + promote for telemetry.
- Keep analytics off OLTP primary (CDC to ClickHouse or replica): scans evict cache, snapshots block VACUUM.
- Index FKs and `WHERE`/`JOIN` cols; composite order equality then sort/range (ESR); partial index for soft delete; read the plan.
- Kill N+1 with batching/`IN`/`JOIN`; `COPY`/`UNNEST` bulk writes; cursor pagination, never `OFFSET`.
- Size pools explicitly; cap fleet total. Replicas: explicit read handle, lag fallback, never read-after-write.
- Partition before sharding; shard only after single-node measurement (~1-2k durable write TPS SSD, tens of thousands NVMe). Pick shard key first; app hash or Citus/PgDog; domain split for isolation.
- One pooled HTTP client (raised `MaxIdleConnsPerHost`, drain `resp.Body`) or gRPC/Connect channel per target. Bound parallel fan-out; batch over N calls.
- Deadlines shorter than caller's; retry only idempotent calls (budget, backoff, jitter); circuit break; hedge only after measurement.
- Bound queues/goroutines; shed low-priority load (`429`/`503` + `Retry-After`); degrade gracefully.
- Transport is semantics: unary Connect/gRPC internal, REST/Connect browsers, server-stream progress, bidi when both sides push.
- `fasthttp` only on isolated listener for measured hot endpoint; loses cancellation, HTTP/2, streaming, tooling.
- Go: pprof private listener, `GOMEMLIMIT` first, explicit pool limits, request ctx propagated, `-benchmem`.

## Hard constraints

- No measurement, no optimization.
- Never shard, add a replica, or add a queue before single-node measurement.
- Never cache per-user data under a shared key or authz without revocation.
- Never migrate the main API to `fasthttp`.

Invoke when a service is slow, p99 misses, load testing, or someone proposes a faster framework.

Full guide: invoke the backend-performance-architect skill.
