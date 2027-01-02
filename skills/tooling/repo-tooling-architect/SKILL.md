---
name: repo-tooling-architect
version: 1.19.0
description: Repo-root developer tooling standards - .editorconfig, .gitignore, agent ignore files, mise/proto pinning, Task/just runner, pre-commit, env vars, Renovate, dependency scanning (osv-scanner, govulncheck, pip-audit, pnpm audit), AGENTS.md, and modernise linters. Use when scaffolding or auditing a repo's tooling layer.
---

# Repo Tooling Architecture

Language-agnostic productivity files at the repo root that shape how contributors and CI interact with the code. Pairs with every language and framework architect skill. Pinned tool versions in [STACK.md](STACK.md); config templates in [RECIPES.md](RECIPES.md); Task naming grammar in [TASKFILE.md](TASKFILE.md); language linters and native alternatives in [LINTERS.md](LINTERS.md).

## Decision model

Add a tool only when **all three** are true:

1. **It pays back on day one.** Useful from the first PR, not "eventually."
2. **Install cost < cost of going without it.** A 30-second install beats a brittle 30-minute OS-specific setup.
3. **No language-native option already covers it.** `go test` needs no wrapper; `uv run` needs no `task` in a one-language repo.

- **No unpinned host CLI dependencies in `scripts/` or tests:** use declared project packages (`sharp`, `@resvg/resvg-js`, `archiver`, `libxml2-wasm`) rather than assuming `magick`, `zip`, `rsvg-convert`, or `xmllint` on `PATH`, and never silently skip a schema/gate test when a host binary is missing if a library/WASM validator exists.

## 1. `.editorconfig`

