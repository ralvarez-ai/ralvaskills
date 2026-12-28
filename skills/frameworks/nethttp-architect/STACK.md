# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| go | 1.27 | Language - relies on the Go 1.22+ enhanced `ServeMux` |
| go-playground/validator | 10.30 | Struct-tag request validation |
| sqlc | 1.x | Default DB access (schema-first codegen) - see [sql-architect](../../databases/sql-architect/STACK.md) and [go-architect](../../languages/go-architect/STACK.md) |
| jmoiron/sqlx | 1.4 | Fallback DB access for dynamic runtime queries (`//go:embed` `.sql`) |
| golang-jwt/jwt/v5 | 5.3 | JWT issuance + verification (auth pattern A) |
| golang.org/x/crypto | 0.51 | Argon2id password hashing (`argon2.IDKey`) |
| getkin/kin-openapi | 0.138 | Code-first OpenAPI 3.1 spec + runtime validation |

## Notes

- **No router framework.** The Go 1.22+ enhanced `http.ServeMux` (method matching, `{path}` variables) is enough. Adding `chi`/`mux`/`gorilla` is rarely justified now.
- **Inherits the `go-architect` stack.** Shared canonical libraries (viper, sqlc, slog, golangci-lint, etc.) live in [go-architect/STACK.md](../../languages/go-architect/STACK.md).
- **Authentication library by pattern** (see [rest-api-architect/AUTH_PATTERNS.md](../../protocols/rest-api-architect/AUTH_PATTERNS.md)):
  - Pattern A (in-house JWT): `golang-jwt/jwt/v5` + `golang.org/x/crypto/argon2`
  - Pattern B (external IdP): `golang-jwt/jwt/v5` only - keys come from JWKS
- **OpenAPI library:** `getkin/kin-openapi` (or `danielgtaylor/huma/v2` code-first, or `oapi-codegen`/`ogen` spec-first) for OpenAPI 3.1. `swaggo/swag` v1 works with `net/http` too, but emits Swagger 2.0 only (fails the `oasdiff` OpenAPI 3.1 gate).
- **Data access:** `sqlc` (schema-first codegen) is the default; `sqlx + //go:embed` is the fallback for dynamic queries, per [go-architect §12](../../languages/go-architect/SKILL.md#12-database-access---sqlc-default-sqlx--goembed-alternative). No ORM.

_Last reviewed: 2026-05-21_
_Skill version at last review: 1.0.0_
