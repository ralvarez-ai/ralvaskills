---
title: Remove sleeps from the OAuth and email sign-in tests
priority: p1
section: identity
topics:
    - sleeps
    - go
---
Nine files sleep, for example `oauth_test.go:388` (60 ms), `emailsignin_test.go:193,209` (80 ms), and `auth/jwt/keyed_test.go:289` (5 ms).

Action: Use the fake clock already available for token expiry, or wait on the store's signal.

Acceptance: No fixed sleeps in the identity tests.

Status (2026-12-14): 6 sweep commits landed on `test/sweep-2026-12-12` (`4ec4ac6..29a3337`). `auth/jwt/keyed_test.go` is fixed; 4 `*_test.go` files still call `time.Sleep` (`oauth_test.go`, `emailsignin_test.go`, `auth/fakes_test.go`, `gin/e2e_test.go`). `migrate` tests still need a rerun at load < 10.
