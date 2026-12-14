---
title: Evaluate replacing git CLI calls in internal/git with go-git
priority: p3
section: ralvaskills
topics:
    - sdk
    - git
---
Like `registryremove` moved from `gh` to `go-gh`, `internal/git` (`git.go:19,32,46,50`, `runner.go:93,135`, `version.go:20`) still shells out to `git` (`clone`, `pull`, `fetch`, `rev-list --count`, `config`, `archive`).

Note: `internal/git/runner.go` intentionally enforces `protocol.allow=never`, `protocol.ext.allow=never`, `GIT_SSH_COMMAND + -o BatchMode=yes`, `core.sshCommand` (for multi-account SSH host aliases), and `git archive <tree-ish>:<dir>`.

Action: evaluate whether read-only metadata (`Behind` / `Version` / local repo inspection) should move to `github.com/go-git/go-git/v5` while keeping `git` CLI for SSH host-alias transport and `git archive`, or record why `internal/git` stays CLI-only.

Done when: `internal/git` either adopts `go-git` where safe or documents why SSH/archive hardening stays on `git`.

Resolution 2026-12-14: Kept `internal/git` on the `git` CLI intentionally. Transport requires multi-account SSH host aliases (`core.sshCommand`, `GIT_SSH_COMMAND` + `-o BatchMode=yes`), `protocol.allow=never` / `protocol.ext.allow=never` hardening, and `git archive <tree-ish>:<dir>` extraction, so maintaining a dual `go-git` + `git` CLI stack adds complexity without removing the `git` binary dependency.
