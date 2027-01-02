# gRPC Recipes (Go)

Reference implementations for the patterns in [SKILL.md](SKILL.md).

## Service definition

```proto
// acme/shop/users/v1/users.proto
// Unique <Verb><Noun>Request / <Verb><Noun>Response messages satisfy `buf lint STANDARD`.
service UserService {
  rpc GetUser(GetUserRequest) returns (GetUserResponse);
  rpc CreateUser(CreateUserRequest) returns (CreateUserResponse);
  rpc ListUsers(ListUsersRequest) returns (ListUsersResponse);          // cursor-paginated
  rpc UpdateUser(UpdateUserRequest) returns (UpdateUserResponse);
  rpc DeleteUser(DeleteUserRequest) returns (DeleteUserResponse);       // empty response message
  rpc WatchUsers(WatchUsersRequest) returns (stream WatchUsersResponse); // server-stream
}
```

Typed messages only: don't define `rpc Ping(StringValue) returns (StringValue)` - wrap in `PingRequest` / `PingResponse`.

## Domain → code mapping

```go
// internal/errors/grpc.go
func toGRPC(err error) error {
    switch {
    case errors.Is(err, users.ErrNotFound):
        return status.Error(codes.NotFound, err.Error())
    case errors.Is(err, users.ErrEmailExists):
        return status.Error(codes.AlreadyExists, err.Error())
    case errors.Is(err, auth.ErrInvalidToken):
        return status.Error(codes.Unauthenticated, "invalid token")
    case errors.Is(err, auth.ErrForbidden):
        return status.Error(codes.PermissionDenied, "")
    case errors.Is(err, db.ErrStale):
        return status.Error(codes.Aborted, "resource was modified")
    default:
        slog.Error("unexpected error", "err", err)
        return status.Error(codes.Internal, "internal error")  // never leak details
    }
}
```

## Interceptor chain

```go
import (
    "google.golang.org/grpc"
    "buf.build/go/protovalidate"
    protovalidate_mw "github.com/grpc-ecosystem/go-grpc-middleware/v2/interceptors/protovalidate"
)

server := grpc.NewServer(
    grpc.ChainUnaryInterceptor(
        recovery.UnaryServerInterceptor(),       // 1. panic -> INTERNAL
        requestid.UnaryServerInterceptor(),      // 2. assign correlation id
        slogger.UnaryServerInterceptor(),        // 3. structured access log
        auth.UnaryServerInterceptor(authSvc),    // 4. authenticate (sets user in ctx)
        protovalidate_mw.UnaryServerInterceptor( // 5. validate request per protovalidate
            mustNewValidator(),
        ),
        metrics.UnaryServerInterceptor(),        // 6. instrument latency/codes
    ),
    grpc.ChainStreamInterceptor(/* analogous stream interceptors */),
)
```

## Client-side deadline

```go
ctx, cancel := context.WithTimeout(ctx, 5*time.Second)
defer cancel()
resp, err := client.GetUser(ctx, &pb.GetUserRequest{Id: id})
```

## Health, reflection & graceful shutdown

```go
import (
    "google.golang.org/grpc/health"
    "google.golang.org/grpc/health/grpc_health_v1"
    "google.golang.org/grpc/reflection"
)

healthSrv := health.NewServer()
grpc_health_v1.RegisterHealthServer(srv, healthSrv)
healthSrv.SetServingStatus("", grpc_health_v1.HealthCheckResponse_SERVING)

if cfg.Env != "prod" {
    reflection.Register(srv) // dev only
}

// On SIGTERM/SIGINT: drain health, bounded GracefulStop, then force Stop.
<-ctx.Done()
healthSrv.Shutdown() // flips all services to NOT_SERVING
time.Sleep(5 * time.Second) // optional LB propagation window

stopped := make(chan struct{})
go func() {
    srv.GracefulStop()
    close(stopped)
}()

select {
case <-stopped:
case <-time.After(25 * time.Second):
    srv.Stop() // prevent hanging indefinitely on open streams until SIGKILL
}
```

## In-process testing - `bufconn`

```go
func TestGetUser(t *testing.T) {
    lis := bufconn.Listen(1024 * 1024)
    srv := grpc.NewServer(/* interceptors */)
    pb.RegisterUserServiceServer(srv, newTestHandler(t))
    go func() { _ = srv.Serve(lis) }()
    t.Cleanup(srv.Stop)

    // Three slashes put bufnet in the endpoint path (empty authority).
    conn, err := grpc.NewClient("passthrough:///bufnet",
        grpc.WithContextDialer(func(ctx context.Context, _ string) (net.Conn, error) {
            return lis.DialContext(ctx)
        }),
        grpc.WithTransportCredentials(insecure.NewCredentials()),
    )
    require.NoError(t, err)
    t.Cleanup(func() { _ = conn.Close() })

    client := pb.NewUserServiceClient(conn)
    resp, err := client.GetUser(t.Context(), &pb.GetUserRequest{Id: "test"})
    require.NoError(t, err)
    require.Equal(t, "test", resp.GetUser().GetId())
}
```

## Client service config & `otelgrpc`

```go
const serviceConfig = `{
  "loadBalancingConfig": [{"round_robin": {}}],
  "methodConfig": [{
    "name": [{"service": "acme.shop.users.v1.UserService", "method": "GetUser"}],
    "retryPolicy": {
      "maxAttempts": 3,
      "initialBackoff": "0.1s",
      "maxBackoff": "1s",
      "backoffMultiplier": 2,
      "retryableStatusCodes": ["UNAVAILABLE"]
    }
  }]
}`

conn, err := grpc.NewClient("dns:///users:50051",
    grpc.WithTransportCredentials(creds),
    grpc.WithDefaultServiceConfig(serviceConfig),
    grpc.WithStatsHandler(otelgrpc.NewClientHandler()),
)

srv := grpc.NewServer(
    grpc.StatsHandler(otelgrpc.NewServerHandler()),
    // ...interceptors
)
```
