# Taskfile Reference

Companion to [SKILL.md](SKILL.md) §4. This pins the naming grammar, the canonical
verb and module vocabulary, the aggregate/atomic rule, include rules, and the
standard Go-library task set. Read it before adding or renaming a task.

## 1. Naming grammar

A task name is `segment(:segment)*`. The first segment picks one of **two
namespace families**, and a namespace belongs to exactly one:

| Family | Grammar | Examples |
|---|---|---|
| **Domain** - a module owns the tasks | `module[:submodule…]:verb[:target\|mode]` | `git:update:recursive`, `docker:up:dev`, `codesys:templates:check:exec` |
| **Action** - one action spans modules | `verb[:target[:mode]]` | `test:backend`, `lint:python`, `scan:fs`, `clean:docker` |

Rules:

- The **verb sits immediately after the module path**, before any target or mode.
  `docker:up:dev`, never `docker:dev:up`. `docker:build:codesys`, never
  `docker:codesys:build`.
- **Environment and service are targets, not submodules.** `dev`, `prod`, `db`,
  `openplc` follow the verb: `docker:up:dev`, `docker:up:db`.
- A **true submodule** is part of the domain hierarchy and precedes the verb:
  `codesys:templates:check`, `chaos:firecracker:node:netem:apply`,
  `terraform:do:apply`, `security:certs:sync`.
- **Never mix orderings inside one namespace.**
- **Unprefixed names are reserved for repo-wide entry points** that belong to no
  module: `default`, `build`, `test`, `lint`, `fmt`, `check`, `tidy`, `tag`,
  `clean`.

`task --list` sorts alphabetically, so this grammar keeps every task for a module
adjacent to its siblings and reads as a namespace even before the file is split.

## 2. Canonical verb vocabulary

One word per concept. Do not invent a synonym for a concept that already has one.

| Concept | Canonical | Rejected |
|---|---|---|
| Generate code | `gen` | `generate`, `codegen` |
| Test coverage | `coverage` | `cover` |
| `go mod tidy` | `tidy` | `mod:tidy`, `go:tidy`, `dev:tidy` |
| Format | `fmt` (`fmt:check`, `fmt:fix`) | `format:check`, `format:fix` |
| Pre-commit gate | `check` | `quality` |
| Style: one-line bodies | `oneliners` | `oneline` |
| Clean built binaries | `binaries` | `binary` |
| Dependency check | `deps:check` | bare `deps` |
| Submodule at pins | `git:init` | `git:init:submodules` |
| Submodule at remote | `git:update` / `git:update:recursive` | `submodules:update` |
| Local CI via act | `ci:local` | - |
| CI gate aggregate | `ci` | - |

## 3. Canonical module vocabulary

| Domain | Canonical namespace | Rejected |
|---|---|---|
| Containers | `docker` | `compose` |
| Submodules | `git` | `submodules` |
| Protobuf | `proto` | - |
| OpenAPI | `openapi` | `api` (for spec codegen) |
| sqlc | `sqlc` | `db:sqlc`, `db:gen` |
| Goose migrations | `migrate` | `db:migrate` |
| Database lifecycle | `db` (backup/up/down/status/reset) | - |
| Web app | `web` | `frontend`, `ui` |
| API service | `backend` | `be` |
| Docs | `docs` | - |
| Benchmarks | `bench` | - |
| Struct alignment | `align` | - |
| Security scan | `scan` | - |

Include keys use the **full** module name (`backend`, not `be`).

## 4. Canonical Go-library task set

Every Go library carries this standard task set (this table is the source of truth):

| Task | Runs |
|---|---|
| `default` | `task --list` |
| `build` | `go build ./...` |
| `test` | `go test -race -count=1 ./...` |
| `test:short` | `go test -short -count=1 ./...` |
| `tidy` | `go mod tidy` + `go mod verify` |
| `fmt` | `goimports -w -local {{.MODULE}} .` + `go fmt ./...` |
| `fmt:check` | non-mutating format check (`test -z "$(goimports -l -local {{.MODULE}} .)"` + `test -z "$(gofmt -l .)"`) |
| `lint` | `golangci-lint run ./...` |
| `lint:fix` | `golangci-lint run --fix ./...` |
| `lint:doccheck` | `golangci-lint run -c .golangci.doccheck.yml ./...` |
| `modernize` | `go fix ./...` |
| `align:check` | `betteralign ./...` |
| `align:fix` | `betteralign -apply ./...` |
| `scan` | delegates to `scan:fs` + `scan:secrets` |
| `scan:fs` | `trivy fs --scanners vuln .` |
| `scan:secrets` | `trivy fs --scanners secret .` |
| `scan:config` | `trivy config .` (IaC and Dockerfile misconfiguration) |
| `scan:deps` | `osv-scanner scan source -r .` (every lockfile, all ecosystems; needs network, so it stays out of an offline gate) |
| `scan:go` | `govulncheck ./...` per module (mise pin >= 1.10; older releases pull an `x/tools` SSA builder that panics on Go 1.27 syntax) |
| `deps:check` | `go mod download` from an empty module cache |
| `tag` | validate semver, `git tag`, `git push origin` |
| `check` | `fmt:check` → `align:check` → `lint` → `test` → `scan` (non-mutating gate; never runs `fmt` or `align:fix`) |

A library that adds a module (e.g. `sqlc:*` in a data layer) keeps the base set
intact and adds the module on top.

## 4.1 Canonical polyglot task set

A repository with Python or TypeScript keeps the same names and adds the language after the verb. `lint` always means the linter, never the type checker.

