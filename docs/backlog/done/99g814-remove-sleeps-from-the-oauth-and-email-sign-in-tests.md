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

Outcome (2026-12-14): verified on `test/sweep-2026-12-12` (HEAD `e846b85`): every remaining `time.Sleep` (`oauth_test.go:392`, `emailsignin_test.go:193,209`, `auth/fakes_test.go:189` called only from `synctest.Test` in `login_concurrency_test.go` and `hardening_test.go`, and `gin/e2e_test.go:258,260`) runs inside a `testing/synctest` virtual-time bubble. `task lint` passes (0 issues) and `go test -count=1 ./...` passed across all 47 packages (including `migrate`) at load 3.3.
