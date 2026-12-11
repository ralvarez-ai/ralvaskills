---
title: Remove the sleeps that need a product seam
priority: p2
section: coding-agents-benchmarks
topics:
    - sleeps
    - seams
---
Remaining fixed waits: web `conditional.test.ts` waits on `conditional.ts`'s fire-and-forget body store (`void response.clone().text().then(store)`). Go: `cmd/server/promoter_test.go:57` and `promoter_wiring_test.go:65` (200 ms before a pass), `internal/idempotency/idempotency_test.go:494` (200 ms for a claim), `cmd/bench/sync_push_test.go:102` (ambient time), `cmd/bench-worker/limiter_test.go:55` and `samples_test.go:115,147`.

Action: Add the smallest product seam per case: a returned promise or done channel, a pass or claim hook, an injected clock. One seam per change, with a test that fails without it.

Acceptance: Each listed site has no sleep. Any remaining wait is a deadline-bounded poll with a named signal.
