---
title: Check the failing gRPC movement e2e test on a clean tree
priority: p1
section: ralvafi
topics:
    - tests
    - grpc
status: done
---
Outcome: the test fails on the sweep base (4c33657c) too, so it predates the sweep. Same error there. Root cause and the fix are filed as r7xq3m (the test writes a retired movement type that the contract change in b6643174 no longer maps).

Acceptance: met. Checked on base and on test/sweep-sleeps; separate fix item filed.
