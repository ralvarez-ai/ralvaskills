# backend-performance-architect digest

Impact-ordered latency/throughput playbook: remove work, query shape, hops, tail control, transport.

## Always-on rules

- Order by impact: remove work (cache, precompute, off hot path) → query/index shape → fewer or parallel hops → tail controls → transport → micro-optimization.
- Measure first: p50/p95/p99 per endpoint, `EXPLAIN (ANALYZE, BUFFERS)`, `pg_stat_statements`, pprof, trace. No profile, no change.
- Stop a rung when the profile stops showing it; never change transport while a query dominates.
- Cache in layers: in-process (bounded + TTL), shared (Valkey/Redis), CDN/HTTP; explicit invalidation; version keys; never cache an authz decision without revocation.
- Coalesce concurrent misses (`singleflight`), jitter TTLs, cache negatives briefly.
- Move email, push, audit, exports, webhooks behind a queue/outbox; return `202`, worker does the work. Writes lacking read-after-write likewise: `202`, worker bulk-inserts (`COPY`/`UNNEST`); UNLOGGED staging + promote for telemetry.
- Keep analytics off OLTP primary (CDC to ClickHouse or analytics replica): scans evict page cache, long snapshots block VACUUM.
- Index every FK not covered by a composite index and every `WHERE`/`JOIN` column; composite order equality-first then sort/range (ESR); partial index for soft delete; read the plan.
- Kill N+1 with batching/`IN`/`JOIN`; `COPY`/`UNNEST` for bulk writes; cursor pagination on hot lists, never `OFFSET`.
- Size pools explicitly; cap total across replicas. Replicas need explicit read handle, lag fallback, staleness budget; never read-after-write there.
- Partition before sharding; shard only after single-node measurement (~1-2k durable write TPS on SSD, tens of thousands on NVMe). Pick shard key first; app hashing or Citus/PgDog; domain split for isolation.
- One pooled HTTP client (raised `MaxIdleConnsPerHost`, drain `resp.Body`) or gRPC/Connect channel per target. Parallelize independent hops with bounded concurrency; batch over N calls.
- Every outbound call has a deadline shorter than its caller's; retry only idempotent calls with budget, backoff, jitter; circuit break; hedge only after measurement.
- Bound queues/goroutines; shed low-priority load early (`429`/`503` + `Retry-After`); degrade with stale cache or partial response.
- Transport is semantics: unary Connect/gRPC internal, REST/Connect for browsers, server-stream for progress, bidi only when both sides push.
- `fasthttp` only on an isolated listener for a measured, middleware-free hot endpoint; loses context cancellation, HTTP/2, streaming, tooling.
- Go: pprof private listener, `GOMEMLIMIT` before allocation work, explicit pool limits, request context propagated, `-benchmem`.

## Hard constraints

- No measurement, no optimization.
- Never shard, add a replica or add a queue before a single-node measurement says so.
- Never cache a per-user response under a shared key or an authz decision without revocation.
- Never migrate the main API to `fasthttp`.

Invoke when a service is slow, p99 misses, load testing, or someone proposes a faster framework instead of a fix.

Full guide: invoke the backend-performance-architect skill.
