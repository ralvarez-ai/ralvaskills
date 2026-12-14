---
title: Replace fixed sleeps in integration tests with readiness waits
priority: p1
section: uns-platform
topics:
    - sleeps
    - go
---
29 test files sleep. The worst are the integration tests that wait for a server to come up: `cmd/historian/e2e_integration_test.go:65,103`, `cmd/controlplane/run_integration_test.go:85`, `cmd/unsmcp/run_integration_test.go:64`.

Action: Replace each start-up sleep with a readiness probe (health endpoint or listening port) under one deadline. Keep the deadline in one constant.

Acceptance: No fixed sleep in integration tests. Each start-up waits for a readiness signal.

Status (2026-12-14): 5 sweep commits landed on `test/sweep-2026-12-12` (`9df606c..59f0a27`), adding `internal/testdata/poll.go` and fixing kvbridge/protocol/mqttw/historian sleeps. 23 `*_test.go` files still call `time.Sleep` (including 8 deferred needing production hooks).
