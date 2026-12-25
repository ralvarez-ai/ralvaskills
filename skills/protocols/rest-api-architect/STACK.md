# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

This skill pins **specifications**, not libraries. Library choices live in the framework-architect skills that implement these conventions.

| Spec / Standard | Version | Purpose |
|---|---|---|
| HTTP/1.1 + HTTP/2 + HTTP/3 | RFC 9110 / 9112 / 9113 / 9114 | Transport and semantics |
| OpenAPI | 3.1 | API contract format |
| JSON | RFC 8259 | Body encoding |
| JSON Merge Patch | RFC 7396 | `PATCH` body format |
| Problem Details for HTTP APIs | RFC 9457 (obsoletes RFC 7807) | Error response shape |
| Idempotency-Key HTTP Header Field | IETF draft (draft-ietf-httpapi-idempotency-key-header) | `Idempotency-Key` semantics |
| Conditional Requests (ETag, If-Match) | RFC 9110 §13 | Optimistic concurrency |
| Deprecation HTTP Header | RFC 9745 | Deprecation signaling |
| Sunset HTTP Header | RFC 8594 | Removal date signaling |
| RateLimit Header Fields | `draft-ietf-httpapi-ratelimit-headers` (IETF draft) | Structured Fields `RateLimit-Policy` and `RateLimit` headers |
| ISO 8601 / RFC 3339 | RFC 3339 | Timestamp encoding |
| UUID v7 | RFC 9562 | Resource ID format (sortable, distributed) |

## Notes

- **Conventions:**
  - JSON field casing: **`snake_case`**
  - Timestamps: **ISO 8601 with timezone**, string-encoded
  - Money: string-encoded decimals (`"99.99"`)
  - IDs: UUID v7 canonical hex with dashes
  - Versioning: **URL prefix** (`/v1/...`)
  - Pagination: **cursor**, not offset
  - Errors: **RFC 9457** problem-details
  - Idempotency: **`Idempotency-Key` mandatory** on POST/PATCH
  - Concurrency: **`ETag` + `If-Match` mandatory** on PUT/PATCH
- **No library pinning here.** For Python implementations see [fastapi-architect/STACK.md](../../frameworks/fastapi-architect/STACK.md); for Go see [gin-architect/STACK.md](../../frameworks/gin-architect/STACK.md) and [nethttp-architect/STACK.md](../../frameworks/nethttp-architect/STACK.md).
- **OpenAPI tooling (CI, not library):** [Redocly CLI](https://redocly.com/docs/cli/) for `lint`/`bundle` and [oasdiff](https://github.com/oasdiff/oasdiff) for `validate`/`breaking` on every PR (pin the version; OpenAPI 3.1 support is GA). `oasdiff validate` checks spec validity, not lint style - keep both. Rendered docs UI is project-dependent - [Scalar](https://github.com/scalar/scalar) is a solid modern default, but not mandatory.

_Last reviewed: 2026-11-24_
_Skill version at last review: 1.2.4_
