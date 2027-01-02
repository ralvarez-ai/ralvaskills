---
name: gin-architect
version: 1.3.2
description: Framework-specific delta on rest-api-architect - Gin 1.12 on Go 1.27. Feature layout, struct-tag validation, RFC 9457 errors, in-house JWT or external IdP, route groups for URL-prefix versioning, OpenAPI. Read rest-api-architect first for the cross-cutting REST conventions. Use when scaffolding or reviewing a Gin service.
---

# Gin Architecture

Targets **Gin 1.12** on **Go 1.27**. Companion to [go-architect](../../languages/go-architect/SKILL.md), [rest-api-architect](../../protocols/rest-api-architect/SKILL.md), and [sql-architect](../../databases/sql-architect/SKILL.md). Implementation skeletons in [RECIPES.md](RECIPES.md); pinned deps in [STACK.md](STACK.md).

## 1. Project structure - feature-based

One folder per bounded context. Each feature owns its routes, service, repo, DTOs, and SQL files. Mirrors [fastapi-architect](../fastapi-architect/SKILL.md) so polyglot teams can navigate either side. Full tree in [RECIPES.md](RECIPES.md).

- **`handlers.go`** depends on `service.go`; never reaches into `repo.go` directly.
- **`service.go`** is pure Go - no `gin` imports. Easy to unit-test without a fake `*gin.Context`.
- **`dto.go`** holds wire types with `json:` and `binding:` (validator) tags. **Never reuse domain structs as DTOs** - that's how internal fields leak into the API.
- **Keep the feature folder scannable, not minimal.** Split on a real responsibility seam, not a file count - a subfolder here is a new package (import path + exported surface). See [code-design-refactor §4](../../refactoring/code-design-refactor/SKILL.md#4-extract).

## 2. Routing & versioning

URL-prefix versioning via route groups. One group per version, one sub-group per feature. Registration skeleton in [RECIPES.md](RECIPES.md).

- **One `Register(rg, deps)` function per feature** - keeps `main.go` thin.
- **Path params typed at parse time:** `id, err := uuid.Parse(c.Param("user_id"))` - return 400 on parse failure.
- **Use `gin.RouterGroup`, not bare `Engine.GET`,** so versioning + per-group middleware stays clean.

## 3. Request validation

Use struct tags with `go-playground/validator` (canonical per [go-architect](../../languages/go-architect/SKILL.md#11-dependencies--logging)). Bind via `c.ShouldBindJSON` / `c.ShouldBindUri` / `c.ShouldBindQuery` - never `c.MustBindWith` (panics; we don't panic in handlers).

```go
type CreateUserReq struct {
    Email    string `json:"email"    binding:"required,email"`
    Password string `json:"password" binding:"required,min=12"`
}
```

- **`binding.EnableDecoderDisallowUnknownFields = true`** at startup - rejects unknown JSON fields instead of silently dropping them (matches `fastapi-architect` `extra="forbid"` and `nethttp-architect` `DisallowUnknownFields`).
- **Cap body size:** wrap `c.Request.Body` with `http.MaxBytesReader(c.Writer, c.Request.Body, 1<<20)` (via route middleware or helper) and map `*http.MaxBytesError` to `413 Content Too Large` (per [rest-api-architect §10](../../protocols/rest-api-architect/SKILL.md#10-auth--security-headers)).
- **Split `400` vs `422`:** map `validator.ValidationErrors` to `422 Unprocessable Entity` with RFC 9457 `errors[]`; map JSON syntax/type/unknown-field errors to `400 Bad Request`.
- **`binding:"required"`** on every field that isn't truly optional.
- **Custom validators** registered once at startup: `validate.RegisterValidation("uuid_v7", isUUIDv7)`.
- **`PATCH` nullability:** `binding:"omitempty"` alone cannot distinguish omitted vs zero-value vs explicit `null`. Use an `Optional[T]` wrapper (`Present`/`Null`/`Value` flags implementing `UnmarshalJSON`) when clients can clear nullable fields (per [rest-api-architect §12](../../protocols/rest-api-architect/SKILL.md#12-content-negotiation--encoding)).
- **Use specific binders** (`ShouldBindJSON`, `ShouldBindQuery`, `ShouldBindUri`), not generic `ShouldBind`. Never bind the same payload twice in middleware and handler - store it via `c.Set()` / `c.Get()`.

## 4. Response shaping

- **Return DTOs, not domain types.** `c.JSON(200, dto.UserResponse{...})` - DTOs control what leaks and let the JSON encoder reuse type metadata (prefer concrete structs over `gin.H`).
- **`json:"-"`** on any DTO field that should never serialize (passwords, internal IDs).
- **Status code with `c.JSON(http.StatusCreated, ...)`** - explicit, not Gin's default 200.
- **Empty body uses `c.Status(http.StatusNoContent)`**, not `c.JSON(204, nil)` (sends `null`).

## 5. Dependency injection

Explicit constructors per [go-architect §3](../../languages/go-architect/SKILL.md#3-instantiation). No globals, no `init()` magic. Dependencies live in a `Deps` struct wired in `main.go`. For larger graphs use `uber-go/fx` (canonical per go-architect); for services with <10 dependencies, hand-wired is clearer.

## 6. Lifespan & graceful shutdown

Open shared resources in `main.go`, never per-request. Close them on shutdown signal via `signal.NotifyContext` (Go 1.26 records which signal fired). Full skeleton in [RECIPES.md](RECIPES.md).

- **Never `r.Run()` in production.** Wrap the engine in `&http.Server{}` with explicit `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, and `IdleTimeout` (mind SSE/streaming routes when choosing `WriteTimeout`).
- **`ReadHeaderTimeout`** is mandatory - without it, Slowloris can pin connections forever.
- **Graceful shutdown timeout** > longest expected request duration.

## 7. Authentication & authorization

**Patterns** (in-house JWT vs external IdP, Argon2id, JWT lifetimes, JWKS verification, switching criterion) live in [rest-api-architect/AUTH_PATTERNS.md](../../protocols/rest-api-architect/AUTH_PATTERNS.md). Gin specifics:

- **Pattern A - in-house JWT** via `golang-jwt/jwt/v5` + `argon2` from `golang.org/x/crypto`. Middleware skeleton in [RECIPES.md](RECIPES.md).
- **Pattern B - external IdP**: `jwt.ParseWithClaims` with a `Keyfunc` that resolves keys via a JWKS client. Cache JWKS in-process with TTL.
- **Authorization per route, never global** - `RequireScope(...)` composed alongside `AuthRequired(secret)` on the route declaration (see [RECIPES.md](RECIPES.md)).

## 8. Error handling - RFC 9457 middleware

A central `problem` package emits `application/problem+json` (per [rest-api-architect §7](../../protocols/rest-api-architect/SKILL.md#7-error-contracts---rfc-9457-problem-details)). Handlers either call `problem.Render(c, p)` directly or `c.Error(err)` and let the recovery middleware convert. Renderer in [RECIPES.md](RECIPES.md).

- **One handler per domain-error family** - map known sentinel errors to `Problem` types in a single switch.
- **`gin.CustomRecovery(handle gin.RecoveryFunc)`** that emits a 500 RFC 9457 `Problem` with `correlation_id` - never bare `gin.Recovery()` (empty 500) and never a stack trace.

## 9. Middleware order

Outermost first; order matters.

Skeleton (`gin.New()` + `RequestID`, `SLog`, `CORS`, `CustomRecovery`, `gzip`) in [RECIPES.md](RECIPES.md#middleware-order).

- **Never `gin.Default()`** in production - call `gin.SetMode(gin.ReleaseMode)`, start from `gin.New()`, and wire `slog` + `gin.CustomRecovery(problemRecovery)` instead (its default logger writes unstructured text synchronously to stdout, and default `Recovery()` returns an empty 500).
- **Lock down trusted proxies:** Gin trusts all proxies by default, allowing `X-Forwarded-For` spoofing. Call `r.SetTrustedProxies([]string{...})` explicitly (or `nil` when not behind a proxy).
- **Keep global middleware lean:** attach auth, rate-limiting, and body limits to the `r.Group()` routes that need them.
- **CORS outside Recovery** - CORS must wrap `CustomRecovery` so a recovered panic still returns CORS headers; otherwise the browser drops the 500 response and shows a misleading CORS error.

## 10. Concurrency, not "background tasks"

Go has no FastAPI-style `BackgroundTasks`. To run work after the response, derive a new `context.Context` from `context.Background()` (request context is cancelled the moment the response writes), set a timeout, and log errors. **Track detached goroutines with a `sync.WaitGroup` drained after `srv.Shutdown(shutdownCtx)`** under a shutdown deadline (`srv.Shutdown` only waits for HTTP handlers), and **bound concurrency with a semaphore channel** so load spikes cannot exhaust goroutines or DB connections. Anything serious (retryable, distributed, scheduled) belongs in a real task queue, not a goroutine.

## 11. Testing

`httptest.NewRecorder` + the engine directly - no real socket. Skeleton in [RECIPES.md](RECIPES.md).

- **Test-DB strategy:** mirror `sql-architect` - wrap each test in a rolled-back transaction, or use a per-test schema with `golang-migrate`.
- **Table-driven tests** (per go-architect §9) for request validation paths - one row per (input, expected status, expected error type).

## 12. OpenAPI generation

- **Default: OpenAPI 3.1** - code-first with `getkin/kin-openapi` (build/serve spec + runtime validation) or `danielgtaylor/huma/v2`, or spec-first with `oapi-codegen` / `ogen` generating strict handlers from OpenAPI 3.1.
- **Avoid `swaggo/swag` v1 for new services:** it emits **Swagger 2.0 only**, which breaks [rest-api-architect §15](../../protocols/rest-api-architect/SKILL.md#15-openapi-as-the-source-of-truth)'s OpenAPI 3.1 contract and `oasdiff breaking` CI gate (OpenAPI 3.x only).
- **CI snapshot-tests the spec** (per [rest-api-architect §15](../../protocols/rest-api-architect/SKILL.md#15-openapi-as-the-source-of-truth)).
- **Internal endpoints excluded** by not registering them in the public spec route group.
