---
title: Fix the gRPC movement e2e test that writes a retired movement type
priority: p1
section: ralvafi
topics:
    - tests
    - grpc
status: done
---
`internal/mcpserver/client/grpc` `TestRemoteGRPC_MovementCoreEndToEnd` fails on the sweep base (4c33657c) and on test/sweep-sleeps with `CreateMovement: InvalidArgument type is not a stored movement type`. Pre-existing, not caused by the sweep.

Cause: commit b6643174 dropped the retired types from the gRPC contracts. `protoenum.MovementTypeInputToProto` has no entry for `income`, so the client sends `MOVEMENT_TYPE_INPUT_UNSPECIFIED`. The test builds its `InsertParams` with `movement.MovementTypeIncome`, a retired type that app writes no longer accept (`IsRetired`).

Action: have the test use an active income type (`MovementTypeActiveIncome` or another non-retired income type) and check its assertions still hold. Then add a logic test in `protoenum` that every non-retired stored type maps to a non-UNSPECIFIED input, so the contract drift fails in the fast tier. Do not raise timeouts or add retries.

Outcome (2026-12-12): the e2e test uses MovementTypeActiveIncome through one entryType constant; a drift test TestMovementTypeInputRoundTrip guards the request enum. The e2e test passes. Commits 769ec9e2 and 1e607fe2 on test/sweep-sleeps (ralvafi).
