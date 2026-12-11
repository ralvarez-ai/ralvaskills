---
title: Remove fixed sleeps from the notifier event tests
priority: p1
section: ralvafi
topics:
    - sleeps
    - go
---
`internal/notifierevents/pushgone_test.go` sleeps 300 ms three times. `account/profile/postgres/store_test.go:416` sleeps 2 ms.

Action: Replace with a done signal or an injected clock, following the retry pattern in the Go skill.

Acceptance: No `time.Sleep` in test files outside a deadline-bounded poll.
