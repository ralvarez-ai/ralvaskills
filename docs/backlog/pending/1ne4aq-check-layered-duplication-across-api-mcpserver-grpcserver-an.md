---
title: Check layered duplication across api, mcpserver, grpcserver and cli tests
priority: p2
section: ralvafi
topics:
    - layers
    - duplication
---
The same features are tested at four layers: internal/api (75 test files), internal/mcpserver (18 files, 90 tests), internal/grpcserver (11) and internal/cli (15). Each layer may re-prove the same rule.

Action: For one feature, list each rule and the tests that prove it per layer. Keep each rule at the lowest layer that can prove it, and keep one transport-level test per layer.

Acceptance: A written mapping for one feature exists, and the duplicated cases are removed or merged.
