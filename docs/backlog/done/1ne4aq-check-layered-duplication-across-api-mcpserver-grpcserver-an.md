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

Mapping (2026-12-14), feature: movement update with omitted fields.

| Rule | Lowest layer that proves it | Transport test per layer |
|---|---|---|
| an omitted field keeps its stored value | internal/api (the lowest tested layer; no app-layer test) | api: `router_movement_types_test.go:152` (commission), `:174` (draft), `router_ifmatch_test.go` (ETag); grpcserver: `movements_test.go:198` (`KeepDraft`/`KeepComm` on the proto optionals); mcpserver: `movement_transport_test.go:363` (account tri-state), `movement_granular_test.go:68` (omitted draft), `:108` (commission) |

Each layer has its own omission semantics (JSON body absent, proto optional, MCP arg absent vs null), so each keeps one test and no case is a pure duplicate to remove. The e2e files under `mcpserver/client/grpc` prove wiring, not the rule.

Outcome (2026-12-14): mapping recorded; nothing removed because no case re-proves a rule without a layer-specific risk.

