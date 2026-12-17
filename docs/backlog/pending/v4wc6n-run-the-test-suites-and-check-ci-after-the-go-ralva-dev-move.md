---
title: 'Run the test suites and check CI after the `go.ralva.dev` move'
priority: p3
section: ralvaskills
topics:
    - go-module-host
    - ralva-dev
---
The move was verified with `go build ./...` and `go vet ./...` only (plus `go test ./...` in `ralvaskills`). Run `go test ./...` in every library and app, then check that each repository's CI resolves the private `go.ralva.dev/*` modules: `GOPRIVATE`, `GONOSUMDB` and git credentials in the workflows and in `mise.toml`/`Taskfile.yml` still name `go.ralvarez.dev` in places the text sweep did not reach (secrets and repository variables).

**2026-12-17: the old host is gone.** A sweep of every active repo finds no `go.ralvarez.dev` in CI workflows, `mise.toml`, `Taskfile.yml`, shell scripts, `go.mod`, `go.sum` or Go sources. Tests were run in the modules touched this session (ralvaskills, ralvaledger, lib/config, identity, stylekit, ui-core). A full `go test` sweep of every library and app remains.
