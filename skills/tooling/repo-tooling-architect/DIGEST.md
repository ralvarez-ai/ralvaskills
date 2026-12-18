# Repo Tooling Architect (digest)

Repo-root tooling: `.editorconfig`, `.gitignore`, version pins, task runner, minimal pre-commit, env files, Renovate, agent instructions.

## Always-on rules
- Add a tool only when it pays back on day one and no language-native option covers it; when in doubt, skip.
- Always include `.editorconfig` and `.gitignore`; trim `.gitignore` per language from github/gitignore. Local-only exclusions go in `.git/info/exclude` or `~/.gitignore_global`.
- Add curated agent ignore files for committed noise (lockfiles, vendor, caches, build outputs) while keeping manifests readable: `.geminiignore` (Gemini CLI / Antigravity), `.ignore` (OpenCode, alongside `.gitignore`), and `permissions.deny` `Read(...)` rules (Claude Code has no `.claudeignore`).
- Pin tools in one committed file, `mise.toml` by default (`.prototools` alternative); CI installs the same versions.
- Asset/validation scripts and tests use declared project packages (`sharp`, `resvg`, `archiver`, `libxml2-wasm`) instead of unpinned host binaries (`magick`, `zip`, `xmllint`), and never silently skip checks when a library validator exists.
- Skip a task runner for single-language projects; add one for multi-language, multi-service or many multi-step commands. Task (`Taskfile.yml`) is the default, just (`justfile`) the alternative, one per repo.
- Task names: `module[:submodule...]:verb[:target|mode]`, verb after the module, env and service as targets, unprefixed only for repo-wide entry points (grammar in `TASKFILE.md`). Stay flat until a module has 5+ tasks.
- One modernise linter per language, committed at the root and run by `lint` and CI: golangci-lint with `modernize` plus `go fix -diff`, ruff with `UP`/`FURB`, Biome or oxlint for TS/JS. `tsc --noEmit` is `typecheck`, never `lint`.
- Cross-ecosystem dependency scanning, wired into CI and on a schedule that fires at least daily and before every release: `scan:deps` (osv-scanner) sweeps every lockfile in all ecosystems with fix-version guidance and gates on findings; trivy fs for breadth and secrets, govulncheck for Go reachability (pin >= 1.10), uv audit or pip-audit for Python, pnpm audit for Node. A repo with dependency manifests and no scanner is a gap.
- Prefer the native rewrite when it has rule parity: Biome over ESLint + Prettier, ruff over black/isort/flake8, uv over pip/poetry/tox, prek over pre-commit, ripgrep/fd/sd over grep/find/sed. A faster tool that misses a rule is a downgrade.
- Pre-commit stays minimal: whitespace, EOF, large files, merge conflicts, YAML/JSON, gitleaks; language linters run in the editor and CI.
- Non-secret config: committed `.env` plus ignored `.env.local`, loaded by Task `dotenv:`. Real secrets come from an external manager. `.gitignore` includes `.env.local`; audit every `.env*` pattern. No `direnv` unless you need auto-activation on `cd`.
- Renovate by default: minor and patch grouped weekly, security immediate, major bumps labeled and never auto-merged; Dependabot suits tiny single-language repos.
- CI defaults to GitHub Actions; `act` is an opt-in local runner wired as one `ci:local` task with a gitignored `.secrets`.
- `AGENTS.md` is the single source; `CLAUDE.md` stays thin (`@AGENTS.md` plus Claude-only lines); a nested `AGENTS.md` only when that package has its own commands. It lists the `scan:` family and its cadence (before release, at least daily), maps each test tier to its task, and carries the repo's own extra commands typed by hand. Aim under ~150 lines.

## Hard constraints
- Never copy a whole `.gitignore` default for languages you don't use.
- Never put or commit real secrets in `.env`; never run language linters or formatters in commit hooks.
- Never duplicate `AGENTS.md` and `CLAUDE.md`; generated blocks are never hand-edited.
- Don't mix `Taskfile.yml` and `justfile`, task orderings in one namespace, or flattened and namespaced includes for one domain.
- Major dependency bumps are never auto-merged.
- Don't reimplement the pipeline as shell scripts; run the real workflow file with `act`.
- Never publish from an `act` run in the working checkout: a release task clones the tag and runs `act --bind` from the clone.

Invoke the full skill when: scaffolding or auditing a repo's tooling layer, choosing pins, task runner, hooks, env files, Renovate or dependency scanners, writing `AGENTS.md`/`CLAUDE.md`, or naming Taskfile tasks.

Full guide: invoke the repo-tooling-architect skill.
