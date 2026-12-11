---
title: Standardise on the injected sleep for the remaining sleep tests
priority: p2
section: lib
topics:
    - sleeps
    - go
---
13 files sleep, for example `resilience/supervise/supervise_test.go:464`, `lifecycle/helpers_test.go:33` and `ratelimit/memory/limiter_test.go:77`. `resilience/retry/retry_test.go` already injects a fake sleep, which is the pattern to copy.

Action: Inject the clock or sleep in each package that waits, following retry_test.go.

Acceptance: No real sleep in lib tests except a named poll.
