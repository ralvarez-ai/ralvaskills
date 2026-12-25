---
name: rest-api-architect
version: 1.5.0
description: Cross-language REST conventions - resource URLs, method semantics, status codes, URL-prefix versioning, cursor pagination, snake_case JSON, ISO 8601 timestamps, RFC 9457 errors, Idempotency-Key, ETag/If-Match, OpenAPI as source of truth, and serving a web app from the API process versus a reverse proxy. Framework-agnostic. Use when designing or auditing REST endpoints or choosing how a web app is served.
---

# REST API Architecture

Cross-language conventions for HTTP/JSON REST APIs. Framework-agnostic. Pair with [fastapi-architect](../../frameworks/fastapi-architect/SKILL.md) or [gin-architect](../../frameworks/gin-architect/SKILL.md) for implementation. See [STACK.md](STACK.md) for the specs this skill is built on.

## 1. URL & resource design

- **Plural nouns for collections:** `/v1/users`, `/v1/orders`. Never verbs in URLs (`/v1/createUser` is wrong - the method is the verb).
- **Resource ID in the path:** `/v1/users/{user_id}`, never as a query parameter.
- **Nest only one level deep** for true containment: `/v1/orders/{order_id}/items`. Beyond one level, use IDs and filter queries instead - deeper hierarchies turn brittle the moment relationships change.
- **`snake_case` in URLs and query params.** Consistent with the JSON casing below.
- **Sub-resources expose hierarchy, not actions.** `/v1/orders/{id}/cancellation` (PUT to create) instead of `POST /v1/orders/{id}/cancel`. The state change is *what is created*, not a verb on the parent.

## 2. HTTP method semantics

| Method | Purpose | Idempotent | Safe |
|---|---|---|---|
| `GET` | Read | Yes | Yes (no side effects) |
| `POST` | Create (server assigns ID) **or** action that doesn't fit elsewhere | **No** | No |
| `PUT` | Replace entire resource (client supplies full state) | Yes | No |
| `PATCH` | Partial update | **No** (unless body is itself idempotent - usually not) | No |
| `DELETE` | Remove | Yes | No |

- **`PUT` requires the full resource representation.** A `PUT` with only some fields is a bug - that's `PATCH`'s job.
- **`PATCH` body uses JSON merge patch** (RFC 7396) - flat field-set means "change these, leave the rest". Don't invent your own dialect.
- **`POST` is also for actions that don't map to CRUD** - e.g. `/v1/payments/{id}/refunds` (creates a refund). The resource is the action's outcome.

## 3. Status codes

Use the right code for the situation. The full table - every code, when to use it, the common confusions (401 vs 403, 404 vs 410, 422 vs 400) - is in [STATUS_CODES.md](STATUS_CODES.md).

**One hard rule:** never `200 OK` for errors. Returning `{"success": false, "error": ...}` with a 200 status is wrong and breaks every HTTP-aware tool.

## 4. Versioning - URL prefix

- **Path prefix only:** `/v1/users`, `/v2/users`. No header-based versioning, no query-param versioning.
- **Bump the version when a breaking change ships.** Additive changes (new optional field, new endpoint) stay in the same version.
- **Run versions side-by-side** until clients migrate. Deprecate with `Deprecation` and `Sunset` response headers (RFC 9745 / RFC 8594) before removing.
- **Internal microservices** can skip versioning until an external consumer appears - but it's cheap to start with `/v1/` from day one.

## 5. Pagination - cursor, not offset

