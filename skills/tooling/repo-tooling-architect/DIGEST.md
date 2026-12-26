# Repo Tooling Architect (digest)

Repo-root tooling: `.editorconfig`, `.gitignore`, agent ignore files, pins, task runner, pre-commit, env files, Renovate, scanners, `AGENTS.md`.

## Always-on rules
- Add a tool only when it pays back day one and no language-native option covers it. Prefer native rewrites (Biome, ruff, uv, prek, rg/fd/sd) only with rule parity.
- Always include `.editorconfig` and a trimmed language `.gitignore`. Put local exclusions in `.git/info/exclude` or `~/.gitignore_global`.
- Add curated agent ignore files (`.geminiignore`, `.ignore`, Claude `permissions.deny` `Read(...)`) for lockfiles/caches/vendor/builds while keeping manifests readable.
- Pin tools in `mise.toml` (`.prototools` alternative); CI installs the same pins. Scripts/tests use declared packages, not unpinned host binaries.
- Task runner only when multi-language/multi-service/multi-step (`Taskfile.yml` default, `justfile` alternative, one per repo). Grammar: `module[:sub]:verb[:target|mode]`; flat until 5+ tasks.
- One modernise linter per language at the root (`golangci-lint` `modernize` + `go fix -diff`, ruff `UP`/`FURB`, Biome/oxlint); `tsc --noEmit` is `typecheck`. For custom CSS class naming, pair Biome (`css.parser.tailwindDirectives: true`) with bare Stylelint (`selector-class-pattern` BEM + `is-*`/`has-*`, `keyframes-name-pattern`, `custom-property-pattern`, `selector-max-id: 0`) as `lint:css` inside `lint`. Add coverage-floor gates (`task coverage`) and, in multi-repo orgs, an internal module-path allowlist gate.
- Daily + pre-release dependency scanning in CI: `scan:deps` (osv-scanner) across lockfiles, trivy fs/secrets, govulncheck (>=1.10), uv/pip-audit, pnpm audit.
- Minimal pre-commit (whitespace, EOF, large files, conflicts, YAML/JSON, gitleaks); language linters run in editor/CI.
- Non-secret `.env` (committed) + `.env.local` (ignored, via Task `dotenv:`); real secrets in an external manager. Renovate groups minor/patch weekly, security immediate, major labeled/manual.
- CI defaults to GitHub Actions; optional `act` via `ci:local` (gitignored `.secrets`).
- `AGENTS.md` is the single source (~150 lines) listing `scan:` cadence, test-tier map, and extra commands; `CLAUDE.md` stays thin (`@AGENTS.md` + Claude-only notes).

## Hard constraints
- Never copy full unused `.gitignore` templates, commit secrets in `.env`, or run language linters in commit hooks.
- Never duplicate `AGENTS.md` and `CLAUDE.md`, hand-edit generated blocks, or mix `Taskfile.yml` and `justfile`.
- Never auto-merge major bumps, fork pipeline shell scripts instead of `act`, or publish from `act` in the working checkout (clone the tag).

Invoke the full skill when: scaffolding/auditing repo tooling, pins, tasks, hooks, env, Renovate, scanners, `AGENTS.md`, or Taskfile naming.

Full guide: invoke the repo-tooling-architect skill.
