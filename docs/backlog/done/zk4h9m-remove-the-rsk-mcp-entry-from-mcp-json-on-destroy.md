---
title: Remove the rsk MCP entry from .mcp.json on destroy
priority: p2
section: ralvaskills
topics:
    - rsk
    - mcp
---
`rsk destroy --yes` in a project created with `new --for claude-code` removes
`.rsk/`, drops the `@.rsk/CLAUDE.md` import and cleans `opencode.json`, but
leaves `.mcp.json` in place with the `rsk` server still registered. The command
reports "removed .rsk/ and cleaned up tool configs", so the leftover is silent.

Reproduce:

    rsk new --for claude-code && rsk destroy --yes && ls -A

Expected: no `.mcp.json`, or a `.mcp.json` with the rsk entry removed (other
servers preserved). Found while writing the binary-level e2e tier; the tier
asserts the `.rsk` and `CLAUDE.md` half of this and should gain the `.mcp.json`
assertion when it is fixed.

Outcome (2026-12-14): `cmd/rsk/destroy.go:154` calls `unregisterMCP` -> `t.UnregisterMCP(cwd)` (`internal/tool/claude_mcp.go:44`), and `e2e/cli_test.go` (`TestDestroyKeepsAgentsMd`) now prepends the built binary dir to `PATH` and asserts `.mcp.json` has `"rsk"` after `new` and no `"rsk"` entry after `destroy`. `go test ./e2e/...` (7 passed) and `golangci-lint` on `./e2e/...` pass.
