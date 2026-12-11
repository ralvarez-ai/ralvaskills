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
