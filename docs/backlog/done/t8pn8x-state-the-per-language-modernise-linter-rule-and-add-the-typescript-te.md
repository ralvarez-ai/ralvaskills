---
title: 'State the per-language modernise-linter rule and add the TypeScript template'
priority: p2
section: ralvaskills
topics:
    - lint
    - skills
    - policy
---
The language skills already carry the right modernise settings — `go-architect/assets/golangci.yml` enables `modernize`, and `python-architect/assets/ruff.toml` selects `UP` and `FURB` — but the repository-tooling reference never states the cross-language rule, and it has no TypeScript/JavaScript linter guidance at all. Its canonical task set is Go-only (`lint` = `golangci-lint run ./...`, `modernize` = `go fix ./...`).

A 2026-12-10 scan of the active estate found 29 repositories missing the modernise linter for a primary language: 5 Go repos run golangci-lint without `modernize` and 6 have no config, 9 Python repos have no ruff or a ruff without `UP`, and 12 TS/JS repos have only `tsc` (or call `tsc` "lint"). The per-repo backlog items are filed in each repository.

Proposed change in this repository:
1. `skills/tooling/repo-tooling-architect/SKILL.md`: add a short "Language linters" section with the rule and a table:
   - Go: golangci-lint v2 with `modernize` enabled, plus `go fix -diff ./...` as the toolchain gate.
   - Python: ruff with `UP` and `FURB`, plus `ruff format --check`.
   - TS/JS: Biome (preferred) or oxlint when a repo already uses it; never `tsc --noEmit` as the only lint; `tsc` stays the type check.
   - Rust: clippy; C#: Roslyn analyzers with `AnalysisLevel`/`EnforceCodeStyleInBuild`.
   State that `lint` in CI and the task runner must run the modernise rules, and that a repo with no config is a gap, not a default.
2. `skills/tooling/repo-tooling-architect/TASKFILE.md`: add the non-Go verbs (`lint:python`, `lint:web`, `lint:fix`, `fix:check`) and note the Go `modernize` target is `go fix`, not a golangci-lint-only pass.
3. Add a `assets/biome.json` template (the one used by the estate: recommended preset, 2-space/120 columns, organize-imports assist) and link the existing Go/Python assets instead of duplicating their rule lists.
4. Optionally add a one-line check to the skill's scaffold guidance: a new repo is not done until `task lint` fails when the language's modernise linter is absent.

Done when: the reference names the per-language modernise linter, the TS/JS choice, and the task names; the Biome template exists; and a reader can tell from the skill alone that `tsc` alone is not lint.

Update 2026-12-10: implemented. `repo-tooling-architect` 1.9.0 adds §10 (language linters), §4.1 (polyglot task set) and `assets/biome.json`, and its digest carries the rule. The 29 per-repository items were acted on in their repositories; the ones still open are the exceptions named in each item (for example `m2p`, which does not build against `chromedp v0.21.0`).

Outcome (2026-12-14): verified on `main`: `da90dd1` landed §10, §4.1, `assets/biome.json`, `DIGEST.md`, and `CHANGELOG.md`, and `repo-tooling-architect@v1.9.0` (and `v1.10.0`) are published in `registry/index.json`.
