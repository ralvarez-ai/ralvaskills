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
