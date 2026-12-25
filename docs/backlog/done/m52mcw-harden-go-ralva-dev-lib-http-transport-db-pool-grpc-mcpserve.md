---
title: Harden go.ralva.dev/lib HTTP, transport, DB pool, gRPC, mcpserver, and auth defaults
priority: p1
section: lib
topics:
    - go-hardening
    - shared-lib
---
Source: cross-org Go production audit (2026-12-25), related to `ralvasend#dqtkkn`.

Inspected latest cached versions in `GOMODCACHE`:
- **`lib/http/rest@v0.24.0`**: Add cloned `http.Transport` + default timeout (`client/client.go:80`); wrap `io.ReadAll(resp.Body)` (`client/client.go:184`) with `io.LimitReader` (optional `MaxBodyBytes`) and EOF drain before close.
- **`lib/http/nethttp@v0.3.0`**: Add safe default `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, and `IdleTimeout` in `server.go:108` (with caller overrides).
- **`lib/http/gin@v0.20.2`**: Add `SetTrustedProxies` helper and timeout-bounded `http.Server` constructor (complements existing `bodylimit`, `cors`, `etag`, `gzip`, `idempotency`, `ratelimit`, `secureheaders`).
- **`lib/db/postgres@v0.16.3`**: Add `OpenPool(ctx, cfg)` enforcing `MaxConns`, `MinConns`, `MaxConnLifetime`, and `MaxConnIdleTime`.
- **`lib/rpc/grpc@v0.11.2`**: Default to TLS (opt-in plaintext for dev/tests), centralize `PerRPCCredentials`, and add `keepalive.ServerParameters` / `EnforcementPolicy` / `ClientParameters` support (`server.go:34-35`).
- **`lib/rpc/connectrpc@v0.5.2`**: Use cloned `http.Transport` + explicit timeout in `client.go:69` and `clientcredentials.go:78`.
- **`lib/secrets@v0.1.1`**: Use cloned `http.Transport` in `openbao/openbao.go:83`.
- **`lib/mcpserver@v0.19.0`**: Replace stdlib `log.Printf` in `recover.go:28` with `*slog.Logger`.
- **`lib/auth@v0.2.0`**: Confirm default empty `Accept` allow-list (`verifier.go:69`, currently `EdDSA` only) against `EdDSA` + `ML-DSA-65` transition list.
- **`finance@v0.8.0`**: Keep internal `fmt.Sprintf` SQL clause (`reporting/postgres/ledger.go:205`) commented/guarded.
