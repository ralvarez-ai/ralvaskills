# ConnectRPC Recipes (Go)

Reference implementations for the patterns in [SKILL.md](SKILL.md).

## Service definition

```proto
// acme/shop/users/v1/users.proto
// Every RPC uses unique <Verb><Noun>Request / <Verb><Noun>Response messages
// to pass `buf lint STANDARD` (RPC_RESPONSE_STANDARD_NAME / RPC_REQUEST_RESPONSE_UNIQUE).
service UserService {
  rpc GetUser(GetUserRequest) returns (GetUserResponse);
  rpc CreateUser(CreateUserRequest) returns (CreateUserResponse);
  rpc ListUsers(ListUsersRequest) returns (ListUsersResponse);          // cursor-paginated
  rpc UpdateUser(UpdateUserRequest) returns (UpdateUserResponse);
  rpc DeleteUser(DeleteUserRequest) returns (DeleteUserResponse);       // empty response message
  rpc WatchUsers(WatchUsersRequest) returns (stream WatchUsersResponse); // server-stream
}
```

```yaml
# buf.gen.yaml - paths=source_relative keeps generated files beside the proto tree
version: v2
plugins:
  - remote: buf.build/protocolbuffers/go
    out: gen
    opt: paths=source_relative
  - remote: buf.build/connectrpc/go          # or: local: protoc-gen-connect-go
    out: gen
    opt: paths=source_relative
```

## Mounting handlers with the interceptor chain

```go
import (
    "net/http"

    "connectrpc.com/connect"
    "connectrpc.com/otelconnect"
    "connectrpc.com/validate"

    usersv1 "acme/shop/gen/users/v1"
    "acme/shop/gen/users/v1/usersv1connect"
)

func newMux(svc UserService, authSvc AuthService, cfg Config) (http.Handler, error) {
    otelInterceptor, err := otelconnect.NewInterceptor()
    if err != nil {
        return nil, err
    }

    mux := http.NewServeMux()
    path, handler := usersv1connect.NewUserServiceHandler(
        &userServer{svc: svc},
        connect.WithRecover(func(ctx context.Context, spec connect.Spec, _ http.Header, r any) error {
            // 1. panic -> CodeInternal (covers unary + streaming; preserves http.ErrAbortHandler)
            slog.ErrorContext(ctx, "panic", "method", spec.Procedure, "panic", r)
            return connect.NewError(connect.CodeInternal, errInternal)
        }),
        connect.WithInterceptors(
            requestIDInterceptor(),    // 2. correlation id in ctx + response/error meta
            loggingInterceptor(),      // 3. structured access log
            authInterceptor(authSvc),  // 4. authenticate (principal in ctx)
            validate.NewInterceptor(), // 5. protovalidate rules from the .proto
            otelInterceptor,           // 6. metrics + traces
        ),
        connect.WithReadMaxBytes(4<<20),   // required: default is unlimited
        connect.WithSendMaxBytes(4<<20),
        connect.WithCompressMinBytes(1024), // gzip responses >= 1 KiB (WithSendGzip is client-only)
    )
    mux.Handle(path, handler)

    // Health is always on; reflection is dev-only.
    mux.Handle(grpchealth.NewHandler(grpchealth.NewStaticChecker(usersv1connect.UserServiceName)))
    if cfg.Dev {
        reflector := grpcreflect.NewStaticReflector(usersv1connect.UserServiceName)
        mux.Handle(grpcreflect.NewHandlerV1(reflector))
        mux.Handle(grpcreflect.NewHandlerV1Alpha(reflector))
    }
    return mux, nil
}

// newServer configures HTTP/1.1 + plaintext HTTP/2 (Go 1.24+) behind a TLS-terminating LB.
// For direct TLS, omit SetUnencryptedHTTP2 and call ListenAndServeTLS instead.
func newServer(addr string, handler http.Handler) *http.Server {
    var protocols http.Protocols
    protocols.SetHTTP1(true)
    protocols.SetUnencryptedHTTP2(true) // required for plaintext gRPC and client/bidi streams
    return &http.Server{
        Addr:              addr,
        Handler:           handler,
        Protocols:         &protocols,
        ReadHeaderTimeout: 5 * time.Second,
        IdleTimeout:       120 * time.Second,
        WriteTimeout:      0, // never set flat WriteTimeout on streaming servers; use RPC deadlines
    }
}
```

## Domain → `connect.Code` mapping

