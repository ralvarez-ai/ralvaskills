# Language Linters and Native Alternatives

Extracted from [SKILL.md §10](SKILL.md#10-language-linters---one-per-language-modernise-rules-on). Pin chosen tools in `mise.toml` (see [STACK.md](STACK.md)).

## 1. Minimum modernise linter set per language

Every repository that ships code in a language commits that language's linter configuration at the root, runs it from the task runner's `lint`, and runs it in CI. A missing configuration is a gap, not a default.

| Language | Linter | Minimum rule set | Fixer |
|---|---|---|---|
| Go | golangci-lint v2 | `modernize` enabled, plus `go fix -diff ./...` as the toolchain gate | `go fix`, `golangci-lint run --fix` |
| Python | ruff | `F`, `E9`, `I`, `UP`, `FURB` at minimum; widen with `python-architect/assets/ruff.toml` | `ruff check --fix`, `ruff format` |
| TS/JS | Biome (preferred) or oxlint when the repository already uses it | `linter.rules.preset: recommended`; add `css.parser.tailwindDirectives: true` and `*.mjs` when CSS is formatted by Biome | `biome check --write` |
| CSS naming | bare Stylelint alongside Biome (only when custom CSS classes are authored) | `selector-class-pattern` (BEM + `is-*`/`has-*`/`sr-only`, blocking legacy single-letter prefixes), namespaced `keyframes-name-pattern`, lowercase kebab `custom-property-pattern`, `selector-max-id: 0` (no `stylelint-config-standard`, Biome stays sole formatter) | manual rename |
| Rust | clippy | `-D warnings` in CI | `cargo clippy --fix` |
| C# | Roslyn analyzers | `AnalysisLevel: latest`, `EnforceCodeStyleInBuild`, warnings as errors | `dotnet format` |

Rules:

- `lint` is the linter, not the type checker. `tsc --noEmit` is `typecheck`; a `lint` script that runs `tsc` is a gap.
- A configuration that enables the linter but not its modernise rules is still a gap: golangci-lint without `modernize`, ruff without `UP`/`FURB`.
- Keep one configuration at the repository root; multi-module Go repositories loop the modules in `lint` and `fix:check`.
- Pair `lint` with an explicit **coverage-floor gate** (`task coverage`) in CI when a target threshold is enforced, and in multi-repo orgs consider a lightweight **module-path allowlist check** (failing CI on retired or unknown internal package imports across source and manifests).
- Do not lower a real correctness rule to `warn` to make a legacy tree pass. Warnings are for rules the codebase has not adopted yet, and each one has a follow-up; errors stay errors.
- Templates: [`go-architect/assets/golangci.yml`](../../languages/go-architect/assets/golangci.yml), [`python-architect/assets/ruff.toml`](../../languages/python-architect/assets/ruff.toml), and [`assets/biome.json`](assets/biome.json).

## 2. Native alternatives - adopt only when measurably better

Replace the incumbent only when the native rewrite is faster or simpler **and** has rule parity: a faster linter that misses a rule is a downgrade.

| Job | Incumbent | Native option | Substitute when |
|---|---|---|---|
| TS/JS lint + format | ESLint + Prettier | Biome | always for a new repo |
| TS/JS type-aware lint | ESLint + typescript-eslint | oxlint (with tsgolint) | a type-aware rule Biome lacks is genuinely needed |
| TS/JS transform/minify | Babel, Terser | SWC, Oxc | build time is a problem |
| TS/JS bundle | webpack, Rollup | Rspack, Rolldown | the config is a plain app build |
| CSS | PostCSS, Stylelint | Lightning CSS, Biome | no plugin outside the standard chain; keep bare Stylelint alongside Biome when enforcing CSS class/keyframe/token naming conventions (`selector-class-pattern`, which Biome lacks) |
| Python env/packages | pip, poetry, tox | uv | always |
| Python types | mypy | ty, pyrefly | only after parity on this repo; mypy stays the gate until then |
| Git hooks | pre-commit | prek | the hook set is small |
| Markdown lint | markdownlint | rumdl | no custom rules |
| Search/find/rewrite | grep, find, sed | ripgrep, fd, sd | interactive or scripted search |
| Structural search | semgrep | ast-grep | the patterns fit ast-grep's syntax |

- The native rewrite is not automatically the better tool: `tsc` still leads on type completeness, mypy still leads on Python, and gofmt/gopls have no rival.
- Pin whichever you pick in `mise.toml` and use it in both the editor and CI, so a local pass means a CI pass.
