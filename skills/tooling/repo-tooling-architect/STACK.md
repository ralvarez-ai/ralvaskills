# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| mise | 2026.5 | **Default** tool / runtime version manager (`mise.toml`) |
| proto | 0.57 | **Alternative** tool version manager (`.prototools`) - strict scope, cleaner separation |
| Task | 3.51 | **Default** task runner (`Taskfile.yml`) + dotenv loader |
| just | 1.51 | **Alternative** task runner (`justfile`) - Makefile-style brevity |
| pre-commit | 4.6 | Pre-commit hook framework - minimal hook set only |
| gitleaks | 8.30 | Secret detection (called by pre-commit) |
| trivy | 0.70 | Filesystem and image scanning: vulnerabilities, secrets, misconfiguration (`scan:fs`, `scan:secrets`, `scan:config`) |
| osv-scanner | 2.8 | Cross-ecosystem lockfile vulnerability scan - every manifest ecosystem in one pass, with fix versions (`scan:deps`); Go findings drop unreachable code |
| govulncheck | 1.10 | Go dependency vulnerabilities, reachable-only (`scan:go`); older releases pull an `x/tools` SSA builder that panics on Go 1.27 syntax |
| Renovate | 43.x | **Default** dependency updater (`renovate.json`) |
| Dependabot | (GitHub-native) | Acceptable alternative for tiny single-language repos |
| Stylelint | 18.x | Optional bare CSS naming linter alongside Biome (`selector-class-pattern`, `keyframes-name-pattern`, `custom-property-pattern`, `selector-max-id: 0`) |
| act | 0.2 | Local GitHub Actions runner - free alternative when Actions billing is a blocker |

## Notes

- **Tool version manager:** `mise` is the default for broader adoption, `winget`/`brew`/`scoop` packaging, and asdf-legacy plugin compatibility. `proto` is the alternative when strict separation of concerns matters (Task owns env + scripts; tool manager only pins binaries).
- **Task runner:** `Task` is the default for native cross-platform support (built-in POSIX sh on Windows), incremental builds via `sources:`/`generates:`, and `--watch` mode. `just` is the alternative when Makefile-style recipe brevity is preferred. The canonical task naming grammar, verb/module vocabulary, aggregate rule, include rules and the standard Go-library task set live in [TASKFILE.md](TASKFILE.md).
- **Env loading:** delegated to `Task`'s `dotenv:` for non-secrets; external secret manager (1Password CLI / doppler / cloud) for real secrets. **No `direnv`** in either default or alternative stack.
- **Pre-commit hooks: minimal only.** Trailing whitespace, EOF fixer, large-files-check, merge-conflict, YAML / JSON validation, gitleaks. Language linters stay in editor (on save) and CI.
- **Dependency vulnerability scanners:** osv-scanner pins in `mise.toml` (`osv-scanner = "2.8"`) for the cross-ecosystem lockfile sweep (`scan:deps`); govulncheck pins for Go reachability (`"go:golang.org/x/vuln/cmd/govulncheck"`); Python uses `uv audit --frozen` for uv-managed repos (else `pip-audit` via `uv tool install pip-audit` or `osv-scanner`), and Node uses the `pnpm audit` built into pnpm - neither needs a repo pin.
- **Both `mise` and `proto` are committed:** the pinning file is the source of truth. CI uses the same tool, the same versions.
- **`.editorconfig` and `.gitignore`** are always included; no version to pin.
- **`act` is opt-in, not default:** GitHub Actions stays the default CI target. `act` only enters the stack when Actions billing specifically becomes a blocker - see §8.
- **A Docker-push job under `act`, against a registry on the same machine, needs two extra fixes** beyond the base act setup: a `REGISTRY_HOST` variable to bypass any tunnel in front of the registry for local runs, and `driver-opts: network=host` on `docker/setup-buildx-action` - see §8's numbered gotchas. Confirmed by an actual end-to-end local publish, not written speculatively.

_Last reviewed: 2026-12-18_
_Skill version at last review: 1.13.0_