```go
// internal/errors/connect.go
func toConnect(err error) error {
    switch {
    case errors.Is(err, users.ErrNotFound):
        return connect.NewError(connect.CodeNotFound, err)
    case errors.Is(err, users.ErrEmailExists):
        return connect.NewError(connect.CodeAlreadyExists, err)
    case errors.Is(err, auth.ErrInvalidToken):
        return connect.NewError(connect.CodeUnauthenticated, errors.New("invalid token"))
    case errors.Is(err, auth.ErrForbidden):
        return connect.NewError(connect.CodePermissionDenied, nil)
    case errors.Is(err, db.ErrStale):
        return connect.NewError(connect.CodeAborted, errors.New("resource was modified"))
    default:
        slog.Error("unexpected error", "err", err)
        return connect.NewError(connect.CodeInternal, errors.New("internal error")) // never leak
    }
}

// Attach machine-readable detail (read via errors.As(err, &cerr) and cerr.Details()).
func validationError(requestID string, fields []*errdetails.BadRequest_FieldViolation) error {
    cerr := connect.NewError(connect.CodeInvalidArgument, errors.New("invalid request"))
    cerr.Meta().Set("X-Request-Id", requestID)
    if detail, derr := connect.NewErrorDetail(&errdetails.BadRequest{FieldViolations: fields}); derr == nil {
        cerr.AddDetail(detail)
    }
    if info, derr := connect.NewErrorDetail(&errdetails.ErrorInfo{
        Reason:   "VALIDATION_FAILED",
        Metadata: map[string]string{"request_id": requestID},
    }); derr == nil {
        cerr.AddDetail(info)
    }
    return cerr
}
```

## Interceptors - request-id (unary + streaming)

Use `connect.WithRecover(...)` (above) for panic recovery instead of a unary-only interceptor - it covers streaming RPCs and re-panics `http.ErrAbortHandler`.

```go
type ctxKey int

const requestIDKey ctxKey = iota

var errInternal = errors.New("internal error")

type requestIDInterceptorImpl struct{}

func requestIDInterceptor() connect.Interceptor { return requestIDInterceptorImpl{} }

func attachRequestIDError(err error, id string) error {
    var cerr *connect.Error
    if !errors.As(err, &cerr) {
        cerr = connect.NewError(connect.CodeOf(err), err)
    }
    cerr.Meta().Set("X-Request-Id", id)
    return cerr
}

func (requestIDInterceptorImpl) WrapUnary(next connect.UnaryFunc) connect.UnaryFunc {
    return func(ctx context.Context, req connect.AnyRequest) (connect.AnyResponse, error) {
        id := req.Header().Get("X-Request-Id")
        if id == "" {
            id = newID()
        }
        resp, err := next(context.WithValue(ctx, requestIDKey, id), req)
        if err != nil {
            return nil, attachRequestIDError(err, id) // resp is nil on error
        }
        if resp != nil {
            resp.Header().Set("X-Request-Id", id)
        }
        return resp, nil
    }
}

func (requestIDInterceptorImpl) WrapStreamingClient(next connect.StreamingClientFunc) connect.StreamingClientFunc {
    return next
}

func (requestIDInterceptorImpl) WrapStreamingHandler(next connect.StreamingHandlerFunc) connect.StreamingHandlerFunc {
    return func(ctx context.Context, conn connect.StreamingHandlerConn) error {
        id := conn.RequestHeader().Get("X-Request-Id")
        if id == "" {
            id = newID()
        }
        conn.ResponseHeader().Set("X-Request-Id", id)
        if err := next(context.WithValue(ctx, requestIDKey, id), conn); err != nil {
            return attachRequestIDError(err, id)
        }
        return nil
    }
}
```

## Streaming server handler

```go
func (s *userServer) WatchUsers(
    ctx context.Context,
    req *connect.Request[usersv1.WatchUsersRequest],
    stream *connect.ServerStream[usersv1.WatchUsersResponse],
) error {
    after := req.Msg.GetStartAfterId() // resume token - reconnect from a known point
    events, unsubscribe := s.subscribe(ctx, after)
    defer unsubscribe()
    for {
        select {
        case <-ctx.Done():
            if errors.Is(ctx.Err(), context.DeadlineExceeded) {
                return connect.NewError(connect.CodeDeadlineExceeded, ctx.Err())
            }
            return connect.NewError(connect.CodeCanceled, ctx.Err())
        case ev, ok := <-events:
            if !ok {
                return nil
            }
            after = ev.GetId()
            if err := stream.Send(ev); err != nil {
                return err // Send already carries the right code (e.g. client canceled)
            }
        }
    }
}
```

## Typed client with deadline

