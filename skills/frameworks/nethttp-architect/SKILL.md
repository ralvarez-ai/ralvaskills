---
name: nethttp-architect
version: 1.2.1
description: Framework-specific delta on rest-api-architect - Go stdlib net/http (Go 1.22+ ServeMux, no router) on Go 1.27. Feature layout, struct-tag validation, RFC 9457 errors, JWT or IdP auth, graceful shutdown, OpenAPI via kin-openapi. Read rest-api-architect first for the cross-cutting REST conventions. Use when scaffolding or reviewing a stdlib net/http service.
---

# net/http Architecture

Targets the stdlib **`net/http`** on **Go 1.27**, using the Go 1.22+ enhanced `ServeMux` (method matching, path variables, host matching) - no router framework. Companion to [go-architect](../../languages/go-architect/SKILL.md), [rest-api-architect](../../protocols/rest-api-architect/SKILL.md), and [sql-architect](../../databases/sql-architect/SKILL.md). Implementation skeletons in [RECIPES.md](RECIPES.md); pinned deps in [STACK.md](STACK.md).

## 1. Project structure - feature-based

Same shape as `gin-architect` and `fastapi-architect`: one folder per bounded context under `internal/`, each with `handlers.go`, `service.go`, `repo.go`, `dto.go`, `queries/`. Full tree in [RECIPES.md](RECIPES.md).

