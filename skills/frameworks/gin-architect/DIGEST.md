# Gin Architecture (digest)

Gin 1.12 on Go 1.27: feature layout, validation, RFC 9457 errors, JWT/IdP auth, route-group versioning, OpenAPI 3.1.

## Always-on rules
- Feature folder: handlers.go, service.go (pure Go, no gin imports), repo.go, dto.go, SQL files.
- handlers.go calls service.go, never repo.go.
- One `Register(rg, deps)` per feature; version via `gin.RouterGroup`.
- Parse path params at the boundary (`400` on failure).
- Use specific binders (`ShouldBindJSON` / `ShouldBindUri` / `ShouldBindQuery`); never double-bind (`c.Set`/`c.Get`).
- Set `binding.EnableDecoderDisallowUnknownFields = true`; cap bodies with `http.MaxBytesReader` (`413`).
- Split errors: `validator.ValidationErrors` -> `422` `errors[]`; JSON syntax/unknown-field -> `400`.
- `binding:"required"` on non-optional fields; use `Optional[T]` on PATCH for absent vs zero vs `null`.
- Register custom validators once at startup; return concrete DTO structs (`json:"-"` on secrets).
- Explicit status codes; `c.Status(http.StatusNoContent)` for empty bodies.
- Explicit constructors (`Deps` struct; `uber-go/fx` for larger graphs).
- Wrap engine in `&http.Server{}` with all 4 timeouts (never `r.Run()`); shut down via `signal.NotifyContext`.
- Auth: `golang-jwt/jwt/v5` (`WithExpirationRequired`, `WithIssuer`, `WithAudience`, `strings.CutPrefix`) or cached JWKS; send `WWW-Authenticate` on `401`.
- Authorization per route via `RequireScope` (safe `c.Get`, no `MustGet`) alongside `AuthRequired` (sets `scopes`).
- Errors: `problem.Render` (`c.Abort()`, `URL.Path`); `gin.CustomRecovery` emits RFC 9457 `500`.
- Middleware: `ReleaseMode`, `gin.New()`, explicit `SetTrustedProxies` (CIDRs or `nil`), RequestID, SLog, CORS, CustomRecovery, gzip.
- Background work: `context.Background()` + timeout, bounded semaphore, `sync.WaitGroup` drained after `srv.Shutdown`.
- Tests: `httptest.NewRecorder` + rolled-back tx per test.
- OpenAPI 3.1: `kin-openapi` / `huma` / `oapi-codegen` / `ogen` (not `swaggo/swag` v1 Swagger 2.0); snapshot in CI.
- DB default: `sqlc` (`sqlx + //go:embed` fallback for dynamic queries).

## Hard constraints
- Never `c.MustBindWith`, `gin.Default()`, or `r.Run()` in prod.
- Never global auth middleware; never `c.JSON(204, nil)`; never reuse domain structs as DTOs.
- CORS outside CustomRecovery (so recovered panics still carry CORS headers); retryable/scheduled work goes to a task queue.

Full guide: invoke the gin-architect skill.
