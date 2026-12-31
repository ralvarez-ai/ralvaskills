---
title: Migrate TOML parsing from BurntSushi/toml to pelletier/go-toml/v2
priority: p2
section: tech-debt
topics:
    - go-review-2026-12-31
    - toml-v2
---
## Context
Modernize TOML decoding/encoding: replace `github.com/BurntSushi/toml` with maintained `github.com/pelletier/go-toml/v2` (already used elsewhere in the portfolio). Affected: `github.com/BurntSushi/toml v1.6.0` used in `internal/tokensreport`, `internal/manifest/{mod,lock}.go`, `internal/config/bundles.go`, `internal/skill/names.go`, `internal/tool/codex.go`.

## Tasks
- [ ] Migrate the import and API calls to `github.com/pelletier/go-toml/v2` (decode/encode/struct tags), preserving error messages and output formatting.
- [ ] Update `go.mod`/`go.sum`; remove `BurntSushi/toml` when no imports remain.
- [ ] Add/update round-trip and malformed-input tests; run gofmt, `go test ./...`, `go vet`, and `rbg check --root docs/backlog`; commit with a clear Conventional Commit.
