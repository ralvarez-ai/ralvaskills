# Repo Tooling Recipes

Config samples and reference tables moved out of [SKILL.md](SKILL.md); section numbers match it.

## §1 `.editorconfig`

```ini
# .editorconfig
root = true

[*]
indent_style = space
indent_size = 4
end_of_line = lf
charset = utf-8
trim_trailing_whitespace = true
insert_final_newline = true

[*.{go,Makefile}]
indent_style = tab

[*.{yml,yaml,json,ts,tsx,js,jsx,mjs,cjs,css,html}]
indent_size = 2

[*.md]
trim_trailing_whitespace = false  # Markdown uses trailing spaces for hard breaks
```

## §3 `mise.toml`

```toml
# mise.toml
[tools]
go = "1.27"
python = "3.14"
node = "22"
task = "3.51"
golangci-lint = "2.12"
buf = "1.69"
trivy = "0.70"
osv-scanner = "2.8"
"go:golang.org/x/vuln/cmd/govulncheck" = "1.10.0"
```

```bash
mise install                     # installs everything pinned
```

Shell activation required: `eval "$(mise activate bash)"` (or zsh/fish/pwsh equivalent).

## §4 Sample `Taskfile.yml`

```yaml
# Taskfile.yml
version: '3'

# First file wins in Task (godotenv.Load), so .env.local must precede .env.
dotenv: ['.env.local', '.env']

tasks:
  default:
    desc: List all tasks
    cmds:
      - task --list

  proto:gen:
    desc: Regenerate Go code from .proto files
    sources:
      - 'proto/**/*.proto'
    generates:
      - 'internal/**/*.pb.go'
    cmds:
      - buf generate

  test:unit:
    desc: Run unit tests
    cmds:
      - go test ./...

  test:race:
    desc: Run all tests with race detector
    cmds:
      - go test -race ./...

  docker:up:
    desc: Start dev stack (DB + app)
    cmds:
      - docker compose up -d

  docker:down:
    desc: Stop dev stack
    cmds:
      - docker compose down
```

## §4 `includes:` example

```yaml
# Taskfile.yml
includes:
  docker:
    taskfile: ./Taskfile.docker.yml
    flatten: true
  proto:
    taskfile: ./Taskfile.proto.yml
    flatten: true
```

```yaml
# Taskfile.docker.yml
version: '3'
tasks:
  docker:up:
    desc: Start dev stack (DB + app)
    cmds:
      - docker compose up -d
  docker:down:
    desc: Stop dev stack
    cmds:
      - docker compose down
```

## §5 `.pre-commit-config.yaml` - minimal set

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: trailing-whitespace
        exclude: '\.md$'             # markdown uses trailing space for hard breaks
      - id: end-of-file-fixer
      - id: check-added-large-files
        args: ['--maxkb=500']
      - id: check-merge-conflict
      - id: check-yaml
      - id: check-json

  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.30.1
    hooks:
      - id: gitleaks                 # secret detection
```

## §6 `.env` and `.env.local` shape

```
# .env - committed, safe defaults
LOG_LEVEL=info
APP_PORT=8080
DB_HOST=localhost
DB_PORT=5432
DB_NAME=myapp_dev
```

```
# .env.local - git-ignored, per-developer overrides + dev secrets
LOG_LEVEL=debug
DB_PASSWORD=dev-only-not-a-real-secret
```

Audit any `.env*` gitignore pattern: only ignore variants that hold secrets; commit safe defaults.

## §7 `renovate.json`

```json
{
  "$schema": "https://docs.renovatebot.com/renovate-schema.json",
  "extends": ["config:recommended"],
  "schedule": ["before 6am on Monday"],
  "packageRules": [
    {
      "matchUpdateTypes": ["minor", "patch"],
      "groupName": "minor + patch updates"
    },
    {
      "matchPackageNames": ["go", "python", "node"],
      "matchUpdateTypes": ["major"],
      "automerge": false,
      "labels": ["language-bump"]
    }
  ],
  "vulnerabilityAlerts": {
    "enabled": true,
    "labels": ["security"]
  }
}
```

## §7 Dependency scanner matrix

| Ecosystem | Scanner | What it adds |
|---|---|---|
| any (every lockfile, all ecosystems) | `scan:deps` (osv-scanner) | breadth: one pass over Go, Python, Node and the rest against the OSV database, with fix-version guidance; Go findings drop code the call analysis marks unreachable |
| any (manifests + lockfiles) | `scan:fs` (trivy) | breadth against the Trivy database |
| Go | `scan:go` (govulncheck) | depth: reports only vulnerabilities reachable from called code |
| Python | `scan:python` (`uv audit --frozen` for uv-managed repos, else `pip-audit` or `osv-scanner`) | lockfile audit incl. transitive pins |
| Node | `scan:web` (`pnpm audit`) | registry advisories at a severity threshold |

`scan:deps` needs network (the OSV database), so run it in CI and on a schedule, not in an offline gate. Container images get `trivy image` in the build pipeline (`docker-architect`); `syft` + `grype` enter later only when an SBOM or second opinion is required.

## §8 Local CI with `act`

Canonical `act` flags (`--action-offline-mode`, `--pull=false`, `--secret-file`, `--artifact-server-path`, `--env-file /dev/null`, `.actrc`, and cache/concurrency notes) live in [ci-cd-architect §12](../../infra/ci-cd-architect/SKILL.md#12-running-ci-locally-cost-control) and [ci-cd-architect RECIPES §12](../../infra/ci-cd-architect/RECIPES.md#12-local-ci-with-act).

**Repo-tooling release gotcha:** `act` runs against the working tree, not a git tag. For publishing workflows, clone the exact tag into a fresh `mktemp -d` directory (`git clone -q --branch "$TAG" "$ROOT_DIR" "$run_dir/clone"`), keep `.secrets` (copied with `install -m 600`) and the synthesized event JSON outside the clone, pass `-W <workflow>`, and clean up with `trap 'rm -rf "$run_dir"' EXIT`. Use a full clone (not a `git worktree` or shallow clone), avoid piping exit codes through `tee | tail`, and test dry-runs with `-n`.

## §9 `AGENTS.md` outline

What belongs, in this order (aim under ~150 lines):

1. One-paragraph purpose of the repo.
2. **Commands** - build, test, lint, run using §4 task names; list the `scan:` family + cadence (daily and pre-release), test-tier map (`test-designer`), and real deploy/codegen/DB/fixture commands.
3. **Layout** - top-level directories and what each owns.
4. **Conventions that are non-obvious** - what a good engineer would still get wrong.
5. **Boundaries** - always (run `scan:` before publishing) / ask first / never (publishing, migrations, secrets, generated files).
6. **Pointers** to `docs/` (ADRs, backlog) instead of copying them (`docs-architect`).

What does not belong: anything derivable from the code or `git log`, tutorials, full API docs, secrets, or private details of other projects.
