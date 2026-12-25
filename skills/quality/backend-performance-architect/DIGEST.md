# backend-performance-architect digest

Impact-ordered latency and throughput playbook: remove work, query shape, hops, tail control, transport.

## Always-on rules

- Order by impact: remove work (cache, precompute, off the hot path) → query and index shape → fewer or parallel hops → tail controls → transport/framework → micro-optimization.
- Measure first: p50/p95/p99 per endpoint, `EXPLAIN (ANALYZE, BUFFERS)`, `pg_stat_statements`, pprof, a trace of the slow request. No profile, no change.
- Stop a rung when the profile stops showing that layer. Never change the transport while a query dominates the endpoint.
- Cache in layers - in-process (bounded + TTL), shared (Valkey/Redis), CDN/HTTP - with an explicit invalidation story; version keys; never cache an authorization decision without revocation.
- Coalesce concurrent misses (`singleflight`), jitter TTLs so a fleet does not expire together, and cache negatives briefly.
- Move email, push, audit, exports and webhooks behind a queue or outbox; return `202` and let a worker do the work.
- Index every FK not covered by a composite index, and every `WHERE`/`JOIN` column; composite indexes ordered equality-first, then sort/range (ESR rule); partial index for soft delete; read the plan first.
- Kill N+1 with batching/`IN`/`JOIN`; `COPY`/`UNNEST` for bulk writes; cursor pagination on hot lists, never `OFFSET`.
- Size pools explicitly and cap the total across replicas; a read replica only with explicit routing and bounded staleness; shard only after a single-node measurement.
- One pooled HTTP client (raised `MaxIdleConnsPerHost`, drain `resp.Body`) or gRPC/Connect channel per target. Parallelize independent hops with bounded concurrency; prefer a batch endpoint over N calls.
- Every outbound call carries a deadline shorter than its caller's; retry only idempotent calls, with a budget, backoff and jitter; break the circuit; hedge only after measurement.
- Bound queues and goroutines; shed low-priority load early (`429`/`503` + `Retry-After`); degrade with stale cache or a partial response instead of failing.
- Transport is a semantics choice: unary Connect/gRPC internal, REST/Connect for browsers, server-stream for progress, bidi only when both sides push (it does not cut round trips).
- `fasthttp` only on an isolated listener for a measured, middleware-free hot endpoint; it loses context cancellation, HTTP/2, streaming and tooling.
- Go: pprof on a private listener, `GOMEMLIMIT` before allocation work, explicit pool limits, request context propagated, benchmarks with `-benchmem`.

## Hard constraints

- No measurement, no optimization.
- Never shard, add a replica or add a queue before a single-node measurement says so.
- Never cache a per-user response under a shared key, nor an authorization decision without revocation.
- Never migrate the main API to `fasthttp`.

Invoke the full skill when: a service is slow, an endpoint misses its p99, a load test is coming, or someone proposes a faster framework instead of a fix.

Full guide: invoke the backend-performance-architect skill.
