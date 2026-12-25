# Idempotency - `Idempotency-Key` Reference

Every mutating business `POST` and `PATCH` requires an `Idempotency-Key` header. Without it the server returns `400 Bad Request`. **Exempt auth/token endpoints** (`/auth/login`, `/auth/refresh`, `/auth/revoke`, `/auth/logout`, `/oauth/token`, `/oauth/revoke`): requiring `Idempotency-Key` breaks standard OAuth2/RFC 7009 callers and caching their responses persists bearer/refresh tokens in the store. This file is the implementation reference; the rule itself is stated in [SKILL.md](SKILL.md) §8.

## Request shape

```
POST /v1/payments
Idempotency-Key: 7f3a-9b2c-4d8e-...
Content-Type: application/json

{ "amount": "99.99", "currency": "USD", "source": "card_..." }
```

## Response semantics

| Scenario | Behavior |
|---|---|
| First request with this key | Execute; store completed response (`2xx` or deterministic `4xx` domain/validation errors, never `401`/`403`/`429`/`5xx` and never `Set-Cookie`/tokens), return it |
| Replay: same key + same caller + same method + same path + same body | Return the cached response unchanged; **do not re-execute** |
| Same key + same caller + same method + same path but **different body** | `409 Conflict` with `type: ".../idempotency_key_conflict"` |
| In-flight duplicate (first request still running) | Return `409 Conflict` (or `425 Too Early`) with `Retry-After` rather than blocking workers indefinitely |
| Transient failure (`5xx`, `429`) or auth failure (`401`, `403`) | **Do not cache**; release the lock so the client can safely retry with the same key |
| Key arrives after TTL has expired | Treated as first request; new execution |
| `GET`, `PUT`, `DELETE` | `Idempotency-Key` ignored - these methods are idempotent by HTTP semantics |

## Cache key

The cache lookup key is the tuple:

```
(caller_id, method, path, idempotency_key)
```

Including `caller_id` prevents key collisions between callers using the same opaque key (Stripe's pattern). Including `method` and `path` further reduces collision surface and makes the cache human-debuggable.

## TTL

Default **24 hours**. Long enough that:

- Mobile clients can retry after going offline and back online
- Backend retries from queues with hours of delay still match
- Operator-triggered manual retries (`curl ... --retry`) match

Set higher (e.g. 7 days) for endpoints whose effects are deeply external (payment captures, email sends, third-party API calls) - the cost of a duplicate execution justifies the storage.

## Storage

Server-side cache holds the full response (status, body, headers) keyed by the cache key. Backing storage can be:

- **Redis** with TTL keys - simplest, fast
- **Postgres** table with `expires_at` column and a background sweep - durable, queryable

The cache must be **strongly consistent across replicas** - a replay landing on a different replica must still see the cached response. Otherwise the guarantee is broken.

## Concurrency

Two concurrent requests with the same key:

1. First acquires an in-flight lock with a **short lease TTL** (e.g. 30-60s, slightly above handler timeout) using Redis `SET key "in_flight" NX EX 60` or a Postgres row with `lease_expires_at`, and always releases or replaces the lock in `defer`/`finally`. Without a lease TTL, a mid-flight process crash wedges the key for 24h.
2. Second request **does not block indefinitely** (unbounded waits exhaust server workers). Either return `409 Conflict` (or `425 Too Early`) with `Retry-After: 1` immediately, or wait up to a short bounded deadline (e.g. 2s) before returning `409`.
3. Only commit the 24h cached entry on a completed non-transient response; delete the lock if the handler panics or returns `401`/`403`/`429`/`5xx`.

Don't let both execute - that defeats the entire point.

## Client guidance (for SDKs)

- Generate one UUID v4 per **logical operation** (not per HTTP attempt). Reuse across retries.
- Discard the key once you've received a `2xx` or deterministic `4xx` (including `409` body-conflict after fixing the request) - replaying won't change the outcome.
- On `5xx`, `429`, or network failure, retry with the **same** key (servers must not cache those statuses).

## What `Idempotency-Key` does NOT do

- It doesn't make a request idempotent at the database level - your handler is still responsible for not double-inserting if you somehow execute twice. The key prevents the framework from invoking your handler twice for the same retry, but a misconfigured server with no cache will still let duplicates through.
- It doesn't validate the body. A duplicate key with a different body is detected and rejected (`409`), but it's the client's bug - fix the client.
- It doesn't replace transactional design. Use it in concert with `INSERT ... ON CONFLICT` or `UNIQUE` constraints, not in place of them.
