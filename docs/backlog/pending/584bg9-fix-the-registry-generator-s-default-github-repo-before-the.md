---
title: Fix the registry generator's default GitHub repo before the next local generate
priority: p1
section: ralvaskills
topics:
    - registry
    - tooling
---
`internal/registrygen.gitHubRepoDefault` and `internal/registryremove.gitHubRepoDefault` are `ralvarezdev/ralvaskills`; the repository publishes from `ralvarez-ai/ralvaskills`. `task registry:generate` does not pass `--github-repo`, so a local run writes `archive_url` values that 404.

This is what broke the 1.2.4 / 1.2.0 publish: the generated index pointed at `github.com/ralvarezdev/ralvaskills/releases/...`, which redirects to `ralvarez-ai` and then 404s because the release did not exist yet. CI passes `--github-repo ${{ github.repository }}` and is unaffected.

Action: pass `--github-repo ralvarez-ai/ralvaskills` from `Taskfile.yml` (and the `registry:sync-index` path), or change the constant and its tests. Check `cmd/registry-remove` too, since it deletes tags and releases by repo.

Acceptance: `task registry:generate` on a clean tree produces `archive_url` values under `ralvarez-ai/ralvaskills`, and `task registry:check` stays clean.
