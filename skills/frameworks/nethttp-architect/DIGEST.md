# net/http Architecture (digest)

Go stdlib net/http on Go 1.27: enhanced ServeMux, no router framework, feature layout, RFC 9457 errors, JWT or IdP auth, graceful shutdown.

## Always-on rules
- Feature folder under `internal/` with handlers.go, service.go, repo.go, dto.go, queries/.
- handlers.go depends on service.go; never reaches into repo.go.
- service.go is pure Go, no net/http imports.
- dto.go holds wire types; never reuse domain structs as DTOs.
- Routes as `"GET /v1/users/{id}"`; read path values with `r.PathValue`; override default `text/plain` 404/405 with RFC 9457 when required.
- Be explicit on trailing slash: `"GET /v1/users/{$}"` matches exact path only.
- No router framework just for syntax sugar; write the prefix per route or use a small helper.
- Decode with `DisallowUnknownFields()` plus trailing-token `io.EOF` check; wrap body with `http.MaxBytesReader` (`413`). Map syntax/unknown errors -> `400`, `validator.ValidationErrors` -> `422` `errors[]`.
- One shared `*validator.Validate` on the handler; validate with `validate.Struct`.
- `writeJSON` marshals before `WriteHeader` (so errors do not commit a partial `200`); `http.StatusNoContent` for empty bodies.
- Return DTOs, not domain types.
- Explicit constructors; wire deps in main.go; hand-wired for small services, `uber-go/fx` for larger graphs.
- Set `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, `IdleTimeout` (clear per SSE/streaming route via `ResponseController.SetWriteDeadline`); shutdown via `signal.NotifyContext`.
- Middleware chain RequestID -> SLog -> CORS -> Recover -> GZip (outermost first; CORS outside Recover so panics keep CORS headers); implement `Unwrap() http.ResponseWriter` on wrappers; trust `X-Forwarded-*` only from explicit proxy CIDRs.
- Auth per route (`strings.CutPrefix`, `WithExpirationRequired`, `WithIssuer`, `WithAudience`, `WWW-Authenticate`, store `scopes` in ctx); authorization via `RequireScope`.
- Errors as RFC 9457 `problem+json` (`r.URL.Path`, marshal before `WriteHeader`); `Recover` re-panics `http.ErrAbortHandler` and guards against already-written headers.
- Background work: `context.Background()` with timeout, bounded semaphore, `sync.WaitGroup` drained after `srv.Shutdown`.
- Tests: `httptest.NewRecorder` with the handler directly; `testing/synctest` for timing-dependent goroutines.
- OpenAPI 3.1: `kin-openapi` / `huma` (code-first) or `oapi-codegen` / `ogen` (spec-first); never unverified static YAML or `swaggo/swag` v1 Swagger 2.0.
- DB default: `sqlc` (`sqlx + //go:embed` fallback for dynamic queries).

## Hard constraints
- Never leave the four server timeouts unset; defaults are unlimited.
- Never write your own logger middleware using `log.Printf`; use slog.
- Never reuse domain structs as DTOs.

Invoke the full skill when: scaffolding or reviewing a stdlib net/http service, wiring auth middleware, or setting server timeouts and shutdown.

Full guide: invoke the nethttp-architect skill.
