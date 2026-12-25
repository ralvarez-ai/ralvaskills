# REST API conventions (digest)

Framework-agnostic JSON-over-HTTP REST: URLs, methods, status codes, versioning, pagination, errors, idempotency, concurrency, caching, auth, OpenAPI.

## Always-on rules
- Plural nouns, no verbs; ID in path; nest 1 level max; `snake_case` in URLs, query params, JSON.
- State changes are sub-resources (`PUT /v1/orders/{id}/cancellation`), not `POST .../cancel`.
- `PUT` replaces full state; `PATCH` is JSON merge patch (RFC 7396).
- `401` = missing/invalid creds; `403` = valid creds, forbidden; `400` = parse error; `422` = validation.
- URL-prefix versioning (`/v1/`); bump on breaking changes only; send `Deprecation`/`Sunset` before removal.
- Cursor pagination (not offset); filter `?status=`, sort `?sort=-created_at,name`, search `?q=`, sparse `?fields=`.
- Errors: RFC 9457 `application/problem+json`; stable `type` URL; `correlation_id` on every `5xx`.
- JSON: ISO 8601 tz strings; money as decimal strings; UUID v7; `null` vs omitted differ in `PATCH`.
- Auth via `Authorization: Bearer`; no tokens in query params; no PII in URLs; HTTPS always in prod.
- HTTP timeouts (header/read/write/idle), explicit trusted-proxy allow-list, body + JSON byte caps, drain outbound bodies to EOF.
- `Cache-Control` on every response; `Vary` when responses differ by user or encoding.
- Rate limits: `429` with `RateLimit-Policy`/`RateLimit` (`draft-ietf-httpapi-ratelimit-headers`) and `Retry-After`; limit per caller. Hash opaque refresh tokens at rest (SHA-256/HMAC); revoke full families (RFC 7009); optional `{refresh_token}` on `/logout`.
- Single backend + SPA: serve built UI same-origin from the API process; hashed assets immutable, `index.html` no-cache, SPA fallback outside API prefixes. Add nginx only for multiple upstreams, TLS/WAF/CDN, or independent static sites.
- OpenAPI 3.1 generated from code, snapshot-tested, linted with `redocly lint`, gated by `oasdiff breaking --fail-on ERR` (pinned version).

## Hard constraints
- Mutating business `POST`/`PATCH` require `Idempotency-Key` (`400` if absent; exempt auth/token endpoints). Never cache `401`/`403`/`429`/`5xx` or tokens; use short lock-lease TTL and `409` instead of unbounded waits.
- Editable resources expose `ETag`; `PUT`/`PATCH` require `If-Match` (`428` missing, `412` stale; prevent proxy gzip weakening under RFC 9110).
- Never `200 OK` for errors, change a published error `type` URL, or use `Allow-Origin: *` with auth.
- No PII in URLs. Never use Unix epoch numbers for timestamps.

Full guide: invoke the rest-api-architect skill.
