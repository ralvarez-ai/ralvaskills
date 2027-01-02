---
title: Route internal/git/git.go Pull and Behind through the hardened runner
priority: p1
section: ralvaskills
topics:
    - security
    - go
    - reuse
---
Cross-repo audit 2027-01-01 found `internal/git/git.go` (lines 16, 30, 34) calls raw `exec.CommandContext(ctx, "git", ...)` right next to the hardened `internal/git/runner.go`.

Bypassed protections:
- `core.hooksPath=/dev/null`
- `protocol.allow=never` / `submodule.recurse=false` / `transfer.fsckObjects=true`
- dropped `GIT_ASKPASS` / `SSH_ASKPASS` / `GIT_TERMINAL_PROMPT` / `GIT_SSH_COMMAND`
- credential scrubbing on stderr errors

Done when `Pull` and `Behind` go through `runner.go` (or share its hardening options) and tests cover the env/config args.

## Review & Progress (2027-01-01)
- Routed `Pull` via `runner.stream` (nil-safe stdout, captured/capped/scrubbed stderr) and `Behind` via `runner.run`.
- Added `behind`/`pull` helpers for `runner{allowFile: true}` tests + `TestPullHardenedRunner`.
- Verified: `go test -count=1 -race ./internal/git/...` (48/48 pass), `golangci-lint` (0 issues), `task lint:oneliners lint:separators lint:names` (clean).