Always include; ends indent-style wars with zero ceremony. Template in [RECIPES.md §1](RECIPES.md#1-editorconfig) (4 spaces default, tabs for Go/Makefile, 2 spaces for YAML/JSON/web, keep trailing whitespace in Markdown).

## 2. `.gitignore` and agent ignore files

Always include a trimmed, language-specific `.gitignore` seeded from [github.com/github/gitignore](https://github.com/github/gitignore). Put local-only exclusions (`.idea/`, `.vscode/settings.json`) in `.git/info/exclude` or `~/.gitignore_global`.

**Agent ignore files** keep committed noise (lockfiles, vendored deps, generated code, build outputs) out of AI context while keeping manifests readable:

- **Python:** `.venv/`, `venv/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `htmlcov/`, `*.egg-info/`, `uv.lock`, `poetry.lock`
- **Go:** `vendor/`, `go.sum`
- **TS/JS:** `node_modules/`, `dist/`, `build/`, `.next/`, `.nuxt/`, `.turbo/`, `.vite/`, `coverage/`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `bun.lock`, `bun.lockb`
- **Client mapping:** Gemini CLI / Antigravity read `.geminiignore` (and `.antigravityignore`); OpenCode reads `.gitignore` plus `.ignore` overrides; Claude Code uses `permissions.deny` `Read(...)` entries.

## 3. Tool version pinning - `mise` (default), `proto` (alternative)

Pin every repo tool in one committed file so local and CI versions match.

- **Default: `mise` (`mise.toml`)** - broadest plugin coverage via asdf-legacy plugins and Windows support (`winget`/`brew`/`scoop`); requires shell activation (`eval "$(mise activate bash)"`). Sample in [RECIPES.md §3](RECIPES.md#3-misetoml).
- **Alternative: `proto` (`.prototools`)** - strict version-only separation with PATH shims (no shell activation), smaller plugin ecosystem.

## 4. Task runner - `Task` (default) or `just` (alternative)

**Skip for single-language projects.** Add a runner for multi-language repos, multi-service compose stacks, or multi-step workflows. Pick **one** per repo (never mix `Taskfile.yml` and `justfile`).

- **Default: `Task` (`Taskfile.yml`)** - incremental `sources:`/`generates:`, `--watch`, built-in POSIX-sh on Windows, `dotenv:` loading, `task --list`. Sample and `includes:` pattern (`flatten: true`, fully-qualified keys) in [RECIPES.md §4](RECIPES.md#4-sample-taskfileyml).
- **Naming:** `module[:submodule...]:verb[:target|mode]` (`proto:gen`, `docker:up:dev`, never `generate-proto` or `docker:dev:up`). Full grammar, canonical vocabulary, include rules, and Go library task set live in [TASKFILE.md](TASKFILE.md).
- **Alternative: `just` (`justfile`)** - terse shell-like recipes (`set windows-shell`, `set dotenv-load`); no incremental builds or `--watch`.

## 5. Pre-commit hooks - minimal, opt-in

Catch only fast, high-signal risks (trailing whitespace excluding `*.md`, EOF newline, large files, merge conflicts, YAML/JSON syntax, `gitleaks`). Never run language linters/formatters in commit hooks (those run in editor-on-save and CI). Template in [RECIPES.md §5](RECIPES.md#5-pre-commit-configyaml---minimal-set). Install with `pre-commit install`; run manually via `pre-commit run --all-files`.

## 6. Environment variables

- **Non-secret config:** committed `.env` (safe defaults) + git-ignored `.env.local` (overrides), loaded via Task `dotenv: ['.env.local', '.env']` (first wins). Shape in [RECIPES.md §6](RECIPES.md#6-env-and-envlocal-shape).
- **Real secrets:** external secret manager (1Password CLI `op run`, `doppler`, cloud KMS/Secrets Manager, or `$SECRETS_DIR` per `secrets-architect`). Never commit secrets in `.env`.
- Skip `direnv` unless directory-enter auto-activation is required.

## 7. Dependency updates and scanning

- **Updates - Renovate (default)** or Dependabot (tiny single-language repos): group minor+patch into one weekly PR, land security alerts immediately, keep major bumps separate/labeled/manual. Template in [RECIPES.md §7](RECIPES.md#7-renovatejson).
- **Scanners (mandatory in CI, daily + pre-release):** wire `scan:deps` (`osv-scanner` across every lockfile, needs network), `scan:fs` (`trivy`), plus language depth (`govulncheck`, `uv audit --frozen`/`pip-audit`, `pnpm audit`). Full matrix in [RECIPES.md §7](RECIPES.md#7-dependency-scanner-matrix). Container image scanning (`trivy image`) belongs in `docker-architect`.

## 8. CI - GitHub Actions (default), `act` for local runs

Default to GitHub Actions under `.github/workflows/`. When hosted billing is blocked or a repo opts out, run the *same* workflow file locally with [`act`](https://github.com/nektos/act) instead of forking shell scripts.

Canonical `act` configuration, flags (`--action-offline-mode`, `--pull=false`, `--secret-file`, `--artifact-server-path`, `--env-file /dev/null`), cache/concurrency notes, and `.actrc` live in [ci-cd-architect §12](../../infra/ci-cd-architect/SKILL.md#12-running-ci-locally-cost-control) and [ci-cd-architect RECIPES §12](../../infra/ci-cd-architect/RECIPES.md#12-local-ci-with-act). For publishing workflows, clone the exact tag into a clean temp dir instead of running `act` in the working tree ([RECIPES.md §8](RECIPES.md#8-local-ci-with-act)).

## 9. Agent instructions - `AGENTS.md` (source), `CLAUDE.md` (thin)

- **`AGENTS.md` is the single tool-neutral source** at the repo root (aim under ~150 lines). **`CLAUDE.md` stays thin:** `@AGENTS.md` plus Claude-only lines. Never duplicate content between them.
- Use nested `AGENTS.md` only when a subdirectory has distinct commands/rules. Put generated blocks (e.g. `rsk` skill imports) in separate files or delimited sections; never hand-edit them.
- Commit `opencode.json` / `.mcp.json` without machine-local paths or secrets (reference env vars).
- Required section order (purpose, `Commands` with `scan:` cadence and test-tier map, `Layout`, non-obvious conventions, `Boundaries`, `docs/` pointers) in [RECIPES.md §9](RECIPES.md#9-agentsmd-outline).

## 10. Language linters - one per language, modernise rules on

Commit the root linter config for every language in the repo, run it in `task lint` and CI, and enable its modernise rules (`golangci-lint` v2 `modernize` + `go fix -diff`, `ruff` `UP`/`FURB`, Biome recommended, bare Stylelint for custom CSS naming, `clippy -D warnings`, Roslyn `AnalysisLevel: latest`). `lint` is not `typecheck` (`tsc --noEmit`). Pair with a coverage-floor gate (`task coverage`) when enforced and avoid lowering correctness rules to `warn`.

Full per-language table, rules, templates, and native-rewrite parity table (`Biome`, `oxlint`, `uv`, `prek`, `ripgrep`/`fd`/`sd`, `ast-grep`, `rumdl`, `ty`/`pyrefly`) live in [LINTERS.md](LINTERS.md).

## 11. When to skip the whole thing

Default to less; add tools only when friction is real:

- **Solo throwaway:** `.editorconfig` + `.gitignore`.
- **Docs-only:** `.editorconfig`, `.gitignore`, optional whitespace pre-commit.
- **Single-language / single-service:** native tooling (+ `mise`/`proto` if >1 dev, + Renovate for libs).
- **Multi-language monorepo / multi-service stack:** full stack (`.editorconfig`, `.gitignore`, `mise.toml`, `Taskfile.yml`, `.pre-commit-config.yaml`, `renovate.json`, `docker-compose.yaml`, `AGENTS.md`).
