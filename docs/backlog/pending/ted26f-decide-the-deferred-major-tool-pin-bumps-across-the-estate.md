---
title: Decide the deferred major tool-pin bumps across the estate
priority: p3
section: ralvaskills
topics:
    - tooling
    - mise
---

The 2026-12-17 estate pin sweep adopted every non-major bump it could verify (490 rows across 102 repos, all
committed where the suite was green) and deferred the rest by policy: same-leading-component bumps yes, 0.x minors
and majors no, python only on adjacent minors. What is left is 277 deferred rows in all 102 repos, one decision
per family:

- **pnpm 11→12** ×88 (mostly 11.11.0→12.29.0; two repos on 10.34.9, one on 9.15.4). The big one; touches the
  most repos.
- **uv 0.12/0.11/0.9→0.13** ×100.
- **goimports + deadcode 0.53→0.54** ×20 + ×19 (paired; one decision covers both).
- **trivy 0.70/0.72→0.77** ×19.
- **node 22→26** ×14.
- **ruff 0.16→0.17** ×7, **harbor 0.18→0.28** ×8, and one-offs: nats 0.4→0.5.2, markdownlint-cli2 0.23→0.24.2,
  dotnet, pixi, tinygo.

Adjacent, same decision shape: **golangci-lint 2.16.0** is adopted everywhere except four repos where its new
gosec rules flag committed code (G125 `ralvapass internal/probe/probe.go:82`; G301 `m2p internal/chromium.go:193`,
`converter.go:153`, `native.go:60`; G302 `ralvaskills internal/manifest/exclude.go:55`, `internal/tool/claude.go:211`).
There the gcl pin was reverted to 2.15.0 while the other bumps stayed. Decide per repo: fix the flagged code and
take 2.16, or stay on 2.15.

The global chezmoi-managed `~/.config/mise/config.toml` pins (node 26.14.0→26.15.1, pnpm 11.11.0→12.29.0,
uv 0.12.19→0.13.17) were out of scope and await the same calls.

Full per-repo list: `~/Dev/sweep-2026-12-17/mise-bump-plan-v2.json`, key `defer` (`[tool, current, latest, majorFlag]`).
Done when each family has a keep-or-adopt decision recorded here and the adopted ones are applied repo by repo
with the usual `task check` gate.