| Task | Runs |
|---|---|
| `lint` | the repository's primary language linter (or delegates to `lint:go`, `lint:python`, `lint:web`) |
| `lint:python` | `ruff check .` and `ruff format --check .` |
| `lint:web` | `biome check .` (or `oxlint` where the repository already uses it) |
| `typecheck` | `tsc --noEmit` (TypeScript) or the language's type checker |
| `lint:fix` | the linter's fixer (`ruff check --fix`, `biome check --write`, `golangci-lint run --fix`) |
| `fix:check` | `go fix -diff ./...` in every Go module |
| `modernize` | `go fix ./...` |
| `scan:python` | `uv audit --frozen` (uv-managed repos), else `pip-audit` or `osv-scanner` against the lockfile |
| `scan:web` | `pnpm audit --audit-level high` (`npm audit` without pnpm) |

`check` keeps its meaning: the non-mutating aggregate that runs format/alignment checks (`fmt:check`, `align:check`), the linter (`lint`), the type checker (`typecheck`, if any), the tests (`test`), and the scans (`scan`) this repository has adopted. Never put mutating fixers (`fmt`, `align:fix`, `lint:fix`) inside `check` or CI - they rewrite files on ephemeral runners and exit 0 instead of failing unformatted code.

The `scan:` family is where those adopted scans live: the trivy modes match manifests, lockfiles and config against advisory databases, and the ecosystem tasks add depth - `scan:deps` (osv-scanner) sweeps every lockfile in all ecosystems with fix-version guidance, `scan:go` reports only reachable Go vulnerabilities, `scan:python` audits Python lockfiles, `scan:web` checks the Node registry. They need network and a database, so wire them into CI and a scheduled scan rather than the default `scan` aggregate; the inner loop stays fast.

## 5. Aggregate vs atomic

- An **aggregate** keeps the bare namespace name and only delegates:
  `scan` = `scan:fs` + `scan:secrets`.
- An aggregate must **never add behaviour its subtasks lack**. `check` must run
  the same non-mutating set everywhere (`fmt:check` → `align:check` → `lint` →
  `test` → `scan`, plus `typecheck` when present); a repo that silently drops a
  step from `check` - or puts mutating fixers (`fmt`, `align:fix`) in it - is a
  bug, not a local choice.
- Prefer atomic subtasks plus one aggregate over one monolithic task: it keeps
  the CI step and the local step identical.

## 6. Includes and nesting

- **Stay flat** until a module earns its own file (5+ tasks, or config distinct
  enough to warrant separation). Splitting a two-task module is ceremony the flat
  `module:verb` key already avoids.
- **Include keys are full module names** - `backend`/`web`, not `be`/`fe`.
- **Prefer `flatten: true`** for domain files so each key carries its own
  namespace. When flattened, the sub-Taskfile must use fully-qualified keys
  (`hailo:lint`, not `lint`), so include order can never decide a winner.
- **Never mix** flattened and namespaced includes for the same domain in one repo.
- **Alternate filenames:** `Taskfile.local.yml` (git-ignored) for machine-local
  overrides, with a committed `Taskfile.local.yml.example`; include it with
  `optional: true`. Generated-repo templates use `Taskfile.yml.tmpl`.
- A sub-Taskfile in a nested directory that is invoked directly (not included)
  must still use the same grammar.

## 7. Cross-platform, vars, env, deprecation

- **Cross-platform:** use `platforms:` for OS-specific commands, `{{.EXE}}` for
  binary suffixes. On Windows, scripts run under Git Bash, never the WSL
  `bash.exe` launcher (the WSL launcher resolves a different `$HOME`, so SSH
  aliases and `.local` mDNS break). Never assume a POSIX-only shell.
- **Vars:** shared vars live at the root. A var a caller may override is written
  as its own default (`VAR: '{{.VAR | default "…"}}'`) so a CLI `VAR=x` still
  wins over an included file's global.
- **Env:** `dotenv:` only at the root - Task forbids it in included files (list `dotenv: ['.env.local', '.env']` because Task uses first-file-wins). `.env`
  is committed (safe defaults); `.env.local` is git-ignored. Real secrets never
  enter either; they come from the external secret manager (§6 of SKILL.md).
- **Helpers:** mark with `internal: true` and prefix `_` (e.g. `_dev:parallel`).
- **Renames:** keep the old name as an alias for one cycle with
  `desc: "Deprecated - use <new>"`, then delete it in the next sweep.

## 8. Anti-patterns

| Anti-pattern | Fix |
|---|---|
| `git:init:submodules` alongside `git:init` | one name: `git:init` |
| `submodules:update` | `git:update` |
| `docker:dev:up` (env before verb) | `docker:up:dev` |
| `docker:up:db` / `docker:db:up` mixed | `docker:up:db` |
| `proto:generate` next to `proto:gen` | `gen` everywhere |
| `test:cover` next to `test:coverage` | `coverage` everywhere |
| `lint:oneline` next to `lint:oneliners` | `oneliners` everywhere |
| `clean:binary` next to `clean:binaries` | `binaries` everywhere |
| `mod:tidy` / `go:tidy` / `dev:tidy` | `tidy` |
| `quality` for the pre-commit gate | `check` |
| `format:fix` next to `fmt:fix` | `fmt:fix` |
| `ui:*` / `frontend:*` for the web app | `web:*` |
| `be`/`fe` include keys | `backend`/`web` |
| `db:sqlc` / `db:gen` | `sqlc:gen` |
| `check` that omits `scan` or `test` | one non-mutating `check` definition everywhere |
| `fmt` / `align:fix` inside `check` or CI | `fmt:check` / `align:check` in `check`; keep mutating fixers separate |
| bare `deps` | `deps:check` |

---

_Last reviewed: 2026-11-29_
_Skill version at last review: 1.8.0_