Cursor pagination is stable under concurrent writes and O(1) per page; offset is O(N) and reads can shift between pages. Request/response shape + rules in [PAYLOADS § 1](PAYLOADS.md#1-cursor-pagination).

## 6. Filtering, sorting, searching

- **Filtering:** `?status=paid&customer_id=01J9...`. Equality only by default - operator syntax (`?price[gte]=100`) is fine for richer endpoints but document each operator in OpenAPI.
- **Sorting:** `?sort=-created_at,name` - comma-separated, prefix `-` for descending. Document allowed sort fields.
- **Searching:** `?q=alice` for free-text search across documented columns. Don't expose raw SQL `LIKE` patterns from clients.
- **Sparse fieldsets:** `?fields=id,email,created_at` to limit response payload - useful for list endpoints. Validate against the schema.

## 7. Error contracts - RFC 9457 Problem Details

Every error response uses `application/problem+json`. Canonical shape + rules in [PAYLOADS § 2](PAYLOADS.md#2-rfc-9457-problem-details); structured `422` validation shape in [PAYLOADS § 3](PAYLOADS.md#3-validation-errors-422).

Key rules:

- **`type` is a stable URL** - clients switch on it. Never change once published.
- **One shape for every error.** Don't mix RFC 9457 with framework defaults.
- **`correlation_id` required on `5xx`** so support can match server logs.

## 8. Idempotency - `Idempotency-Key` mandatory

Every mutating business `POST` and `PATCH` requires an `Idempotency-Key` header (exempt auth/token endpoints such as `/oauth/token`, `/oauth/revoke`, `/auth/login`, `/auth/refresh`, and `/logout` - requiring it breaks OAuth2/RFC 7009 callers and caching responses persists issued tokens). Without it, return `400 Bad Request`. The server caches completed non-transient responses keyed by `(caller_id, method, path, key)` for 24h (never cache `401`, `403`, `429`, or `5xx`, and never persist secrets/`Set-Cookie`) and replays on retry; `GET`/`PUT`/`DELETE` are already idempotent by HTTP semantics and don't need it.

Full implementation reference - cache shape, TTL choice, lock-lease TTL, concurrent-request handling, storage options, client guidance, common mistakes - in [IDEMPOTENCY.md](IDEMPOTENCY.md).

## 9. Concurrency control - `ETag` + `If-Match` mandatory

Every editable resource exposes an `ETag` on read. Every `PUT` and `PATCH` requires `If-Match`: return `428 Precondition Required` (RFC 6585) when `If-Match` is missing, and `412 Precondition Failed` when `If-Match` is present but stale (doesn't match the current ETag). `If-None-Match` on `GET` enables `304 Not Modified` caching for free.

Full implementation reference - where the ETag value comes from (default: monotonic version column), strong vs weak (and the proxy gzip-weakening trap), the 428 vs 412 flow, common mistakes - in [CONCURRENCY.md](CONCURRENCY.md).

## 10. Auth & security headers

- **Authentication via `Authorization: Bearer <token>`.** No tokens in query params (they leak into logs and referrer headers).
- **`401`** for missing/invalid credentials; **`403`** for valid credentials lacking permission.
- **HTTPS always.** Reject plaintext in production at the load balancer; redirect at the edge.
- **CORS:** explicit allow-list of origins; never `Access-Control-Allow-Origin: *` for authenticated endpoints.
- **Security headers** (added at the gateway or app layer): `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `Content-Security-Policy` (if serving HTML), `Referrer-Policy: no-referrer`.
- **No PII in URLs.** Emails, names, IDs that map to PII go in headers or bodies - URLs end up in access logs, browser histories, and proxy caches.
- **Trusted proxies:** explicitly allow-list reverse-proxy CIDRs (or disable proxy trust when exposed directly) so clients cannot spoof `X-Forwarded-For` / `X-Forwarded-Proto`.
- **Server HTTP timeouts:** set explicit header, read, write, and idle timeouts on the HTTP server (especially header timeout to block Slowloris; adjust write timeout for SSE/streaming routes).
- **Body size limits & connection reuse:** cap inbound request bodies (`MaxBytesHandler` / framework equivalent), cap JSON-encoded payload bytes alongside item/field count limits (multi-byte and HTML-escaped characters expand wire size), bound outbound response reads, and drain outbound response bodies to EOF before closing so keep-alive connections are reused.

## 11. Authentication patterns

Two patterns cover almost every API: **in-house OAuth2 + JWT** for single-service deployments, **external IdP** (Keycloak / Auth0 / Cognito / Entra) for multi-service, MFA, social login, or SSO/compliance needs. Full reference - Argon2id, HS256→RS256 switching, refresh-token rotation + reuse detection, JWKS verification with cached keys, mandatory `aud`/`iss` checks, when to switch A→B, per-endpoint authorization - in [AUTH_PATTERNS.md](AUTH_PATTERNS.md).

Framework-specific implementation: [fastapi-architect §6](../../frameworks/fastapi-architect/SKILL.md#6-authentication--authorization) (`OAuth2PasswordBearer` + `pyjwt` + `argon2-cffi`); [gin-architect §7](../../frameworks/gin-architect/SKILL.md#7-authentication--authorization) (`golang-jwt/jwt/v5` + `argon2`); [nethttp-architect §8](../../frameworks/nethttp-architect/SKILL.md#8-authentication--authorization) (same Go libs, stdlib middleware shape).

- **Token revocation & non-cookie logout (RFC 7009):** revoke the entire refresh-token family on `/oauth/revoke`, treat unknown tokens and foreign clients as no-ops, and keep double revoke idempotent. Accept an optional `{refresh_token}` body on `/logout` so native Bearer clients without cookies can revoke their family too.

## 12. Content negotiation & encoding

- **`Content-Type: application/json; charset=utf-8`** for request and response bodies.
- **`Accept: application/json`** assumed; servers may return `application/problem+json` for errors regardless of `Accept`.
- **JSON field names: `snake_case`.** Matches Python and Go server conventions; client-side translation is trivial.
- **Timestamps: ISO 8601 with timezone**, always as a string. `"2026-05-20T14:23:00Z"` or `"2026-05-20T14:23:00+00:00"`. Never Unix epoch numbers - they're ambiguous about units (seconds vs ms) and harder to log-grep.
- **Decimals as strings** for money (`"99.99"`) - JSON numbers are floats and lose precision.
- **UUIDs as canonical hex strings with dashes** (`"01j9x...-..."`). UUID v7 by default (sortable, distributed) - matches [sql-architect](../../databases/sql-architect/SKILL.md).
- **`null` is intentional absence; missing field is "not provided"** - these mean different things in `PATCH`. Document the distinction.

## 13. Caching

- **`Cache-Control` on every response.** Defaults: `private, no-store` for authenticated user data; `public, max-age=300` for genuinely public reference data (e.g. countries).
- **ETag enables conditional GET** (§9) - clients automatically reuse cached responses with a `304`.
- **`Vary: Authorization, Accept-Encoding`** when responses differ by these - without `Vary`, intermediaries serve the wrong cached entry to a different user.

## 14. Rate limiting

- **`429 Too Many Requests`** when the limit is hit.
- **`RateLimit-Policy` / `RateLimit`** (Structured Fields, `draft-ietf-httpapi-ratelimit-headers`) on every response; **`Retry-After`** on `429` and `503`. When a REST facade wraps an upstream RPC service, preserve `Retry-After` on throttled responses rather than collapsing them to a generic error. Header reference in [PAYLOADS § 4](PAYLOADS.md#4-rate-limit-headers).
- **Limit per *caller*** (API key, user id), not per IP - IPs aren't reliable identity.

## 15. OpenAPI as the source of truth

- **OpenAPI 3.1** spec is the contract. Every endpoint, every model, every error code, every header documented.
- **Generated from the code, not hand-written** - frameworks (FastAPI, gin-openapi, etc.) emit it from the route definitions. Hand-written specs rot the day after they ship.
- **CI snapshot-tests the spec** - diff against `openapi.snapshot.json` on every PR; any change is reviewed.
- **CI lints the spec with `redocly lint`** - catches missing descriptions, broken `$ref`s, and style violations before the diff review even starts.
- **CI fails on breaking spec changes with `oasdiff breaking`** - `oasdiff breaking origin/main:openapi.yaml openapi.yaml --fail-on ERR`, pinned to a version. Gate on `ERR`; triage `WARN` by hand (it means the spec alone cannot confirm the change) and add `--flatten-allof` when `allOf` hides a change.
- **Spec is published** at a stable URL (e.g. `/v1/openapi.json`) and consumed by client-SDK generators, Postman collections, and API documentation tooling.
- **Rendered docs UI is project-dependent** - [Scalar](https://github.com/scalar/scalar) is a good modern default (open-source, fast, themeable), but Redoc, Swagger UI, or a generated static site are equally valid depending on the project's constraints.
- **Examples on every model and parameter.** They drive the rendered docs and seed mock servers.

## 16. Serving a web app from the API process
Default to serving a single backend and its built SPA from the same process and origin. A separate nginx sidecar is justified only by a concrete requirement, not by habit.
- **Serve the SPA from the API process when** there is one backend, one small SPA, no independent asset release, and an edge proxy (Traefik/ingress/load balancer) already terminates TLS and routes the host. Embed the built assets (`go:embed`, package data, bundled resources) or load a configured directory, so one binary/container serves the API and the UI.
- **Keep a reverse proxy or static server when** one origin fronts multiple upstreams, the site is static-only with no backend, assets are large or change independently of the backend, or you need features you would otherwise reimplement: TLS/HTTP2/HTTP3, WAF/rate limiting, request buffering, CDN cache keys, detailed access logs, or edge rewrites. A gateway for multiple services is routing, not an nginx sidecar for one SPA.
- **Static handler rules:**
  - Hashed asset paths (`/assets/*`) get `Cache-Control: public, max-age=31536000, immutable`; `index.html` gets `no-cache` so a deploy appears on the next load.
  - Serve an existing file; for any other `GET`/`HEAD` client route fall back to `index.html`. Never fall back to HTML under the API prefix (`/v1/`, or any API path the server owns): an unknown API route is a real `404` problem response, never `200` HTML.
  - Reject path traversal; only `GET`/`HEAD` serve static content (other methods are `404`/`405`).
  - Pre-compress text assets once at startup where practical, or let the edge proxy compress; set `X-Content-Type-Options: nosniff` and the same security headers on HTML responses.
  - Keep the health endpoint on the API process; one process and one port replace the sidecar plus a proxy-health container.
- **Build and deploy:** build the frontend before compiling/embedding the backend (`COPY --from=web-build` in Docker, or a `web:embed` task before `go build`); keep a placeholder directory so a backend-only build still compiles and reports a clear 503 when no UI was embedded. Delete the sidecar service, its config and its port mapping when migrating; update healthchecks and the public port to the backend port.
- **Same-origin effects:** no CORS preflight between UI and API; relative API paths work in production. Keep a dev-server proxy (`vite`/`next dev`) for local development only; it is not a production requirement. Do not bake API keys into the bundle: same-origin does not replace authentication. Edge TLS/redirects still belong at the gateway.
- **Language fit:** compiled backends with file embedding make this cheap. A blocking thread-per-connection server (stdlib HTTP handlers, sync workers) can serve a small internal SPA, but for public or large static traffic prefer an async server or a real static proxy.
## What this skill does NOT cover

- **Framework specifics** (`Depends`, `gin.Context`, middleware ordering) - see the framework architect skills.
- **Auth scheme deep dives** (OAuth2 flows, OIDC, IdPs) - see the framework auth sections.
- **Database access patterns** - see [sql-architect](../../databases/sql-architect/SKILL.md).
- **HATEOAS / HAL / JSON-API** - out of scope; this skill defines plain JSON REST.
