# ConnectRPC Architect (digest)

Go ConnectRPC: one `.proto` served as Connect, gRPC and gRPC-Web from one `http.Handler`, typed errors, interceptor chain, streaming rules, conformance tests.

## Always-on rules
- `.proto` is the RPC contract. Connect is the primary adapter for new Go services.
- Keep a native gRPC adapter from the same proto as insurance.
- REST is a separate public surface, not generated from proto. No `grpc-gateway`.
- Generate with buf via `task generate`, `paths=source_relative`. Never hand-edit `*connect.go`.
- Mount the path returned by `NewUserServiceHandler` on a `http.ServeMux`. The generated shim holds no business logic.
- Return `connect.NewError(code, err)`. Map domain errors to codes in one central place.
- Use `connect.CodeOf(err)` in logs and tests. Never invent an error-to-int map.
- Attach detail with `connect.NewErrorDetail`; read back with `errors.As(err, &cerr)` + `cerr.Details()`. Include a request id in detail and `cerr.Meta()`.
- Pass `connect.Interceptor` values variadically to `connect.WithInterceptors` (first = outermost): recovery (`connect.WithRecover`, covers streams), request-id, logging, auth, validation, metrics.
- Auth verifies tokens locally against cached JWKS; no per-request call to an auth service.
- Validation via `validate.NewInterceptor()` (protovalidate). No hand-written checks per handler.
- Every call and every stream has a deadline; set `connect.WithReadMaxBytes` (default is unlimited).
- Correlation id header: `X-Request-Id` (echo on error `cerr.Meta()` too).
- Health always on. Reflection dev only.
- CORS: feed `connectrpc.com/cors` slices into `rs/cors` and append `Authorization` / `X-Request-Id`.
- Browsers: gRPC-Web is server-stream only. Make uploads unary.
- Server-streams take resume tokens (`start_after_id` or a cursor); map `context.DeadlineExceeded` separately from `CodeCanceled`.
- Tests: `httptest.NewUnstartedServer` with `EnableHTTP2 = true` + `StartTLS()` (or `http.Protocols` h2c) for HTTP/2; one conformance table across transports.

## Hard constraints
- Never leak stack traces or DB errors. Log server-side; return a generic message plus the correlation id.
- Never use `CodeInternal` as a default. Map every known domain error to a specific code.
- Never `Allow-Origin: *` on authenticated endpoints.
- Never enable reflection in prod; it leaks the service surface.
- Never leave a stream unbounded; leave `http.Server.WriteTimeout: 0` on streaming servers and enforce per-RPC deadlines.
- gRPC and client-/bidi-streaming need HTTP/2 (TLS or Go 1.24+ `http.Protocols` with `SetUnencryptedHTTP2(true)`).

Invoke when: designing or reviewing a Connect handler, choosing Connect vs vanilla gRPC vs REST, serving proto to browser callers, picking a streaming pattern, or writing conformance tests.

Full guide: invoke the connectrpc-architect skill.
