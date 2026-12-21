---
title: 'Review the MCP surface: endpoint families and Code Mode'
priority: p3
section: ralvaskills
topics:
    - mcp
    - code-mode
---

Order: phase 1 only - measure, then revisit past ~20 tools. No sandbox.

Measured 2026-12-21 (`tools/list` over stdio, read-only mode): **6 tools, 9,155 bytes, ~2.3k tokens** (bytes/4), the `rsk://catalog` resource aside. The mutating set (`install_skills`, `add_source`, `remove_source`) adds three more tools in the full mode. Well under the budget: keep as is.

Current MCP surface: 9 tools plus the `rsk://catalog` resource in `internal/mcp` (6 of them in this project read-only mode). Measured 2026-12-21 from the tool registrations.

- [ ] Measure: `tools/list` of the server, bytes and tokens per tool and the total. Budget: ~1k tokens per tool with real schemas.
- [ ] Trim before splitting: merge overlapping tools, trim `outputSchema` (no prose, shared types in `$defs`), defer with `tools/list_changed` what a cold session does not need.
- [ ] If it is still costly, split into families: a complete principal endpoint plus dedicated endpoints per family (mutating vs read-only), one catalog with disjoint groups, one OAuth audience per URL, and a budget measured per endpoint.
- [ ] Offer the 1:1 surface behind a flag (`?codemode=false`) for a host that cannot run Code Mode.
- [ ] Code Mode (`search` + `execute`) only if after all that it is still past ~35k tokens or the agent chains steps habitually: sandbox with no ambient network or filesystem, hard limits, proxy bindings carrying the caller scopes and every call audited.
Reference: `mcp-architect` SURFACES.md (endpoint families, per-connection surface selection, Code Mode).
Exit: a measured decision (keep, split, Code Mode) recorded here with the numbers.

Medido 2026-12-21 en modo completo: **9 tools, 14.132 B (~3,5k tokens)**; las mutantes (`add_source`, `remove_source`, `install_skills`) suman ~5k sobre las 6 de read-only. Decisión: mantener. No hay fusión clara: cada mutante tiene su propio gate y ninguna read se subsume en otra.
