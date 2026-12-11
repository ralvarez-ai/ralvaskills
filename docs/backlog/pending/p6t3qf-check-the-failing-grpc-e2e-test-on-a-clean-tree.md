---
title: Check the failing gRPC movement e2e test on a clean tree
priority: p1
section: ralvafi
topics:
    - tests
    - grpc
---
`internal/mcpserver/client/grpc` `TestRemoteGRPC_MovementCoreEndToEnd` fails with `CreateMovement: InvalidArgument type is not a stored movement type` (grpc_movement_core_e2e_test.go:35). The sweep did not touch that package. It has not been checked on a clean tree, so it may predate the sweep.

Action: run the test on the sweep's base commit and on the sweep branch test/sweep-sleeps. If it fails on the base too, file a separate fix item.
