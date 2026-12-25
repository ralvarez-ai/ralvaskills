---
title: Extend Go, gRPC, SQL, REST, and security skills with production-hardening rules
priority: p2
section: ralvaskills
topics:
    - go-hardening
    - skills
---
Source: cross-org Go production audit (2026-12-25).

Audit of installed skills showed nearly none of these rules are codified yet:
- **`go-architect`**: Add `http.Server` timeouts (`ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, `IdleTimeout`), `http.DefaultTransport.Clone()` (`MaxIdleConns`, `MaxIdleConnsPerHost`, `IdleConnTimeout`, `Client.Timeout`), `resp.Body` EOF drain (`io.Copy(io.Discard, ...)`), `io.LimitReader` / `MaxBytesHandler`, Gin hardening (`SetMode(ReleaseMode)`, `gin.New()`, `SetTrustedProxies`, typed structs over `gin.H`, specific binders), Go 1.27 `encoding/json/v2` + `jsontext` (and avoiding `any`/`map[string]any` in hot paths; 3rd-party JSON engines only after pprof), `math/rand/v2`, and container runtime notes (native `GOMAXPROCS` replaces `automaxprocs` on Go 1.27; `GOMEMLIMIT`).
- **`grpc-architect`**: Add `keepalive.ServerParameters` / `EnforcementPolicy` / `ClientParameters`, `MaxRecvMsgSize` / `MaxSendMsgSize`, TLS-by-default (`RequireTransportSecurity() == true`), and `PerRPCCredentials` / `credentials/oauth` guidance plus unary + stream interceptor parity.
- **`sql-architect`**: Add explicit connection pool bounds (`MaxOpenConns`, `MaxIdleConns`, `ConnMaxLifetime`, `ConnMaxIdleTime` and `pgxpool` equivalents) and bulk write guidance (`pgx.CopyFrom` / `pgx.Batch`).
- **`rest-api-architect`**: Add `http.Server` timeouts, `MaxBytesHandler`, `SetTrustedProxies`, and `resp.Body` EOF drain notes.
- **`security-reviewer`**: Add checks for Slowloris (`ReadHeaderTimeout`), XFF spoofing (`SetTrustedProxies`), unbounded `io.ReadAll(resp.Body)` / missing body limits, WebSocket Origin validation (`OriginPatterns` / CSWSH), gRPC `insecure.NewCredentials()` / `RequireTransportSecurity() == false`, and `math/rand` vs `crypto/rand`.