- **`handlers.go`** depends on `service.go`; never reaches into `repo.go` directly.
- **`service.go`** is pure Go - no `net/http` imports. Easy to unit-test.
- **`dto.go`** holds wire types; never reuse domain structs as DTOs.
- **Keep the feature folder scannable, not minimal.** Split on a real responsibility seam, not a file count - a subfolder here is a new package (import path + exported surface). See [code-design-refactor §4](../../refactoring/code-design-refactor/SKILL.md#4-extract).

## 2. Routing - `http.ServeMux` with method patterns (Go 1.22+)

The stdlib `ServeMux` supports method matching, path wildcards (`{id}`), and host matching. No third-party router needed. Registration skeleton in [RECIPES.md](RECIPES.md).

- **Method patterns:** `"GET /v1/users/{id}"` - method + path in one string. Mismatched methods auto-return `405 Method Not Allowed`. Note `ServeMux`'s default `404`/`405` emit `text/plain` rather than RFC 9457 `application/problem+json`: register a catch-all `"/"` handler for `404` and wrap the mux (intercepting status `405`) if strict RFC 9457 errors are required on unmatched routes/methods.
- **Path variables:** `id := r.PathValue("user_id")` - typed parsing happens in your handler.
- **Trailing slash:** `"GET /v1/users/"` matches everything under the prefix; `"GET /v1/users/{$}"` matches only the exact path. Be explicit.
- **No "group" abstraction in stdlib** - write the prefix per route or use a small helper. Don't reach for a router framework just for syntactic sugar.

## 3. Request validation

`go-playground/validator` (canonical per [go-architect](../../languages/go-architect/SKILL.md#11-dependencies--logging)) - bind via `json.NewDecoder(r.Body).Decode(&req)` then `validate.Struct(&req)`.

```go
type CreateUserReq struct {
    Email    string `json:"email"    validate:"required,email"`
    Password string `json:"password" validate:"required,min=12"`
}
```

- **`json.Decoder.DisallowUnknownFields()`** at decoder construction - equivalent of Pydantic's `extra="forbid"`. Reject unknown fields rather than silently dropping them.
- **Reject trailing JSON tokens:** `Decode(&req)` stops at the first value, so call a second `dec.Decode(&struct{}{})` and verify `errors.Is(err, io.EOF)`.
- **Split decode & validation errors:** map `*http.MaxBytesError` to `413 Content Too Large`, JSON syntax/type/unknown-field/trailing-token errors to `400 Bad Request`, and `validator.ValidationErrors` to `422 Unprocessable Entity` with RFC 9457 `errors[]`.
- **One shared `*validator.Validate`** stored on the handler, not per-request - instantiation is expensive.
- **Limit body size:** wrap `r.Body` with `http.MaxBytesReader(w, r.Body, 1<<20)` before decode - prevents memory exhaustion from oversized payloads.

## 4. Response shaping

A tiny helper to serialise JSON consistently - every handler uses it.

```go
func writeJSON(w http.ResponseWriter, r *http.Request, status int, v any) {
    if v == nil {
        w.WriteHeader(status)
        return
    }
    data, err := json.Marshal(v) // marshal before WriteHeader so failures do not commit a partial 200
    if err != nil {
        problem.Write(w, r, problem.Internal("failed to encode response"))
        return
    }
    w.Header().Set("Content-Type", "application/json; charset=utf-8")
    w.WriteHeader(status)
    _, _ = w.Write(data)
}
```

- **Set headers before `WriteHeader`** - once headers are sent, you can't change them.
- **`http.StatusNoContent`** for empty responses (skip `writeJSON` body).
- **Return DTOs, not domain types.** Same discipline as gin-architect.

## 5. Dependency injection

Explicit constructors. Dependencies wired in `main.go`; `*Deps` is passed where needed. For larger graphs, `uber-go/fx` (canonical per go-architect). Hand-wired is clearer for small services.

## 6. Lifespan & graceful shutdown

Same as gin-architect §6; the server is `http.Server`, not `*gin.Engine`. `signal.NotifyContext` for shutdown trigger; the cause records which signal (Go 1.26). All four timeouts (`ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, `IdleTimeout`) are **mandatory in production** - defaults are "unlimited," which is a DoS vector. For SSE/streaming routes, a flat `WriteTimeout` kills active streams: clear or extend the deadline per route via `http.NewResponseController(w).SetWriteDeadline(time.Time{})` (or leave `WriteTimeout: 0` on streaming servers and set per-handler deadlines). Full skeleton in [RECIPES.md](RECIPES.md).

## 7. Middleware - function wrapping

stdlib has no middleware abstraction. The standard pattern: a function that takes `http.Handler` and returns `http.Handler`. Compose with a tiny `Chain` helper (in [RECIPES.md](RECIPES.md)).

- **Outermost first** in `Chain` - request id first so every response and log line carries it; logger outside Recover so panics are logged as 500s.
- **Standard chain order:** RequestID -> SLog -> Recover -> CORS -> GZip.
- **Implement `Unwrap() http.ResponseWriter`** on `SLog`/`GZip` response-writer wrappers - without it, `http.ResponseController` (flush, write deadlines, hijack) and SSE streaming break.
- **Trusted proxies:** never trust arbitrary `X-Forwarded-For` / `X-Forwarded-Proto` headers (per [rest-api-architect §10](../../protocols/rest-api-architect/SKILL.md#10-auth--security-headers)). Only honor them when `r.RemoteAddr` falls inside an explicit allow-listed proxy CIDR set; otherwise use `r.RemoteAddr` and `r.TLS`.
- **Auth is per-route, not global** - apply `AuthRequired` only where needed (see §8).
- **Never write your own logger middleware that calls `log.Printf`** - use `slog` (per go-architect).

## 8. Authentication & authorization

**Patterns** live in [rest-api-architect/AUTH_PATTERNS.md](../../protocols/rest-api-architect/AUTH_PATTERNS.md). stdlib specifics:

- **Pattern A - in-house JWT** via `golang-jwt/jwt/v5` + `argon2`. Middleware skeleton in [RECIPES.md](RECIPES.md).
- **Pattern B - external IdP**: `jwt.ParseWithClaims` with a `Keyfunc` that resolves keys via cached JWKS. Verify `aud` and `iss` explicitly.
- **Authorization per route, never global** - `RequireScope` middleware composed with `AuthRequired` (see [RECIPES.md](RECIPES.md)). When the wrap chain gets ugly, build a small helper that takes multiple `Middleware`s and the final handler.

## 9. Error handling - RFC 9457

Same `problem` package shape as `gin-architect`. Helpers take `http.ResponseWriter` + `*http.Request` instead of `*gin.Context`. Writer skeleton in [RECIPES.md](RECIPES.md). The `Recover` middleware catches panics (re-panicking `http.ErrAbortHandler` verbatim to preserve stdlib abort semantics) and, only if response headers have not yet been written, emits a 500 problem with the correlation id - never a stack trace.

## 10. Concurrency, not "background tasks"

Same guidance as gin-architect - Go has no FastAPI-style `BackgroundTasks`. Detach with `context.Background()`, set timeouts, log errors, track detached goroutines with a `sync.WaitGroup` drained **after** `srv.Shutdown(shutdownCtx)` under a shutdown deadline, and cap concurrency with a semaphore channel so spikes cannot exhaust goroutines or DB connections.

Snippet in [RECIPES.md](RECIPES.md#concurrency---detached-work).

## 11. Testing

`httptest.NewRecorder` + the handler directly - no real socket. Skeleton in [RECIPES.md](RECIPES.md).

- **`testing/synctest`** (per go-architect §9) for any test that depends on goroutine completion timing - deterministic without `time.Sleep`.
- **Table-driven** request-validation tests.

## 12. OpenAPI generation

Align with [rest-api-architect §15](../../protocols/rest-api-architect/SKILL.md#15-openapi-as-the-source-of-truth) (OpenAPI 3.1 generated from code or paired with spec-first codegen, never an unverified static file):

- **Code-first OpenAPI 3.1:** `getkin/kin-openapi` (build/serve at `/v1/openapi.json` + optional runtime validation) or `danielgtaylor/huma/v2`.
- **Spec-first OpenAPI 3.1:** `oapi-codegen` or `ogen` generating strict server interfaces from `openapi.yaml`, verified in CI with snapshot diff and `oasdiff breaking`.
- **Avoid `swaggo/swag` v1:** it can be wired to `net/http`, but it only emits **Swagger 2.0**, failing OpenAPI 3.1 and `oasdiff breaking` CI gates.

## When to pick `net/http` over Gin

- **Minimal dependencies** matter (binary size, supply chain, audit).
- **Tight integration with stdlib middleware ecosystem** (third-party `func(http.Handler) http.Handler` chains work everywhere).
- **Forward compatibility** - Go's HTTP server gets faster every release; framework-coupled code lags.
- **Predictable behavior** - no framework-specific surprises (recovery semantics, body re-reads, etc.).

Pick **Gin** when: richer middleware/plugin ecosystem out of the box, team familiar with framework patterns, or you need features Gin provides that aren't in stdlib. Both bundles (`gin` and `nethttp`) are valid; this skill targets `nethttp` projects.