```go
client := usersv1connect.NewUserServiceClient(httpClient, baseURL) // Connect protocol by default

ctx, cancel := context.WithTimeout(ctx, 5*time.Second)
defer cancel()

resp, err := client.GetUser(ctx, connect.NewRequest(&usersv1.GetUserRequest{Id: id}))
if err != nil {
    var cerr *connect.Error
    if errors.As(err, &cerr) && cerr.Code() == connect.CodeNotFound {
        // branch on cerr.Code(); inspect details via cerr.Details() and d.Value()
    }
    return err
}
_ = resp.Msg
```

- Force a protocol with `connect.WithGRPC()` / `connect.WithGRPCWeb()`; wrap a call in a shared retry/backoff policy instead of a hand-rolled loop.

## `httptest` + conformance-style test

```go
// One client factory per transport of the same Go port.
type transport struct {
    name  string
    build func(t *testing.T, svc UserService) usersv1connect.UserServiceClient
}

func newConnectClient(t *testing.T, svc UserService) usersv1connect.UserServiceClient {
    t.Helper()
    mux := http.NewServeMux()
    path, h := usersv1connect.NewUserServiceHandler(&userServer{svc: svc})
    mux.Handle(path, h)
    // Enable HTTP/2 so gRPC and client/bidi stream tests work (plain httptest.NewServer is HTTP/1.1 only).
    srv := httptest.NewUnstartedServer(mux)
    srv.EnableHTTP2 = true
    srv.StartTLS()
    t.Cleanup(srv.Close)
    return usersv1connect.NewUserServiceClient(srv.Client(), srv.URL)
}

func TestUserServiceConformance(t *testing.T) {
    t.Parallel()
    svc := newTestUserService(t)
    transports := []transport{
        {"connect", newConnectClient},
        {"grpc", newGRPCBufconnClient},  // bufconn - see grpc-architect
        {"grpcweb", newGRPCWebClient},
    }
    for _, tc := range transports {
        t.Run(tc.name, func(t *testing.T) {
            t.Parallel()
            client := tc.build(t, svc)
            t.Run("not_found", func(t *testing.T) {
                t.Parallel()
                _, err := client.GetUser(t.Context(),
                    connect.NewRequest(&usersv1.GetUserRequest{Id: "missing"}))
                var cerr *connect.Error
                require.ErrorAs(t, err, &cerr)
                require.Equal(t, connect.CodeNotFound, cerr.Code())
            })
        })
    }
}
```

## Connect code reference

| Code | HTTP | Use for |
|---|---|---|
| `CodeInvalidArgument` | 400 | request fails schema or business validation |
| `CodeFailedPrecondition` | 412 | request valid but system state forbids it (e.g. delete a non-empty resource) |
| `CodeOutOfRange` | 400 | numeric / range-specific violation distinct from `InvalidArgument` |
| `CodeUnauthenticated` | 401 | missing or invalid credentials |
| `CodePermissionDenied` | 403 | authenticated but not authorized |
| `CodeNotFound` | 404 | resource doesn't exist |
| `CodeAlreadyExists` | 409 | unique-constraint or idempotency-key collision |
| `CodeAborted` | 409 | concurrency conflict (ETag-equivalent) - re-fetch and retry |
| `CodeResourceExhausted` | 429 | rate limit; per-tenant quota |
| `CodeDeadlineExceeded` | 504 | the request didn't complete in time - set by the runtime |
| `CodeUnavailable` | 503 | transient - load-balancer drained, restart in progress; client retries |
| `CodeUnimplemented` | 404 | method exists in proto but server doesn't handle it (rollout) |
| `CodeInternal` | 500 | unexpected server-side failure |
| `CodeDataLoss` | 500 | corrupted or lost data |
| `CodeCanceled` | 499 | the client went away |
| `CodeUnknown` | 500 | fallback when nothing else fits |

## Connect vs vanilla gRPC vs REST comparison

| Dimension | Connect | vanilla gRPC | REST / OpenAPI |
|---|---|---|---|
| Browser callers | ✅ no proxy | ❌ needs a gRPC-Web proxy | ✅ |
| Client/bidi streaming to browsers | ❌ (gRPC-Web: server-stream only) | ❌ | n/a |
| Streaming (backend) | ✅ all four, HTTP/2 | ✅ all four | ❌ (SSE/long-poll only) |
| Contract | `.proto` | `.proto` | OpenAPI |
| `curl` / manual testing | ✅ JSON mode | ❌ (grpcurl) | ✅ |
| HTTP caching (ETag/Cache-Control) | ❌ | ❌ | ✅ |
| Public API discoverability | ❌ | ❌ | ✅ |
