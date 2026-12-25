# gRPC Architecture (digest)

Vanilla gRPC for backend-to-backend services: .proto services, status codes, interceptor chain, deadlines, bufconn tests.

## Always-on rules
- One service per file, named after the resource; methods verb-noun.
- Every method gets unique `<Verb><Noun>Request` / `<Verb><Noun>Response` (prefer empty `<Verb><Noun>Response {}` over `google.protobuf.Empty` for `buf lint STANDARD`).
- Pagination by cursor: `ListUsersRequest { cursor, limit }` -> `ListUsersResponse { users, next_cursor }`.
- Return errors via `status.Error(code, msg)`; map domain errors to specific standard codes in one central place (don't default to `INTERNAL`).
- `status.WithDetails` (ErrorInfo, BadRequest) for machine-readable context; include a correlation id.
- Interceptor chain, outermost first: recovery -> request-id -> log -> auth -> validation -> metrics. Same chain for streams.
- Validation via `go-grpc-middleware/v2/interceptors/protovalidate`, returns `INVALID_ARGUMENT`.
- Generated handlers are thin shims; logic lives in service-layer code.
- Every call has a deadline (unary 5-30s; streams long but bounded). Check `ctx.Err()`, propagate `ctx`, wrap handler slightly under client deadline.
- Correlation id in one header (e.g. `x-request-id`), read by interceptor, put in ctx, logged.
- Health service (`grpc.health.v1`) always on; shutdown flips `NOT_SERVING`, runs bounded `GracefulStop()`, then `Stop()`.
- Server-streams carry a resume cursor; bidi protocol sketched in .proto comments.
- Test with `bufconn` (`passthrough:///bufnet`, `lis.DialContext`); real port only for TLS/HTTP2 checks.
- Reuse one `grpc.ClientConn` per target service at startup; HTTP/2 multiplexes concurrent RPCs.
- Configure `keepalive` (`ServerParameters` with `MaxConnectionAge` + `MaxConnectionAgeGrace`, `EnforcementPolicy`, `ClientParameters`) and explicit `MaxRecvMsgSize` / `MaxSendMsgSize`.
- Default to TLS; use `credentials/oauth` (`RequireTransportSecurity() == true`) and verify tokens in both unary and stream interceptors.
- Table-driven tests; `grpcurl` pinned in task runner/mise; gRPC for east-west, separate OpenAPI REST for public APIs (no `grpc-gateway`).

## Hard constraints
- Never send raw primitives or `google.protobuf.Empty` as request input.
- Never leak stack traces or DB errors; return generic `INTERNAL` with correlation id.
- Never send large payloads in metadata; business data goes in message fields.
- Never send bearer tokens over `insecure.NewCredentials()` outside explicit dev/loopback networks.
- Always set stream deadlines; never leave `GracefulStop()` unbounded.
- Reflection on in dev, off in production.
- Don't use streaming to "save round-trips"; start with unary plus pagination.

Full guide: invoke the grpc-architect skill.
