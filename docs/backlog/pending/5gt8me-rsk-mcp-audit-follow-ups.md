---
title: rsk MCP audit follow-ups
priority: p2
section: ralvaskills
topics:
    - mcp
---
Follow-up of the MCP audit in ~/Dev/active/mcp-audits/2026-12-20/rsk.md.

## Recommendation
1. Dedupe batch input schemas with `$defs`/`oneOf`.
2. Trim tool descriptions.
3. Add the `setup-project` prompt (optional).
4. No merges, no new resources.

Status 2026-12-20: Added the `setup-project` prompt (`internal/mcp/prompt.go`, registered in `server.go`) and trimmed the repeated trust flow in `add_source`. Remains: `$defs` dedupe is a proposal only (the SDK infers schemas from Go structs).
