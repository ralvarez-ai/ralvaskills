# Changelog

All notable changes to ralvaskills: the `rsk` CLI and the skill catalogue. CLI releases are tagged `vX.Y.Z`; each skill release is tagged `<skill>@vX.Y.Z`. Entries are summarised from the git history and tags; routine patch releases of a skill are folded into the release they follow.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## Unreleased

### Added
- **aeo-reviewer skill** (1.0.0, `skills/quality/aeo-reviewer/`): dist-level AEO and `llms.txt` audit mirroring `seo-reviewer` - validates `llms.txt`/`llms-full.txt` structure and links (HTML fallback defect, absence optional since Google Search ignores `llms.txt`), AI-crawler `robots.txt` policies (training vs control tokens vs search vs user fetch), raw-HTML extractability, and entity/provenance JSON-LD signals. Includes stdlib `scripts/audit_aeo.py` (12 tests), sourced `RECIPES.md` with templates and live probes, and `DIGEST.md`.
- **postgres-scaling-architect skill** (1.0.0, `skills/databases/postgres-scaling-architect/`): PostgreSQL + Go scaling playbook from thousands to millions of TPS - Tier 1 write-path tuning (pgx batching, PgBouncer transaction mode, write amplification and HOT, WAL/checkpoints, local NVMe), Tier 2 decoupling (caching/singleflight, read replicas with lag fallback, 202 async writes + bulk workers, UNLOGGED staging, CDC analytics offload, partitioning) and Tier 3 sharding (app-level hashing, Citus/PgDog, workload isolation, load shedding), with cross-links to `sql-architect`, `backend-performance-architect`, `go-architect` and `event-driven-architect`.
- **d2-architect skill** (1.0.0, `skills/tooling/d2-architect/`): diagrams-as-code conventions: inline Mermaid fences for doc pages, standalone `.mmd` for browsable diagrams, D2 `.d2` sources rendered to committed SVGs for complex ones. New `task docs:diagrams` render task and `docs/diagrams/` folder; pilot diagram is the registry publish pipeline.
- **d2-architect 1.2.0:** mermaid labels are plain text: HTML style tags (`<b>`, `<small>`) are escaped into literal label text under the `htmlLabels:false` render standard; use `<br/>` for line breaks.
- **Frontend design chain closes the sitemap and wireframe gaps** (`website-concept-designer` 2.1.0, `app-planner` 2.2.0, `mockup-architect` 1.8.0): concept docs now carry a URL-level sitemap (one line per page: purpose, nav level, indexable vs `noindex` + reason, slug convention, redirects/aliases) instead of only a 2-level IA; app-planner's screen map gains URL semantics (slug, canonical, indexability, redirects - the app's sitemap) and hands the hardest screens to a lo-fi wireframe first; mockup-architect gains a lo-fi wireframe mode (grayscale boxes, size classes not devices, the four data states, no tokens or `pv-bar`) that promotes into the high-fidelity round in the same folder.

### Changed
- **`seo-reviewer` 1.1.1:** cross-links `aeo-reviewer` from §2 item 7, §4 Out of scope, and the `RECIPES.md` `llms.txt` checklist row.
- **`sql-architect` 1.4.0:** write amplification (`fillfactor` 70-85 for HOT, unused-index drop, `wal_compression`, `max_wal_size`/`checkpoint_timeout`, local NVMe), server guardrails (`idle_in_transaction_session_timeout`, `statement_timeout`, `lock_timeout`), PgBouncer transaction-mode sizing and prepared-statement strategy, UNLOGGED staging and partitioning operations; links to `postgres-scaling-architect`.
- **`backend-performance-architect` 1.2.0:** database scaling ladder - single-primary write ceiling, explicit read-replica routing with lag fallback, 202 async writes with bulk workers, UNLOGGED staging, CDC analytics offload, partition-before-shard and sharding strategies (app hashing, Citus/PgDog, workload isolation); new Postgres patterns in `RECIPES.md` (batch write shapes, transaction-mode pooler, replica routing, async write worker).
- **`go-architect` 1.29.0:** pgx batch write shape (`CopyFrom` vs `UNNEST`/multi-row vs `pgx.Batch`), pooler transaction-mode prepared-statement rule and server-side timeout guardrails; hyphen rule settled: existing hyphenated module paths are grandfathered, the ban binds new module paths and all `cmd/<name>` directories (`check-no-dash-names.sh` checks `cmd/*` by default, `--modules` audits module paths).
- **`go-architect` 1.28.0:** config default moves from `spf13/viper` to `knadh/koanf` v2 (viper stays only for migrating existing repos; STACK.md re-reviewed 2026-12-31). Adds Go 1.26/1.27 rules: generic methods (interface methods may not be generic), promoted field selectors as composite-literal keys, generalized function-type inference, builtin `new(expr)`; literal style (`0b`/`0o`, hex byte/bit masks, `_` separators for >=5-digit literals, `time` unit constants); builtin `min`/`max` and `slices`/`maps`/`cmp` over local clamp/contains/sortedKeys/unique/intPtr helpers; `go fix` Go 1.27 modernizers (`atomictypes`, `embedlit`, `slicesbackward`, `unsafefuncs`) with the `waitgroup` -> `waitgroupgo` analyzer rename and `fmtappendf` removal; `go.work` discipline (relative `use` paths, never an empty or single-`use .` workspace, modules only for bounded contexts/clients/contracts, never vendor a first-party sibling under `third-party/`, module path names its directory).
- **Shared catalogue guidance:** `ui-ux-architect` 1.13.2 asks for one estate-level registry of style layers, palettes and themes beside the package, with apps layering only domain roles and naming any override's gap; `brand-identity-designer` 1.0.2 adds the same catalogue rule for identities spanning several surfaces.
- **Site scrollbars:** added themed 8px pill scrollbars in `site/src/styles/reset.css` using `--border-control` and `--text-accent` (wrapping `scrollbar-width`/`scrollbar-color` in `@supports not selector(::-webkit-scrollbar)` so Chromium/Safari render the custom pill thumb without arrow fallbacks), and removed the redundant `scrollbar-width: thin` rule from `site/src/styles/catalogue.css`.

Web frontend coverage for designing, building, extending and reviewing sites and web apps.

- **Default tools stated once each:** `ui-ux-architect` 1.3.0 (testing and visual regression), `web-app-reviewer` 1.1.0 (Playwright CLI for flows, MSW for states), `mockup-architect` 1.2.0 (which mockup method).

### Fixed
- **Mermaid renders lose their labels:** `task docs:diagrams` ran mmdc with the default `htmlLabels:true`, which emits `<foreignObject>` HTML labels; consumers that do not execute foreignObject (GitHub's SVG sanitizer among them) drop the labels, and the HTML text reads white-on-white. mmdc 12.x reads `htmlLabels:false` only from a config file, so the task now passes a `mktemp` config and post-processes every render with `scripts/bake-diagram-bg.py`, which string-inserts a white `<rect>` from the viewBox. The six committed SVGs that carried foreignObject were re-rendered and baked; the same boilerplate patch rolled out to the 79 other repos carrying the task. The config also sets `flowchart.wrappingWidth:100000`: `htmlLabels:false` switches mermaid to plain-text mode, which wraps labels at the ~200px default (the HTML mode it replaces was `white-space:nowrap`); without the wide wrap, long labels split mid-word and lose the spaces at wrap points.
- **Mermaid labels collapse in non-browser viewers:** mermaid text-mode flowchart labels carry a leading space on every word tspan; librsvg trims leading whitespace in tspans unless the root `<svg>` has `xml:space="preserve"`, so words ran together (`Buyorder`) in Linux image viewers while browsers rendered fine. `scripts/bake-diagram-bg.py` now inserts the attribute alongside the white rect; the 760 mirror flowchart SVGs and the six committed SVGs were fixed in place, and the three repos carrying a script copy were amended into their render-fix commits.
- **74 broken cross-skill anchors across 23 skills:** heading anchors containing ` - ` slug to a triple dash on GitHub (`5-the-four-required-states---loading-error-empty-success`), but 73 links used a double dash, and one `ui-ux-architect` link dropped a word (`#2-tailwind-4-theme-design-tokens` → `#2-tailwind-4-theme-inline-design-tokens`). All 446 anchored markdown links under `skills/` were re-verified against `github-slugger` (fence-aware); the 23 touched skills carry patch bumps.

### Added
- **Full 80-skill catalogue hardening audit** (`50` minor, `29` patch, `rsk-guide` `0.6.0 -> 0.7.0`; `adhd-mode` unchanged):
  - **Policy and leak scrubs:** scrubbed private project/repo references and pasted editing notes from `secrets-architect`, `mcp-architect`, `narration-writer`, `demo-deck-designer`, `comment-hygiene`, and `repo-tooling-architect`; removed git-tracked `.pyc` files under `skills/quality/comment-hygiene/` and ignored Python/ruff caches in `.gitignore`.
  - **Security, script, and config fixes:** fixed `go-architect` (`gosec.includes` allowlist, `golangci.doccheck.yml` `default: none`, `check-no-separator-comments.sh`, HTTP/DB/SIGTERM recipes), `notify-on-finish` (`osascript` argv escaping, `notify-send --`, portable `json_esc()`, `--wait`/`--json` flags), `svg-designer` (`check_svg.py`), `improve-codebase-architecture` (Mermaid `securityLevel: "strict"`), `ci-cd-architect` (deploy shell injection, `pull_request_target`, `release-please` token note, `paths-ignore` deadlock), `repo-tooling-architect` (`dotenv` override order, `ci:local:release` `.secrets`/temp dir, `TASKFILE.md`, `.editorconfig`/`biome.json` alignment), `python-architect` (`ruff.toml` `FA`/`TC`, `mypy.ini` `namespace_packages`), `comment-hygiene`, `seo-reviewer`, `app-reviewer`, `social-post-designer`, `skill-builder` (`check-digests.sh` + 3200B/code-fence/`lint:dashes` parity), `token-economy` (`audit.sh`, `session-usage.py`, prefix-cache warnings, read-only agent tools), `docs-architect`, `notebook-source-writer`, `narration-writer`, `mockup-architect`, `manim-architect`, `nethttp-architect`, `gin-architect`, `wails-architect`, `nextjs-architect`, `react-architect`, `astro-architect`, `connectrpc-architect`, `grpc-architect`, `backend-performance-architect`, `motion-designer`, `storybook-architect`, `docker-architect`, `event-driven-architect`, `design-patterns`, and `reveal-js-architect`.
  - **Cross-skill alignments:** standardized B-tree composite indexing on ESR (equality, sort, range) across `sql-architect`, `backend-performance-architect`, and `performance-reviewer`; replaced `asyncio.get_event_loop()` with `asyncio.get_running_loop()` for Python 3.14; corrected Vitest `pool: "vmThreads"` guidance across `typescript-architect` and `test-designer`; aligned Go DB defaults on `sqlc` with `sqlx` fallback across `go-architect`, `ddd-architect`, `gin-architect`, and `nethttp-architect`; aligned TS 7 / Zod 4 / strict `tsconfig` rules across frontend skills; moved `ddd-architect` to in-memory event recording + atomic outbox tx; aligned `grill-with-docs` and `notebook-source-writer` with `docs-architect`'s linter; reconciled `caveman`, `unslop`, and `token-economy`.
  - **Stale baselines and missing rules:** upgraded `grafana-architect` (replaced archived Grizzly/`grafanactl` with `gcx`, provisioning, Foundation SDK, Terraform, Git Sync), `ros2-architect` (Kilted EOL -> Lyrical Luth + Jazzy LTS), `event-driven-architect`, `ml-paper-format` (2026 venue templates and checklist rules), `latex-architect`, `hugo-architect`, `nextjs-architect`, `storybook-architect`, `observability-architect` (removed UUID v7 metric-label contradiction, fixed head/tail sampling guidance, updated OTel semconv names), `secrets-architect`, `traefik-architect`, `rsk-guide` `0.7.0` (sources, trust, local layers, 9 MCP tools, `docs/designs/...` link), and domain-specific rules across the remaining skills.
- **`ci-cd-architect` 1.4.0 / `python-architect` 1.8.0 / `repo-tooling-architect` 1.16.0 / `docs-architect` 1.4.0:**
  - `ci-cd-architect` 1.4.0 notes `workflow_dispatch`-only CI paired with `act` for zero-budget repos and release-task gates (`check`, clean tree, version == tag, `CHANGELOG.md` heading).
  - `python-architect` 1.8.0 notes `uv_build` + `py.typed` package directories and explicit container-facing `requires-python` floors alongside newer workspace pins.
  - `repo-tooling-architect` 1.16.0 adds coverage-floor CI gates (`task coverage`), org module-path allowlist checks, and compresses `DIGEST.md` (~1,113 -> ~649 tokens).
  - `docs-architect` 1.4.0 notes optional `Expected effect on results:` lines in experimental/benchmark repo changelogs and `changes/` entries.
- **`mcp-architect` 2.10.0 / `security-reviewer` 1.3.0 / `rest-api-architect` 1.4.0 / `android-architect` 1.4.0 / `storybook-architect` 0.4.0 / `protobuf-architect` 1.2.0 / `cli-tool-architect` 1.2.0:** cross-repo hardening and contract rules:
  - `mcp-architect` 2.10.0 caps JSON-encoded byte size alongside batch item counts, requires secret-file bearer tokens (>=32 chars) and `Host` allow-lists (loopback default) on internal HTTP servers, and refuses host-filesystem path parameters over HTTP.
  - `security-reviewer` 1.3.0 flags missing DNS-rebinding `Host` allow-lists / short bearer tokens on local HTTP servers, conflicting mutually exclusive crypto/auth config at startup, and staged key rotations that drop retired keys early.
  - `rest-api-architect` 1.4.0 caps JSON-encoded payload bytes, specifies RFC 7009 refresh-token family revocation plus optional `{refresh_token}` on `/logout` for non-cookie clients, and preserves `Retry-After` through REST wrappers over upstream RPC services.
  - `android-architect` 1.4.0 covers injectable `HttpClientEngine`, configurable `isTerminalError` on token refresh, suspending opt-in session restore, `{refresh_token}` logout bodies, and tri-state offline outbox push outcomes.
  - `storybook-architect` 0.4.0 uses real `<iframe>` containers for side-by-side breakpoint Docs pages (so CSS `@media` queries fire) and a clock decorator/provider for relative-time stories.
  - `protobuf-architect` 1.2.0 requires forward-compatible client decoding of unrecognized enum values, checking echoed additive request fields against older servers, and tagging shared base modules before dependent service modules.
  - `cli-tool-architect` 1.2.0 adds safe batch-sync/push guards (content-hash staleness checks, locked/published window guards, confirmation or `--dry-run`).
- **`ui-ux-architect` 1.11.0 / `storybook-architect` 0.3.0 / `android-architect` 1.3.0 / `react-architect` 1.7.0 / `app-reviewer` 2.1.0 / `mockup-architect` 1.7.1:** generic cross-surface UI, Storybook and Compose rules (already shipped in `02bf046`): shared control-height token scaling on coarse pointers, aggregated outage notices, row-click a11y hygiene, `gap-*` over `space-y-*`, `relative overflow-x-auto` around `sr-only` captions, decoupled hit targets, one surface grammar per theme, swipe-row and `HorizontalPager` discipline, PWA/native phone parity, `ui-ux-architect` `DIGEST.md` trimmed to 30 lines, TS 7 Controls caveat, `preview.css`/production default token parity, `globals.viewport` responsive stories, core full-screen Roborazzi coverage, Material 3 `Snackbar` padding/border trap, locale date and grouping tests, separate `loadError` from mutation error, optional cross-shell context hooks, `motion/mini`, 320/768 overflow sweeps, simultaneous `503` checks, anchored chrome on nav toggles, and same-wave proposal pruning.
- **`mcp-architect` 2.9.0:** §7 gains "Choosing the transport per feature" - stdio when the feature needs the host (filesystem, devices, environment, a long-lived process), Streamable HTTP when it is a shared backend operation; a mixed feature is stdio and calls the backend with an environment token; a host-touching feature is never served over HTTP; split the surface, not the process.
- **`mcp-architect` 2.8.2:** `SURFACES.md` adds endpoint families - a complete principal endpoint plus optional focused ones split by capability (docs, browser, containers, monitoring), with one catalog, disjoint groups, a distinct OAuth audience per URL, per-endpoint budgets, and the pairing with the surface flag (the family decides who connects, the flag what surface it renders).
- **`mcp-architect` 2.8.1:** `SURFACES.md` documents selecting the surface per connection - one endpoint and one catalog, with a query flag (Cloudflare's `?codemode=false` serving ~244k tokens of 1:1 tools versus ~1k for the default `search` + `execute` across ~2,500 endpoints), a header or `_meta`, and the rules: one catalog, unforked authorization, the lean surface as default, the selector as connection config rather than session state, a proxy that pins the URL, and both surfaces tested alike.
- **`mcp-architect` 2.8.0:** a Code Mode section (§3d) and a `SURFACES.md` companion - the surface layouts from a flat tool list to `search` + `execute`, the contracts of both tools, sandbox limits and credential-free proxy bindings, a runtime table (Deno, QuickJS/WASM, `isolated-vm`, Starlark, Yaegi, ephemeral container), when adoption pays, migration from a large tool list and the adversarial test set.
- **`ui-ux-architect` 1.9.0 / `mockup-architect` 1.7.0 / `android-architect` 1.2.0:** promote Storybook (web) and debug-only `:catalog` + `@Preview` + Roborazzi (Android/Compose) as the single living workbench for both shared component libraries and multi-route apps. `ui-ux-architect` `RECIPES.md` §4 splits Level 4 into Library vs App catalogs (with `vite-plugin-pwa` stripping, live toolbar switchers, and plain Compose `:catalog` over lagging KSP browsers); `mockup-architect` routes existing web app proposals to App Storybook and existing Compose screens to `:catalog`/Roborazzi, reserves `mockups/` HTML for brand/landing pitches and pre-code explorations, and requires deleting losing proposal stories/screens once decided; `android-architect` §8 adds the `:catalog` + `@Preview` + Roborazzi convention.
- **`ui-ux-architect` 1.8.0:** a `MOBILE.md` craft file for touch-first apps - navigation model (three to five destinations, back stack, deep links), thumb reach, gesture vocabulary with a tap equivalent, sheets vs dialogs vs full screen, phone forms and keyboard insets, offline and retry states, mobile motion, 200% font scale and TalkBack/VoiceOver, and a device verification checklist - routed from `SKILL.md`, with a native-screens row in the testing table.
- **`android-architect` 1.1.1 / `kotlin-architect` 1.3.1:** §8 and §11 keep their Compose mechanics and mockup workflow and point at `ui-ux-architect` `MOBILE.md` for the design rules.
- **`android-architect` 1.1.0:** KMP-ready boundaries from day one: day-one library table (Ktor, `kotlinx.serialization`, Koin/manual DI, KMP Room or SQLDelight, `kotlinx-datetime`, `Long` minor units/KMP decimal, DataStore, AndroidX `ViewModel`), `Context` and platform-capability isolation behind Android-edge interfaces, Ktor-or-OkHttp authenticator guidance, and a pure-Kotlin core rule that keeps `android.*` out.
- **`kotlin-architect` 1.3.0:** KMP-ready day-one library choices in the multiplatform section, money/decimal guidance (`Long` minor units or KMP bignum, not `BigDecimal` in shared code), `java.time`/Hilt/Dagger edge-only treatment, never passing `Context`, and a refactor shape for `:shared` (`commonMain`/`androidMain`/`iosMain`).
- **`android-architect` 1.0.0:** native Android and Jetpack Compose standards (AGP 9 built-in Kotlin, Compose BOM/SDK pairing, `desugar_jdk_libs`, adaptive window-size-class shell, debug `shortcuts.xml` override, Room `exportSchema = true` + `net.zetetic:sqlcipher-android` 16KB page aligned, direct Keystore AES-GCM / DataStore + Tink over deprecated `security-crypto`, OIDC+PKCE Custom Tabs + Credential Manager passkeys + OkHttp `Authenticator`, `POST_NOTIFICATIONS` library guard, masked Glance widgets, Play Vitals v1 / GlitchTip post-v1, TalkBack parity, Roborazzi matrix, R8 + AAB).
- **`kotlin-architect` 1.2.0:** Kotlin 2.5 unused-return bare-`Unit` `when` gotcha, typed enums/constants over `Int` indexes or repeated strings, OpenAPI Generator Kotlin client traps (`AtomicBoolean` `Serializer` guard, `enumPropertyNaming = UPPERCASE`, `AnyType -> JsonElement`, isolated `URLAdapter.kt` warning), R8 keeps for internal `@Serializable` models, RFC 4180 CSV escaping, Gradle 9 `DirectoryProperty` + default-param `-Werror` rule, JDK `HttpServer` loopback test fakes, Detekt 2.x (`dev.detekt`, `allowedLines`, `@file:Suppress`) + `ktlint`/Roborazzi Gradle 9 notes, and `STACK.md` update (`detekt` `2.0.0-alpha.8`).
- **Native shape and elevation guidance:** `ui-ux-architect` 1.6.0 adds a per-platform shape/elevation map and conformance check (`PLATFORMS.md`) plus the zero-radius stock-default rule (`VISUAL.md`); `mockup-architect` 1.5.0 adds a native mockup checklist (platform component shapes, touch targets, state layers, real device corners, platform type roles); `app-planner` 2.1.0 maps colour, type, shape and elevation to platform roles.
- **`repo-tooling-architect` 1.15.0:** osv-scanner is promoted from a Python lockfile alternative to the cross-ecosystem scanner: a new `scan:deps` task (`osv-scanner scan source -r .`) sweeps every lockfile in all ecosystems in one pass, reports fix versions, drops Go vulnerabilities the call analysis marks unreachable, and fails on findings (exit code 1), so it gates CI. STACK.md, TASKFILE.md and the digest carry the same division of labour - osv-scanner for lockfile breadth, govulncheck for Go reachability, trivy for secrets/images/IaC, pnpm/uv audit where already wired - and the tool is pinned in `mise.toml` (`osv-scanner = "2.8"`); it needs network, so it stays outside the offline gate.
- **`seo-reviewer` 1.0.0:** dist-level SEO audit of static and marketing sites: `scripts/audit_seo.py` extracts head metadata, canonical, the Open Graph and Twitter set, JSON-LD types, h1 text and alts from the built dist plus robots.txt and sitemap.xml, with defect/warn flags and exit codes; the skill adds live probes, a sourced checklist (Google documents no title or description length limit, only pixel truncation; a robots.txt 5xx pauses crawling; sitemaps list canonical indexable URLs only) and a ranked propose-only report.
- **`app-reviewer` 2.0.1:** §9 points to `seo-reviewer` for the deep SEO procedure.
- **`repo-tooling-architect` 1.14.0/1.14.1:** dependency scanning gets a cadence: every repo with dependency manifests wires one scanner per ecosystem (trivy fs for breadth, govulncheck for Go reachable-only pinned 1.10, uv audit, pip-audit or osv-scanner for Python, pnpm audit for Node) and runs it in CI, on a schedule that fires at least daily, and before every release; a repo with manifests and no scanner is a gap. `AGENTS.md` is the single source: it lists the `scan:` family and its cadence and maps each test tier to its task, with the repo's own extra commands (deploy, codegen, database, fixtures) typed by hand so an agent never guesses.
- **`test-designer` 1.8.0/1.8.1:** the tier-to-task map is now required in the repo's `AGENTS.md` so an agent runs only the tier a change needs, not the whole suite; extra test commands beyond the tiers are typed into the map by hand.
- **`repo-tooling-architect` 1.13.0:** the `scan:` family grows dependency-vulnerability tasks - `scan:config` (trivy misconfiguration), `scan:go` (govulncheck, reachable-only, pinned 1.10 because older releases panic on Go 1.27 syntax), `scan:python` (pip-audit or osv-scanner) and `scan:web` (pnpm audit); a new subsection under dependency updates says every repo with dependency manifests wires one scanner per ecosystem, and the mise example pins govulncheck. Also repairs the canonical Go-task-set pointer to `go-library-builder`'s asset Taskfile, which moved to the private skills source.
- **`notebook-source-writer` 1.0.0:** turns a repository into a small corpus of grounded Markdown source documents for Gemini Notebook (NotebookLM) video and audio overviews: one idea per doc, fixed source-doc shape, `path:line` citations, provenance labels, narrative arc for narration, `PROMPTS.md` prompt pack and `scripts/check_corpus.py` validator.
- **`notebook-source-writer` 1.1.0:** defaults the video overview to the Cinematic style and adds the producer-notes review gate to the prompt pack and verification steps.
- **`notebook-source-writer` 1.2.0:** video formats and visual styles (Cinematic, Explainer, Short; Visual Style applies to Explainer only), Cinematic steering-prompt recipes with one visual world per video, per-element steering for images, diagrams, on-screen text, charts and code or UI, expanded prompt pack and a post-render visual error checkpoint.
- **`notebook-source-writer` 1.3.0:** chooses the video format by kind (Cinematic for story-led, Explainer with a fixed 2D style for diagram-led technical videos), maps content types to visual forms (numbered diagrams for flows, charts for numbers, 2D schematics for mechanisms), caps generated illustrations and forbids 3D or photoreal filler, adds a diagram anchor to pipeline and mechanism source docs, and extends the prompt pack, producer-notes review and visual checks with visual-form checks.
- **`openui-architect` 0.1.0:** OpenUI 1.x Generative UI integration standards: Zod component libraries over the app design system, spec-driven system prompts with drift gating, streamed OpenUI Lang rendering, agent-side vs UI-side tools, typed action round-trips, trust boundaries and eval coverage.
- **`repo-tooling-architect` 1.9.0:** a per-language linter policy (§10: golangci-lint `modernize` + `go fix`, ruff `UP`/`FURB`, Biome or oxlint; `tsc` is not lint), a polyglot task set (§4.1), and `assets/biome.json`.
- **`web-app-reviewer` 1.0.0:** end-to-end audit of a running site or web app (capture, flows, layout, visual, motion, accessibility, performance, SEO, security surface, structure) with a ranked report; proposes only.
- **`web-app-planner` 1.0.0:** plan before code: flows, screen map, layout direction, rendering model, framework, boundaries, state, auth, budgets, delivery order.
- **Landing page `robots.txt` and `sitemap.xml`:** `robots.txt` on every build; the sitemap and its `Sitemap:` line only when `SITE_URL` is set, because they need the absolute origin.
- **`web-app-reviewer` design inventory:** `scripts/inventory.py` reads the rendered type, color, radius and control variants and the source's undefined variables, raw controls and duplicates (a variable a package defines counts as defined); `RECIPES.md` §11 and `tests/test_inventory.py`.
- **`skill-builder` 1.3.0:** `DIGEST.md` is in the specification and always scaffolded; `task lint` checks every digest (existence, 40 non-blank lines, no frontmatter, the pointer to the full guide) with `assets/check-digests.sh`.
- **`typescript-architect` 1.0.0:** the TypeScript 7 language rules split out of `react-architect`: strict compiler flags, discriminated unions and `satisfies` over casts, `unknown` at boundaries, type-only imports and ESM exports maps, type-cost measurement with `--generateTrace`, and the Biome/Vitest toolchain.
- **`kotlin-architect` 1.0.0:** Kotlin 2.5 language and toolchain standards: K2 compiler, explicit API and null safety, sealed results, structured concurrency and Flow, edge-only kotlinx.serialization, Gradle Kotlin DSL with version catalogs and convention plugins, KSP over KAPT, ktlint/detekt gates, Java interop and Kotlin Multiplatform seams.
- **`kotlin-architect` 1.1.0:** adds the UI mockup and redesign-limits subsection: HTML mockup rounds with Compose `MaterialTheme` token roles, screenshot baselines for existing Android/desktop screens, Compose preview/screenshot tests for component catalogues, verification across theme, text scale, RTL and insets, and the layered redesign ceiling for app content, Material 3, system chrome, notifications/widgets and Compose Multiplatform targets.
- **`ui-ux-architect` 1.5.0:** adds `PLATFORMS.md` (target matrix for web phone/tablet/desktop, Android window size classes compact to extra-large, Apple size classes, macOS/Windows/Linux and cross-platform frameworks; safe areas and insets, input contracts, DTCG token mapping, modern CSS layout defaults, platform conformance checks) and `AGENTIC_DESIGN.md` (generator/evaluator split, grading criteria before generation, design context, build loop, review and improve loop with evidence).
- **`app-reviewer` 2.0.0 (renamed from `web-app-reviewer`):** platform conformance review, native screenshot capture from simulator/emulator/device and accessibility inspectors, and the evaluator loop for iterative reviews.
- **`app-planner` 2.0.0 (renamed from `web-app-planner`):** plans the target platform and form-factor matrix, token mapping and agentic design loop before code.
- **App skills renamed with registry aliases:** `web-app-planner` is now `app-planner` and `web-app-reviewer` is now `app-reviewer`, both at 2.0.0; the old names stay in `registry/aliases.toml` and resolve to the new names, and `rsk update` rewrites consumer manifests.
- **`mockup-architect` 1.4.0:** native and desktop screenshot baselines instead of URL-only snapshots, with platform token mapping and real device frames.
- **A configurable pinned-digest budget:** `RSK_DIGEST_BUDGET` overrides the 4000-token default that `.rsk/SKILLS.md` is measured against; `rsk-guide` 0.6.0 documents it.

### Changed
- **Digest token-budget pass (`skill-builder` 1.3.1 + 9 compressed digests):** `skills/meta/skill-builder/assets/check-digests.sh` now enforces a 3,200-byte (~800-token) ceiling alongside the 40 non-blank-line cap, closing the gap where wrapped bullets inflated always-on digests. Compressed `mcp-architect` 2.10.1 (~1,129 -> ~627 tok), `ui-ux-architect` 1.11.1 (~1,117 -> ~723 tok), `go-architect` 1.25.1 (~1,067 -> ~588 tok), `android-architect` 1.4.1 (~993 -> ~602 tok), `notebook-source-writer` 1.3.1 (~942 -> ~423 tok), `storybook-architect` 0.4.1 (~924 -> ~448 tok), `mockup-architect` 1.7.2 (~922 -> ~391 tok), `kotlin-architect` 1.3.2 (~893 -> ~449 tok), and `python-architect` 1.8.1 (~803 -> ~435 tok), reducing ~8,790 to ~4,686 est. tokens (-47%) with all core rules and hard constraints kept.
- **`test-designer` 1.7.0:** RECIPES §9 collects the per-language speed techniques: pytest-xdist distribution and unique data per file, Go `-short`/cache/`TestMain`, explicit Playwright workers and within-file parallelism, and type-instantiation measurement with `vmThreads` environment reuse.
- **`react-architect` 1.5.0:** type-level and module rules now link to `typescript-architect`; the toolchain note records that TypeScript 7 is already the native compiler.
- **`test-designer` 1.6.2:** RECIPES §8 and the SKILL audit procedure require the project's own typecheck script (`tsc -b` or equivalent) and lint, never a bare `tsc -p`.
- **`mcp-architect` 2.6.1:** batch writes by default: the tool takes a list (`items: [...]`), the plural name replaces the singular in place, per-item results report failures, and the list is capped.
- **`docker-architect` 1.7.1:** Compose files are `compose.yaml` / `compose.override.yaml` (the ecosystem standard), not `docker-compose.yaml`.
- **`go-architect` 1.24.1:** refreshed the SPA-directory data from the 2026-12 survey of 42 active Go repos (`web/` is the default, `site/` as the deployed landing page beside it), an explicit `go.work` commit policy, `<pkg>test` test doubles, and the standard root files (`mise.toml`, `opencode.json`, `.mcp.json`).
- **`repo-tooling-architect` 1.11.1:** `opencode.json` and `.mcp.json` are committed root tool config and carry no secrets.
- **`rest-api-architect` 1.2.5:** §16 covers serving a single backend + SPA from the API process versus a reverse proxy, with static caching, SPA fallback, API 404s and migration rules; the digest gains the default.
- **`mockup-architect` 1.3.0:** versioned shared assets (`mockups/_shared/vN/`) instead of copying stock CSS/fonts per round, lifecycle and pruning rules with a short round README, full WCAG 2.2 AA verification across all variants/themes, and `scripts/check_mockups.py` for static parse, link, gallery, duplicate and size checks.
- **`ui-ux-architect` 1.2.0:** new `LAYOUT.md`, `VISUAL.md`, `FLOW.md` and `MOTION.md` references, each with review checks, and the rule to verify rendered state in a browser.
- **`react-architect` 1.3.0, `nextjs-architect` 1.2.0, `astro-architect` 1.2.0:** rules for working in an existing codebase.
- **`web-app-reviewer` ships `scripts/capture.py`:** one manifest per app, text findings first, contact sheets second.
- **`mockup-architect` 1.1.0 ships `scripts/snapshot.py`:** freeze a live screen so a proposal is a small CSS file.
- **Each rule has one home:** `ui-ux-architect` forms, motion and responsive sections point to `FLOW`, `MOTION` and `LAYOUT`; skill descriptions no longer compete (`website-concept-designer` 2.0.2).

- **`web-app-reviewer` 1.2.0:** a stylesheet gate (`scripts/check-css.mjs`, config-driven: dead classes, undefined variables, settled values written as literals, stray `!important`, orphan sheets), triage before a dead-code finding is reported, and before/after capture comparison (RECIPES §8 to §10).
- **`ui-ux-architect` 1.4.0:** who owns a look in a shared component library (section 3b): a library proposal with a count, a documented app look, an app bug, or a contract question.

### Fixed
- **`seo-reviewer` 1.0.1:** `h1-run-on` fires only on a missing space after terminal punctuation ("asks.You"); a bare lowercase-to-uppercase junction no longer flags, so camelCase brand names in an h1 stay clean. Joined-span run-ons remain covered by `h1-joined-elements`; regression test in `tests/test_audit_seo.py`.
- **MCP registration rollback:** a write failure after preflight restores every touched client config (including `CLAUDE.md`), instead of leaving a partial registration; OpenCode edge cases (modified removal, legacy/v2 conflict, symlinked config) are tested and alternate-config refusal is documented.
- Next.js 16 names (`proxy.ts`, `preload`, `revalidateTag` arguments, `nodejs` runtime), Astro sessions and `isInputError`, React Compiler being opt-in, and a Tailwind `@theme` example nested in a media query.
- **`web-app-reviewer` false findings:** the ground rules say to wait past transitions and retries before reading state, to confirm focus claims with a screenshot, and to check the code before reporting a bug (also in `DIGEST.md`).
- **`web-app-reviewer` capture:** overflow is checked by element edge as well as page width (a `body` with `overflow-x: clip` no longer hides it), `reduced_motion` is a manifest option (default `reduce`), a missed `ready` selector is named, `--axe` works under a page's CSP, and a pending font request no longer hangs a capture; `tests/test_capture.py`.
- **Landing page README:** lists `VITE_REGISTRY_HOST` (required) and `SITE_URL` / `SITE_HOST` with what each does.
- **Landing page at 320px:** the lock tables and the command descriptions wrap instead of running past the screen; `verify.mjs` now checks 320px.
- **Landing page type:** one scale of nine steps in `styles/tokens.css` with an 11px floor, replacing 34 sizes; `h2` and `h3` each have one style.
- **Landing page counts:** domains, bundles and commands are derived from the tree, and the command list shows `source` and `resolve`.
- **Landing page policy:** `_headers` serves a Content-Security-Policy that allows the theme script by hash; `verify.mjs` fails when the hash no longer matches.
- **Landing page build:** the skill count is derived from the tree and the registry index instead of pinned to 68, so adding a skill no longer fails `pnpm build`; the build still fails when the skills on disk and the live index entries differ.

## v3.11.0 (2026-12-07)

The digest budget moves to 4000 tokens, the registry helpers point at the real repository and call the GitHub API through go-gh, and four skill digests shrink.

### Changed
- **`comment-hygiene` 0.3.3 (to publish as `comment-hygiene@v0.3.3`): `move` stops at a contract, and short runs of huge text are caught.** A block containing `Args`/`Returns`/`Raises`, a Go package doc, or a Python docstring a tool prints through `__doc__` caps at `severe`, so the report stops recommending a move that would take the contract away. A run of two or three lines now escalates on characters too, not just line count. `--baseline-min` writes only the levels a CI gate uses.
- **`comment-hygiene` 0.3.2 (to publish as `comment-hygiene@v0.3.2`): `move` never takes a contract.** A pilot found four bad moves: two Python function docstrings lost their `Args`/`Returns` and two scripts pass `__doc__` to argparse, so `--help` printed the pointer. The fix rule and the digest now keep contract sections, package invariants and tool-consumed docstrings in the code.
- **`comment-hygiene` 0.3.1 (to publish as `comment-hygiene@v0.3.1`): text and markdown output no longer crash.** The fingerprint column added for the baseline broke the eight-field unpack in `render`; the `tsv` format hid it. A test now renders one finding in all three formats.
- **`comment-hygiene` 0.3.0 (to publish as `comment-hygiene@v0.3.0`): really long comments move to `docs/`.** A third level, `move`, fires for a run, block or docstring over 2000 chars or 30 lines: the body is extracted to a `docs/` page (or an ADR) and a pointer stays in the code. `warn` and `severe` stay in place and are condensed. Both scanners gain `--move-chars` and `--move-lines`, and `--fail-on move` gates only the ones that must leave the file.
- **`comment-hygiene` 0.2.0 (to publish as `comment-hygiene@v0.2.0`): a baseline and a test corpus.** `--write-baseline` records the current findings and `--baseline` suppresses them, keyed by path, kind and normalised text so line shifts do not resurrect a comment. `tests/` pins the false positives (Go build tags and raw strings, Python shebangs and `noqa`, JSX text and `biome-ignore`).
- **`repo-tooling-architect` 1.8.2 and `comment-hygiene` 0.1.2: restore rules lost in the 1.8.1 and 0.1.1 trims.** The repo-tooling digest gets back the two `act` constraints (run the real workflow, never publish from a working checkout) and comment-hygiene gets back the generated-code constraint.
- **The digest budget is 4000 tokens, and four digests are smaller.** The standard pinned set measured about 3,500 tokens against a 2000-token budget, so almost every project warned. `digest.BudgetTokens` is 4000 now. `comment-hygiene` 0.1.1 (296 to 244 words), `go-architect` 1.23.1 (537 to 455), `repo-tooling-architect` 1.8.1 (447 to 368) and `docs-architect` 1.2.3 (366 to 361) drop restated rationale and keep their rules.
- **`comment-hygiene` 0.1.1 (to publish as `comment-hygiene@v0.1.1`): the digest loses the restated rationale.** The skill is pinned in 101 projects, so the digest is always on: it drops from 296 to 244 words. Thresholds, exclusions and hard constraints stay; repeated explanations move to SKILL.md.
- **CLI (unreleased):** the registry tools point at the real repository. `internal/registrygen` and `internal/registryremove` defaulted to `ralvarezdev/ralvaskills`, so a local `task registry:gen` wrote `archive_url` values that 404. Both now default to `ralvarez-ai/ralvaskills`, and `registryremove` goes through the go-gh REST client, so the `gh` binary no longer has to be on `PATH`; a missing release or tag is a `404` treated as success instead of aborting before the index is edited. Tests cover the default and the not-found path.
- **`jupyter-architect` 1.0.1 (to publish as `jupyter-architect@v1.0.1`):** the headless-run recipe calls `sys.executable -m nbconvert`, so the notebook runs with the project's interpreter and not whichever `jupyter` is first on `PATH`.
- **`go-architect` 1.22.0 (to publish as `go-architect@v1.22.0`): one place for built binaries.** A survey of the private repositories on 2026-11-30 found Task builds writing to `<repo>/bin/` in most of them, and bare `go build ./cmd/<name>` runs leaving 70 to 90 MB binaries untracked at a repository root, where only an unrelated pattern or nothing kept them out of git. §14 gains a "Build output" rule: `-o bin/<name>` (or the build task), never a bare root build, and a `.gitignore` with `/bin/`, `*.exe` and one `/<main>` guard line per main package. The digest gains one rule.
- **`repo-tooling-architect` 1.8.0 (to publish as `repo-tooling-architect@v1.8.0`): `web` and `gen` are the canonical task names.** A comparison of the active Taskfiles on 2026-11-29 found `web:*` in 7 repositories against `frontend:*` in 6, and `gen` and `generate` both in use; the owner settled on the shorter names. TASKFILE.md §2, §3, §6 and §8 now name `web` for the web app (`frontend` and `ui` rejected) and `gen` for code generation (`generate` and `codegen` rejected); SKILL.md and RECIPES.md use `proto:gen`.
- **`repo-tooling-architect` 1.7.0 (to publish as `repo-tooling-architect@v1.7.0`): release from a clone of the tag.** act builds the directory it runs in, so a release task run from a checkout with uncommitted files published them under the tag's name. RECIPES §8 gains a `ci:local:release` that clones the tag into a temp directory, copies `.secrets` there with `install -m 600`, runs `act -W <workflow> --bind` from the clone and removes it with `defer:`, plus why a worktree and a shallow clone fail, why `-W` keeps a sibling workflow from skipping publish, and the `-- -n` dry run. The digest gains one hard constraint.
- **`mcp-architect` 2.6.0 (to publish as `mcp-architect@v2.6.0`): trim the output schemas and budget the tool list in bytes.** §3c gains two rules: output schemas carry no prose (the model reads the text result) and reference each shared file once through `$defs`; a large type repeated across many output schemas may be listed as `{"type": "object"}` only when the server checks every answer against the full contract, with the cost named (the SDK validates less, a client generating types from `outputSchema` loses the fields). A test caps the tool list in bytes. RECIPES §14.9 has the Go `bare`/`opaque`/`checked` skeleton, the budget test and the measured steps (179 KB, 57 KB, 25 KB on a 7-tool server); the digest gains one rule.
- **`docker-architect` 1.6.0 and `traefik-architect` 1.1.0 (to publish as `docker-architect@v1.6.0` and `traefik-architect@v1.1.0`):** port publishing gets its own rules. `docker-architect` adds a section, a checklist line and a hard constraint: publish only for a client outside Docker, never a database, cache or broker in production, loopback binds, Docker-chosen ports and host ranges (`127.0.0.1::5432`, `41000-41099:5432`), container ports need not be unique, and fixed ports stay out of the ephemeral range or are reserved. `traefik-architect` links to that section instead of repeating it, keeps the fixed-port list and the per-client table, and names environments on one machine `<service>.<base>` and `<service>-dev.<base>` so one wildcard covers both, with dev labels in an opt-in override.
- **`explainer-designer` 2.2.0, `manim-architect` 1.3.0, `remotion-architect` 1.3.0 and `narration-writer` 2.1.0 (to publish as `explainer-designer@v2.2.0`, `manim-architect@v1.3.0`, `remotion-architect@v1.3.0` and `narration-writer@v2.1.0`):** lessons from a series of explainers on systems that are partly built. `explainer-designer`: the interview asks what exists, what is only designed and what a viewer would wrongly assume; domain words are defined before use; a scene takes the shape of its idea (a flow is drawn moving, a list is a table); maturity tags (`BUILT`, `STILL TO BATTLE TEST`, `DESIGNED, NOT BUILT`, `NOT BUILT`) and the `UNCHECKED` and `PROPOSED` chips; a caveat sits beside its claim and a closing "not checked" scene only exists when the owner allows one (it replaces the old rule that the last scene always lists it); the look check samples near the end of each scene (97%, not 85%) and reads the last second of a scene that looks wrong; facts come from the source with a drift check; a new `VISUAL.md` sets the visual language (one focus at a time, a colour that means one thing, solid and dashed lines, motion that travels, a squint, phone and grey check). `remotion-architect`: flow scenes drawn with SVG and `interpolate` (an arrow that draws itself, a packet that travels, a check list with a bounce, maturity columns), a legibility floor, review stills at about 97% of each scene, and a cue-order check. `manim-architect`: flow scenes (a sequence diagram, a check list with a bounce, a packet along a path, layers, bars, maturity columns, an orientation map), a legibility budget, the `Indicate` trap, a cue check that also fails on a cue out of order, and `contact_sheet.py` defaults to 0.97. `narration-writer`: cue phrases are chosen with the sentence, the rate is measured again when the voice changes, a stand-in or an unbuilt part is named in words, spoken forms for short ids and status codes, and active-voice rewrites. **Expected effect:** none on the CLI; a video made with these skills shows what exists and what does not, and a flow is drawn instead of tabled. The digests grow by about 120 to 250 tokens each.
- **`rest-api-architect` 1.2.4 and `api-contract-reviewer` 1.2.0 (to publish as `rest-api-architect@v1.2.4` and `api-contract-reviewer@v1.2.0`):** the mechanical OpenAPI pass moves from `openapi-diff` to [oasdiff](https://github.com/oasdiff/oasdiff). `openapi-diff` still cannot read OpenAPI 3.1, which `rest-api-architect` mandates; oasdiff has GA 3.1 and 3.2 support, per-change `ERR`/`WARN`/`INFO` levels that map onto the reviewer's severity table, git-revision inputs on one binary, and `--fail-on` including `MISSING-VERSION-BUMP`. `redocly lint` keeps the style and completeness pass and `oasdiff validate` covers spec validity only, so both stay.
- **`rsk-guide` 0.5.5 and `astro-architect` 1.1.3 (to publish as `rsk-guide@v0.5.5` and `astro-architect@v1.1.3`):** the registry host in the text is `skills.ralva.dev` now (`skills.ralvarez.dev` only redirects to it). No rule changes.
- **Adopt `go.ralva.dev/lib/term/cli` for the root, the exit codes and the version stamp.** `rsk`
  builds its tree with `cli.NewRoot` and stamps `cli.{Version,Commit,BuildDate}`, so the goreleaser
  ldflags move with them; a flag-parse failure exits `2` instead of `1`, and `--version` prints the
  shared line (`commit`, `built`, `go`). A runtime failure still exits `1` and an abort or caught
  signal `130`. The root keeps its own `execute` because the context it cancels on is rsk's.

### Added
- **`jupyter-architect` 1.0.0 (new skill, to publish as `jupyter-architect@v1.0.0`, standalone, `tooling/`):** standards for machine-learning notebooks. One thin numbered notebook at the repo root over a `src/<pkg>` package (constants, `StrEnum` experiment axes, frozen dataclasses, factories that take every input as an argument); deliverable sections before experiments, a caption before each code cell and interpretation placeholders; a `joblib.Memory` fit cache defined in the package, because a function defined in a cell is keyed by the cell and a headless run never shares its entries; search caches keyed by name and variant; Restart and Run All as the acceptance test, and headless `nbconvert` into a separate file that replaces the notebook only when its cell sources are unchanged, since JupyterLab autosave overwrites edits made on disk; long-format ranked results tables. Recipes cover the repo tree, config, cache helpers, Taskfile tasks and the run script.
- **`traefik-architect` 1.0.0 (new skill, to publish as `traefik-architect@v1.0.0`, standalone, `infra/`):** Traefik v3 standards for routing web services by name instead of published ports. One proxy per machine on a shared network, host-based rules from Docker labels with no `ports:`, `BASE_DOMAIN` per machine, name schemes (`*.localhost`, sslip.io, per-machine wildcard), wildcard HTTPS through the DNS challenge with the token read by file, private-interface binding with a socket proxy, and the fixed-port convention for the TCP and UDP services a proxy cannot cover (flat per-machine list, ephemeral range, dormant versus free). Recipes in `RECIPES.md`, Traefik v3.8 pinned in `STACK.md`.
- **`rsk status` marks a retired skill name.** A linked skill whose name is an alias key shows `[renamed → <new name>]` in the table and a `renamed_to` field in `--output json`, in the project and global sections. The alias table comes from the local ralvaskills clone's `registry/aliases.toml`, else the cached registry index of any age; with neither it stays silent and never calls the network.
- **Private sources and the local overlay** (step 1g of the [phase 1 plan](docs/plans/2026-11-21-source-chain-phase-1.md)). `rsk source add --private` registers a git or path source that stays out of `rsk catalog` unless `--include private` and that the MCP server never names, lists, resolves through, tests, scans, removes or installs from. Registering it is the opt-in to install from it on the CLI. A skill installed from a private source is recorded in gitignored siblings, `.rsk/rsk.local.mod` and `.rsk/rsk.local.lock`, merged with the committed files on read, and its pin goes to `.rsk/SKILLS.local.md`; the reader marks each skill with its layer and the writer sends it back, so no command can move a private skill into a committed file by rewriting the manifest. The local files, the install links named after the skill and `CLAUDE.local.md` are appended to `.git/info/exclude` (not the shared `.gitignore`), and the layer is removed when its last skill goes. Claude Code loads the local digest through one line rsk keeps in `CLAUDE.local.md` and leaves the rest of that personal file alone; OpenCode lists it in `instructions`, where a missing file is ignored. Verified with the real clients: both load it in the owner's checkout and see nothing, with no error, in a clone that has only the committed files. Codex and the other clients have no import rsk writes, so they get no private digest and nothing is written where it could be committed. `--shared` on `rsk install` and `rsk pin` writes a private source's skills to the committed files on purpose, for a project that is itself private. `project_profile` leaves the local layer out. An implicit source (`rsk install @owner/repo/name` not registered) is not private, so its pins are committed: register it with `--private` first to keep them local.
- **MCP source tools, `rsk source scan` and the CLI/MCP parity test** (step 1h of the [phase 1 plan](docs/plans/2026-11-21-source-chain-phase-1.md)). Six new tools: `list_sources`, `test_source`, `scan_source` and `resolve_reference` read; `add_source` and `remove_source` write, force approval and take `dry_run`. They call `internal/sourceops` and `internal/resolve`, which `rsk source list|add|remove|test` and `rsk resolve` now share, so the two surfaces print the same JSON. `rsk source scan <directory | @owner/repo>` (and `scan_source`) is the dry run: the skills a source would provide, what is left out and why, names two directories claim (a source with a clash cannot be resolved, and now a user sees it before an install refuses), and frontmatter problems. A directory needs no registration; a repository must be registered and trusted, since scanning fetches it. No tool takes a trust flag, a confirmation or a secret, `add_source` registers untrusted and grants nothing, and `test_source` refuses an untrusted source before contacting it, naming the `rsk source trust` line. `project_profile` lists the declared sources with their trust. `install_skills` now resolves through the declared sources behind the trust gate (it used to know only the built-in ones), so a registered and trusted repository installs over MCP while an unregistered or untrusted one is still refused and the server never offers a source for one run. `rsk source test` and the implicit-source prompt also say when the user's `url.*.insteadOf` rules send a URL somewhere else (`git.EffectiveURL`, field `via`). The landing page counts nine tools, three writing, and its data gate reads both tool files.
- **Implicit sources, `rsk resolve`, `rsk install --from` and path sources** (step 1f of the [phase 1 plan](docs/plans/2026-11-21-source-chain-phase-1.md)). `rsk install @owner/repo/name` for a source this machine has not registered derives `git@github.com:owner/repo.git` (HTTPS as the fallback when SSH cannot be used), shows both URLs and asks. Only a person at a terminal can answer: `--yes`, a missing terminal and the interactive session all refuse, and the refusal names the way forward. CI approves one source for one run with `--trust @owner/repo` (not available for a declared source, which only `rsk source trust` at a terminal can trust). The approval is an in-memory grant on the one-run chain, so the source goes through the same trust gate as a declared one; nothing is written to `sources.json` or `trust.json`. `--save` registers the source untrusted and never grants trust, even with `--trust`, so a script cannot make the grant only `rsk source trust` may; it says that bare-name installs fail until the source is trusted or removed. `rsk sync` treats the sources a lock names the same way, and restores through the machine's own transport: a lock written over SSH restores over HTTPS on a machine that declares it so, while a lock naming another host or repository is still refused. The MCP server keeps refusing an unregistered source. Pinning (`rsk install --pin`, `rsk pin`) a skill from any source but the default registry or the local clone first shows the exact text that lands in `.rsk/SKILLS.md` (its `DIGEST.md`, or its description) and asks; `--yes` accepts it after showing it, and without a terminal or `--yes` the pin is refused (trust rule 7). `rsk resolve <reference>` is the read-only twin of install's resolution: source, path, version, commit, the lock key, and for a bare name which sources have it or why none can answer (`--output json` always prints the result; the exit code is non-zero unless it resolves); its core is `internal/resolve`, plain structs for the MCP tool to reuse. `rsk install --from <dir>` links one skill directory and records nothing, and says so, since a machine path is not reproducible. A declared path source now joins the chain: it is walked as given (not under `skills/`), honors `roots` and `excludes`, applies the git skill rules (valid name, no symlink followed or kept, a name used once, roots confined), needs no trust grant, and cannot be installed into a project manifest (use `--global` or `--from`).
- **The official `anthropics/skills` source is read through the git transport** (step 1d of the [phase 1 plan](docs/plans/2026-11-21-source-chain-phase-1.md)). It is the one built-in git source: it needs no trust grant for its own URL, keeps its `official` kind (so bundles, the `anthr` label, `--source official` and the `@anthropics/skills/<name>` lock keys are unchanged), and uses the same bare clone, index, per-commit extraction, locked restore and tree-id update as any declared source. Official lock entries gain `url`, `commit`, `tree` and `path`, so `rsk update` now sees real drift for them and `rsk sync` restores them at the locked commit. **Nothing breaks on upgrade:** the old working clone in `official_cache` is left alone and links into it keep working; the first `rsk update` (project or `--global`) finds no recorded tree for them, re-points each link to the new extraction and records the commit and tree. `rsk update --include official` now refreshes the official index instead of `git pull`ing the old clone, and `rsk update` refreshes every git source before comparing, since an update must see what changed today. **Behaviour change:** a bare name is looked up in every source including the official one, so `rsk install <name>` needs `github.com` reachable once a day (the index is fresh for 24 hours; `--offline` uses it as it is) and fails, naming the source, when it cannot refresh past that; before, the official cache was only consulted when nothing else had the name. The first run on a machine fetches `anthropics/skills` at depth 1 (about 4 MB). The `Official` source, its on-demand clone and the lookup order it required are gone.
- **Git skills are lockable: project installs, locked restore, tag versions and `update` by tree id** (step 1e of the [phase 1 plan](docs/plans/2026-11-21-source-chain-phase-1.md)). `rsk install @owner/repo/name` now works in a project: `rsk.mod` and `rsk.lock` become version 2 and the lock records the source, `transport = "git"`, `url`, `rev`, `commit`, the skill directory's `tree` id and its `path`. A lock is untrusted input, so a git entry with a malformed URL, commit, tree or path, or git fields on any other entry, is refused on read. `rsk sync` restores a git skill at its **locked commit**, without consulting the branch or the chain: it requires the source to be declared and trusted on this machine, refuses a lock whose URL differs from the declared one, fetches the commit by id if the cache is gone, and checks the extraction against the locked tree, removing it and failing on a mismatch. `rsk install @owner/repo/name@1.2.0` locks by **tag**: it resolves through `name@v1.2.0`, which must exist and whose skill must declare that version. `@owner/repo/name@<full commit id>` locks by **commit**, for a repository with no tags: the commit is fetched by id and its id is recorded as the pin in `rsk.mod` and as `rev` in the lock (a short id is refused as ambiguous). Both are exact pins that `update` leaves alone. Other sources keep recording a version as a constraint only. `rsk update` compares each git skill's own `tree` id, not the commit, so an unrelated commit in a monorepo does not report every skill outdated; it also handles global installs by reading where each link points, skips skills pinned to an exact version, and re-points links and rewrites the lock for the ones that moved. `rsk status` labels git skills and warns when a link is not the extraction of the locked commit, offline. A failed `git archive` no longer leaves an empty destination that blocked the retry (found by restoring from a lock after wiping the cache).
- **Git sources resolve skills: `rsk catalog` lists them and `rsk install --global` installs from them** (step 1c of the [phase 1 plan](docs/plans/2026-11-21-source-chain-phase-1.md)). A declared and trusted git source is fetched at depth 1 into a bare clone, its tree is listed without a checkout, and a skill is extracted only when it is installed, at its commit, with only plain files and directories accepted. A directory is a skill when it holds a regular `SKILL.md`; a skill containing a symlink or submodule, with an invalid name, or with an oversized `SKILL.md` is left out and the reason recorded, and two skills with one name in a source are an error naming both paths (a monorepo such as `cursor/plugins` needs `--roots`). Names come from an index kept on disk with a 24 h freshness window: a source that cannot be refreshed past it fails the lookup instead of answering from old data, so an unreachable private source can never fall through to a public one. The new `--offline` flag answers from existing indexes and contacts nothing. The trust gate sits in front of every read, so an untrusted source fails a bare-name lookup with the command to run, while a qualified `@owner/repo/name` consults only its own source. Project installs from a git source stay refused until the lock can record them; `--global` works. Commands that restore or relink what a project already records (`install` from `rsk.mod`, `update`, `new`) still use the built-in sources only. `--source git` filters the catalog and its JSON carries `source_id`.
- **`rsk source`: declare git repositories and directories as skill sources, with per-machine trust** (step 1b of the [phase 1 plan](docs/plans/2026-11-21-source-chain-phase-1.md)). `rsk source add | list | remove | test | trust | untrust` manage `~/.config/rsk/sources.json`, a file of its own so an older `rsk` pinned in some project neither fails on it nor drops its entries. `add` takes `@owner/repo` (GitHub over SSH), a git URL or a directory, derives and checks the identity (GitHub identities must match their URL, `@anthropics/skills` and the registry's identity are reserved), refuses `ext::`, `file://`, credentials in a URL and traversing roots, and registers the source **untrusted**. A grant is made only by `rsk source trust <id>`, which needs an interactive terminal: run from a script or an agent it refuses and prints the exact command for you to run. Grants live in `~/.config/rsk/trust.json`, keyed by identity and URL, so changing a URL revokes it. `rsk source test` fails closed on an untrusted source without contacting its host, then checks reachability with `git ls-remote`. Every mutating command takes `--dry-run --output json`. Nothing installs from these sources yet: that arrives with the git transport. `--private` is refused until the local overlay exists. Both files are written with mode 0600 and hold no credential.
- **Three pstack skills, two fold-ins, and upstream licenses that ship in every tarball** (to publish as `blast-radius-reviewer@v1.0.0`, `unslop@v1.0.0`, `guardrail-builder@v1.0.0`, `performance-reviewer@v1.2.0` and patch releases of the rest). `blast-radius-reviewer` (`quality/`, `code-review` bundle) finds what a change breaks elsewhere and proves the one fact it is safe because of, on a five-level ladder from claimed to reproduced. `unslop` (`meta/`, `docs` bundle) holds numbered, citable rules that strip AI patterns from prose; its rule 13 bans em and en dashes in favour of hyphens. `guardrail-builder` (`workflows/`, `global` bundle) turns a repeated agent mistake into enforcement, highest level first, with a rule-to-enforcer table in `AGENTS.md`. `performance-reviewer` gains `BENCHMARKS.md` (seven questions for vetting a measured number) and `token-economy` gains an attack-the-premise step before a third fix; `docs-architect`, `commit-author` and `narration-writer` point at `unslop`. All adapted from [pstack](https://github.com/cursor/plugins/tree/0b46ec399d55f2829e88822998f53b84944837d3/pstack) (MIT, Lauren Tan) at `cursor/plugins@0b46ec3`. Each skill that takes upstream text carries a footer pinned to a commit, a `LICENSE.upstream` and a row in `THIRD_PARTY_NOTICES.md`; the five skills adapted earlier (`tdd`, `grill-with-docs`, `improve-codebase-architecture`, `caveman`, `adhd-mode`) now ship theirs too (`caveman` with the upstream `NOTICE`), and `skill-builder` RECIPES section 9 documents the scheme. The skill count is now 72 (`AGENTS.md`, `gen-data.mjs`, `facts.ts`). Plan: [docs/plans/2026-11-20-adopt-pstack-skills.md](docs/plans/2026-11-20-adopt-pstack-skills.md).
- **`test-designer` 1.1.0 (new skill, to publish as `test-designer@v1.1.0`):** test-suite design that keeps logic tests (in-process, fakes for I/O, no network or real clock) apart from e2e tests (few, real boundaries, journeys only), one tier per file with its own command and CI job. Bans time-based waiting — `sleep`, fixed timeouts, elapsed-time asserts — in favour of an awaited signal, an injectable fake clock, or a condition poll bounded by one deadline; backoff is tested as the sequence of requested delays. Also covers readiness-gated e2e that owns its data, the test pyramid and CI order, redundancy pruning (prove each rule once at the lowest tier, drop tautological and near-duplicate tests) and a flake-triage ladder. `quality/`, no STACK.md; links `tdd` and the per-language architects for runner specifics.
- **Skills declare the tool permissions they need, and `rsk` reconciles them.** A skill lists them in its `allowed-tools` frontmatter (YAML block list or inline string); `rsk` parses and validates them (at most five, `Tool(specifier)` shape, no `Bash(*)` or leading wildcard), shows them in the install preview, and writes them only after consent — `--apply-permissions` for unattended runs, `--skip-permissions` to report only, and a piped or headless session never writes one. Claude Code applies the frontmatter itself, so nothing is written there; OpenCode gets `{action, resource, effect}` entries appended to `permissions` (last match wins, existing rules untouched), with `${CLAUDE_SKILL_DIR}` mapped to a glob because the client does not expand it. `rsk.lock` records each skill's declaration and the rules rsk actually wrote, so a version that adds an entry writes only that one, a version that drops one reports it once and leaves the rule until `rsk update --revoke-removed`, and `rsk uninstall` withdraws exactly what rsk granted while a rule another skill still needs stays. Design and verified behaviour: [docs/plans/2026-11-17-per-skill-permissions.md](docs/plans/2026-11-17-per-skill-permissions.md).
- **Six more Agent Skills clients.** `kimi` (Kimi Code), `droid` (Factory Droid), `gemini` (Gemini CLI), `qwen` (Qwen Code), `cursor` (Cursor CLI) and `amp` (Sourcegraph Amp) join Claude Code, Codex, OpenCode and Antigravity. All six read `.agents/skills` in both scopes, so `rsk new --for all` links each skill once for eight clients; only the global directory and the MCP file differ, and each adapter is a constructor plus its constants. Cursor gets the `"type": "stdio"` its schema requires, Amp's map is the literal dotted key `amp.mcpServers` with an existing `.amp/settings.jsonc` refused rather than shadowed, Kimi's global directory moves with `KIMI_CODE_HOME`, and Gemini and Qwen share their MCP config with hooks and permissions — so registration only re-encodes a file it just parsed, which matters because Qwen renames an unparseable `settings.json` to `.corrupted`. Every new registration is read-only until its approval behavior is verified. `--for` help, `rsk new`/`rsk init` prose and the `install_skills` schema now derive from `tool.Names()`, and `toolsFromFlag` builds `all` from `tool.All()`, so a registered adapter no longer needs a matching case in `cmd/rsk`. Crush, Goose and OpenHands are documented but not built ([roadmap](docs/plans/2026-11-12-agent-skills-client-roadmap.md), backlog `9krt4v`).
- **Google Antigravity is a skill and MCP target.** `rsk new --for antigravity` links skills into `.agents/skills/` — the directory Codex also reads, deduplicated by `ProjectSkillsDirs` — and `--mcp` writes `.agents/mcp_config.json` with the read-only server, preserving other servers and the file mode. Global skills go to `~/.gemini/config/skills/`, read by the Antigravity App, IDE and CLI; the adapter deliberately bypasses `internal.ConfigHome()` because `.gemini` is home-relative and Antigravity ignores XDG. `SyncPinned`/`RemovePinned` are no-ops: Antigravity discovers skills on demand and rsk never edits `AGENTS.md`. `clientHasMCP` and `mcpConfigName` gained the adapter, so `rsk sync` and `rsk new --mcp` preflight it, and a symlinked `.agents/` is refused. OUT of scope: the global `~/.gemini/config/mcp_config.json`, the CLI-only `~/.gemini/antigravity-cli/skills` and `~/.gemini/skills`, rules, custom agents, plugins and hooks. See [the plan](docs/plans/2026-11-12-antigravity-support.md).
- **Renames are resolvable: the registry aliases, `rsk` migrates.** `registry/index.json` now carries an `aliases` map and marks a renamed skill's old entry `deprecated` with its versions intact, so `rsk install <old>@<pinned>` still resolves and an old binary sees "outdated" rather than "gone". `rsk update` resolves the old name to the new one, rewrites `[skills]` and `pinned` in `rsk.mod`, the `name` in `rsk.lock`, removes the stale links and re-links the new names; `--global` re-points the machine-wide links; `--dry-run` writes nothing. `cmd/registry-remove` preserves the new fields. Design: [docs/designs/2026-11-11-skill-rename-aliases.md](docs/designs/2026-11-11-skill-rename-aliases.md).
- **A guard against a retired skill name coming back.** `registry/aliases.toml` records every retired name and its replacement; `internal/skill/names.go` enforces kebab-case, `directory == frontmatter name`, uniqueness, and rejects a retired name or any name containing one as a whole component (`hexagonal-arch-v2`). `go test ./...` (`task skills:check`) fails on a violation, and `cmd/generate-registry` refuses to publish one — so the ten renames in ADR 0002 cannot be undone by a later skill reusing an old name.
- **`rsk` warns when `.rsk/SKILLS.md` passes its token budget.** `digest.Measure` estimates what `Sync` would write and each digest's share without writing anything; `rsk pin`, both project install paths and `rsk update` (after it re-renders) print one stderr warning naming the three largest digests, and `rsk status` shows the size under its tables — muted inside the budget, a warning past it — leaving `--output json` untouched. This repo's own file is ~3046 tokens against the 2000-token budget, so the warning fires here until the digests are trimmed (`yg8j26`).
- **Further reading:** `design-patterns`, `hexagonal-arch`, `ddd-architect` and `code-design-refactor` (patch bumps) name the books and papers their ideas come from (Gang of Four, Cockburn, Evans and Vernon, Fowler). `tdd/DEEP_MODULES.md` now names John Ousterhout as the author of *A Philosophy of Software Design* (`tdd` 1.1.2; its credit footer also names the exact upstream skill).
- **`adhd-mode` 1.0.0 (new skill, to publish as `adhd-mode@v1.0.0`, `global` bundle):** reply shape for a reader with ADHD: next action first, numbered steps, restated state each turn, one next action at the end, minute-level estimates, matter-of-fact errors, lists capped at five per group (presentation only). Adapted from [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) (MIT, Ayoub Ghriss) with a section on composing with `caveman`, `token-economy`, `commit-author` and the harness. The skill count is now 67 (`AGENTS.md`, `gen-data.mjs`, `facts.ts`); `registry/index.json` is regenerated by CI on publish.
- **Credits:** `THIRD_PARTY_NOTICES.md` lists each adapted skill with its upstream path, author and license, and the README attribution table matches. `tdd`, `grill-with-docs` and `improve-codebase-architecture` (1.1.1) now link their exact upstream skill under [mattpocock/skills](https://github.com/mattpocock/skills) (MIT). `caveman` (1.1.1) was credited to `mattpocock/skills`, which has no such skill; it now credits [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) (Apache-2.0, Julius Brussee).
- **`explainer-architect` 1.1.0, `remotion-architect` 1.2.0, `narration-architect` 1.1.1:** timing from the audio. Scene length is `voice + lead-in + tail + hold` read from the audio manifest (`durations`), not typed seconds; items are cued to phrases and resolved from the measured voice; a clip scene has its voice cut into one audio per part of the clip, each starting with its part (a single voice over a 40 s clip ran 13 s ahead of the picture in one video). `remotion-architect` gains a section in `EXPLAINERS.md` on the manifest, cue resolution and clip parts.
- **Teaching-video detail files (unreleased skills, no version bump):** `manim-architect/TRAPS.md` (keeping objects across scenes, a worked number before a formula, a squared quantity drawn as a square, the draft sweep), `narration-architect/CONVERSATIONAL.md` (a conversational dial and offline-voice notes) and `explainer-architect/LEARNERS.md` (one worked number per concept, predict then reveal, a pointer to a tool as a switch). The SKILL.md and DIGEST.md files link to them.
- **`explainer-architect` 1.0.0 and `manim-architect` 1.0.0 (new skills, to publish as `explainer-architect@v1.0.0` and `manim-architect@v1.0.0`):** the teaching-video work, split by what changes for which reason. `explainer-architect` (frontend) is engine-independent: the drawing teaches and the formula sits beside it, one idea per scene, drawings cued to narration phrases with the measured speech rate, origin chips (source, textbook, derived, real run, illustration), a content file with a source per fact, v1/v2 and A/B versions that never overwrite a render, and a contact-sheet look check; `RECIPES.md` has the content file, the contact-sheet script and the cue and length formulas. `manim-architect` (frameworks) targets Manim Community 0.22.1: a base class that times scenes from the narration and writes a sections file, a cue helper, LaTeX helpers, morph shapes and not text, per-scene audio mux, draft and 1080p renders with output redirected; `STACK.md` pins the versions. The skill count is now 66 (`AGENTS.md`, `gen-data.mjs`, `facts.ts`); `registry/index.json` is regenerated by CI on publish.
- **`remotion-architect` 1.1.0 and `narration-architect` 1.1.0:** `remotion-architect` gains `EXPLAINERS.md` (scene kinds as a union with optional `a`/`b` variants, a `style` prop whose default is the old look, charts through the schema, embedding a Manim clip, render pitfalls) and points to the two new skills. `narration-architect` now says to measure the speech rate on the slowest scene with spoken words, to set it in the script (it times scenes and cues), and to lower a too-optimistic rate before cutting words; `scripts/narration_lint.py` prints the mean and slowest measured rate with `--audio-dir`.
- **`narration-architect` 1.0.0 (new skill, to publish as `narration-architect@v1.0.0`):** explainer-video narration and on-screen text in a controlled, STE-style English (about 80% of ASD-STE100; the skill never claims compliance and does not copy the specification). Narration is data in a script table; one idea per sentence, one word per meaning, a glossary with spoken forms, per-scene word budgets (`floor((seconds - lead-in - tail) * rate)`), an audio-length gate, Remotion `<Audio>` wiring and notes for silent Manim clips. `scripts/narration_lint.py` (stdlib) checks sentence length, contractions, unspeakable symbols, glossary terms, budgets and, with `--audio-dir`, the length of each audio file. Standalone; no `STACK.md`. Skill count is now 64; `registry/index.json` is regenerated by CI on publish.
- **`remotion-architect` 1.0.0 (new skill, to publish as `remotion-architect@v1.0.0`):** Remotion 4.0.542 programmatic video as React source. Compositions as pure functions of the frame, determinism rules (no CSS animation, `Math.random` or `Date.now`; `<Img>`, `@remotion/media` `<Video>`, `useDelayRender`), `interpolate`/`spring`, `Series`/`TransitionSeries` with the overlap arithmetic, fonts and `staticFile`, typed props with optional Zod and `calculateMetadata`, exact-version `@remotion/*` pinning, and local, SSR, Lambda and Player rendering, plus a Company License check. `RECIPES.md` carries the project skeleton, scenes, transitions, SSR, batch and Lambda recipes; `STACK.md` pins 4.0.542. The skill count is now 63 (`AGENTS.md`, `gen-data.mjs`, `facts.ts`); `registry/index.json` is regenerated by CI.
- **`wails-architect` 1.0.0 (new skill, published as `wails-architect@v1.0.0`):** Wails v3.1.0 on Go 1.27.x for a thin shell around an existing SPA. Own module, one asset handler (SPA fallback + same-origin API proxy, 502 on failure), **server-held session cookies** because WebKit ignores `Set-Cookie` on custom-scheme responses, per-OS window chrome (`--wails-draggable`, injected Linux controls, Mica, hidden-inset macOS), Android's bodiless-GET webview fixed by a `fetch` bridge plus system-bar insets, and the build/package/signed-AAB path with version-from-tag. `RECIPES.md` carries the jar, proxy, SPA handler, shim, insets patch, version script and Taskfile. The skill count is now 62 (`AGENTS.md`, `gen-data.mjs`, `facts.ts`).
- **`backend-performance-architect` 1.0.0 (new skill, published as `backend-performance-architect@v1.0.0`):** an impact-ordered playbook for backend latency and throughput — remove work (cache layers, invalidation, precompute, queue/outbox), query and index shape, fewer and parallel hops, tail-latency controls (deadlines, retry budgets, backpressure, load shedding, single-flight), then transport and allocation work. `RECIPES.md` carries the measurement commands (`EXPLAIN (ANALYZE, BUFFERS)`, `pg_stat_statements`, pprof, `benchstat`), Postgres index/pool/cursor patterns, cache and admission-control snippets, and the Go transport decision table — unary vs server-stream vs bidi, `h2c`, and `fasthttp` as an isolated listener with what it costs. Pairs with `performance-reviewer`, which keeps the findings report. The skill count is now 61 (`AGENTS.md`, `gen-data.mjs`, `facts.ts`).
- **Landing page deploy tooling, deployed at `rsk.ralva.dev`:** `site/public/_headers`, a 1200x630 social card (`og.png`, from `site/scripts/og.mjs`) with `og:image` and `summary_large_image`, `site/wrangler.jsonc`, `task site:deploy` and `.github/workflows/deploy-site.yml` (manual dispatch) for the Cloudflare Worker `ralvaskills` (static assets, `wrangler deploy`). Hostnames are configuration, not code: the public host is `SITE_HOST` (`site/.env` or the repository variable of the same name), which `site/scripts/deploy.mjs` binds as the custom domain, and the build derives `SITE_URL` (canonical, `og:url`, `og:image`) from it; the registry host the page names is `VITE_REGISTRY_HOST` (`REGISTRY_HOST` in CI) and the build fails without it. The Cloudflare API token is read by reference (`CLOUDFLARE_API_TOKEN_FILE`, a 0600 file outside the repo) and `site/.env` is loaded from the task's directory. The `theme-color` metas match Teal & Sand. Setup that only the owner can do is listed in `docs/backlog/pending/q8t3s4-*`.
- **`mockup-architect` 1.0.0 (new skill, published as `mockup-architect@v1.0.0`):** mockups as self-contained HTML in dated folders, with the shared preview bar (`assets/pv-bar.css`, `pv-bar.js`, `example.html`): palette, corners, accent and mark variants held in `data-*` attributes, `localStorage` and `?query`. The skill count is now 59 (`AGENTS.md`, `gen-data.mjs`, `facts.ts`).
- **`token-economy` 1.0.0 (new skill, `global` bundle, published as `token-economy@v1.0.0`; 1.1.0 followed):** where tokens go in a coding-agent session, an always-on rules block for `AGENTS.md`, subagent exploration with model and effort routing, escalation by subagent or handoff session, guidance for cheap models such as DeepSeek V4.1 Flash, and setup for context-mode, RTK and CodeGraph in Claude Code and OpenCode. `RECIPES.md` also covers caveman-style subagent reports and a setup-repo pattern (idempotent `task install` / `task check`). `scripts/audit.sh` reports missing tools, the size of the instructions that load on every session (following `@imports`), whole `SKILL.md` files loaded at start, and MCP server counts. `scripts/session-usage.py` sums a Claude Code session's transcripts (cache reads and writes per TTL, output, thinking, largest context, per subagent) and the characters each hook injected. `GUARDRAILS.md` covers cache TTL settings, the fork switch, a context ceiling, scoped deny rules and hook patterns; `TOOLS.md` the tools' own side effects, including CodeGraph's prompt hook. Workers on a cheaper model take mechanical refactors, checklist audits and repetitive loops. Adds one to the skill count (`AGENTS.md`, `gen-data.mjs`, `facts.ts`).
- **Landing page footer:** the family credit, the hexagon `FamilyMark` and "A ralvarez-ai product". Design notes: `docs/designs/2026-11-05-family-chrome-and-mockup-bar.md`.
- **Landing page (`site/`):** a React 19 + TypeScript (strict) + Vite 8 site, built with pnpm 11, prerendered and hydrated, that presents rsk from the repository's own data. It started as `web/` and was renamed to `site/`; older docs still say `web/`.
  - **Design:** four directions and a combined proposal live in `mockups/ui-proposals/2026-11-04/` (with review screenshots and contact sheets); the decisions, flags and eight review rounds are in `docs/designs/2026-11-04-ralvaskills-landing-page.md`. The page uses the family theme and scroll kit, and a rail and a nav that follows the current section.
  - **Data:** `scripts/gen-data.mjs` derives every number, the catalogue, the bundles, the commands and the tools from the registry, `skills/**`, the Go sources and the git tags before each dev run and build, and fails when the tree drifts from the counts the page states. Nothing under `skills/**` or `registry/**` is read at runtime.
  - **Rendering:** the build prerenders one document, so the page reads with JavaScript off and for search engines, then hydrates. The page is split into sections, components (`Header`, `Rail`, `Footer`, `Manifest`, and primitives such as `CodeRegion`, `CopyBlock`, `Panel`) and a layered stylesheet set, documented in `site/README.md`.
  - **Gate:** `scripts/verify.mjs` checks axe in eight combinations, overflow, reveals, count-ups, both hero films, the rail and nav highlight, style wiring and the JavaScript-off render. `scripts/compare*.mjs` plus `compare-diff.py` and `compare-states.py` compare screenshots, animations, behaviour and hover, focus and open states against the mockup at a strict threshold (`MOCK=` points them at another proposal). This found what still captures at a loose threshold hid: neither film started, the rail was hidden by a later stylesheet and the nav never marked the current section.
  - **Palette:** Ember (warm paper, vermilion for rsk, amber for what is typed) with a teal `--human` role for what the person approves. It deviates from `@ralvarez-ts/tokens` on purpose, in a documented layer at the end of `tokens.css`. Four proposals (Ember, Aurora, Signal, Ember with a counterpoint) were generated with a WCAG-validating script (`mockups/.../_tools/palettes.py`) and a viewer; all pass axe in 20 combinations.
  - **Tooling and CI:** Biome lints and formats the sources. The `Check site` workflow runs install, lint, build and the gate on pull requests and on `main` (paths `site/**`, the registry, `skills/**` and the Go sources it reads), and `task ci:local` runs it locally with `act`. Tasks are `site:install`, `site:dev`, `site:build` and `site:check`.
  - **Not done yet:** `Check site` fails at install until the `NODE_AUTH_TOKEN` secret (read access to GitHub Packages) exists, so the rename is unproven in CI; the page is deployed at `rsk.ralva.dev`, but the sample content is not yet real captures. The open items are in `docs/backlog/`.
- **codebase-hygiene-reviewer:** new skill (1.0.0) for evidence-based declutter audits: dead code, unused exports per consumer, duplication and oversized files. It only proposes changes and writes its report outside the repo.

### Changed
- **Qualified skill references and v2 manifests** (phase 0b of the [private and remote sources design](docs/designs/2026-11-21-private-and-remote-skill-sources.md)). `rsk install @owner/repo/name` resolves in exactly the named source, which is the way out of the new ambiguity error; `@ralvarezdev/ralvaskills` is accepted as an alias of `@ralvarez-ai/ralvaskills` and normalised. An official skill is now keyed `@anthropics/skills/<name>` in `rsk.mod` and `rsk.lock`, and the lock records each skill's source identity and transport. Those files become **version 2** only when such a skill is installed: a project with registry skills only keeps writing version 1, byte for byte, and `schema.Check` now accepts every version up to the newest one a build reads. An older `rsk` refuses a version 2 file with its "upgrade rsk" message, so a project that already uses an official skill moves to v2 the first time it installs one or the lock is rewritten (26 of 164 lock files on the author's machine). Names stay bare in memory, so no command reading the manifests changes.
- **Skill sources are built through one factory and a chain** ([ADR 0003](docs/adr/0003-source-chain-and-reference-grammar.md), phase 0a of the [private and remote sources design](docs/designs/2026-11-21-private-and-remote-skill-sources.md)). `source.New` and `source.Chain` replace the call sites that constructed the registry, local and official sources by hand, and the concrete constructors are unexported. A bare name is looked up in every source: a name two sources provide is now an error naming both, where the registry used to win over the official cache silently (no name overlaps today), and a source that fails fails the lookup. No schema, flag or output changes.
- **`mcp-architect` 2.5.0: the tool list is a budget, not an API mirror.** New §3c and [RECIPES §14](skills/protocols/mcp-architect/RECIPES.md) price the surface (~1k tokens per tool with real schemas, 50–80 per resource listing, content paid on read), give the merge ladder (a read another read answers, replace-all over a tiny config list, analytics as aggregate keys, a parent sub-resource, a lifecycle pair, a second source for an existing `diff`/`apply`), and name what never merges (read-only with destructive, per-entity CRUD into one generic write). Splitting stays additive: one server graph built once, one path per domain, one auth chain, one shared caller-keyed state; past ~20 tools a catalog plus tests assert group == catalog, disjoint groups, declared hints and instructions that cite only their own tools. Resources are the cheap half (no schema) but stay additive until clients read them. The audit procedure, measurement commands, merge checklist, Go `Register`/group/`mux` skeleton and thresholds live in RECIPES; description and digest updated, `docs/TOKEN_COUNTS.md` regenerated.
- **One JSON adapter covers every `mcpServers` client.** `internal/tool/json.go` replaces the per-client MCP registration with `jsonAdapter{id, skillsDir, projectDir, mcp}` and `jsonMCPConfig{file, key, server, alternate}`; `Register`/`Unregister` reuse the existing `registerMCPServer`/`removeMCPServer`, so idempotence, conflict refusal, atomic writes and mode preservation live in one place. Claude Code's `.mcp.json` moved onto the same path and `mcpConfigName`/`clientHasMCP` go through a `jsonMCPProvider` interface, so a JSON client needs no case in `mcp.go`. Antigravity's adapter fell from 127 lines to 33. Detection and preflight naming now go through a `jsonMCPProvider`/`mcpRecognizer` pair, so `mcp.go` is 243 lines of engine and each client keeps its layout in its own file (`claude_mcp.go`, `opencode_mcp.go`, Codex in `codex.go`); `registerMCPServer` takes the legacy shapes a caller accepts instead of comparing against OpenCode's key.
- **Ten skill descriptions are shorter, and the `global` baseline fits its budget.** The 17 always-loaded global descriptions cost 1867 tokens against a 1500 limit — `token-economy` alone was 230 a turn, the most expensive line in every session. Ten were rewritten to the same what-and-when in fewer words: `token-economy` 230 → 73, `rsk-guide` 199 → 71, `repo-tooling-architect` 136 → 81, `adhd-mode` 127 → 75, `design-patterns` 122 → 65, `feature-planner` 114 → 66, `grill-with-docs` 104 → 63, `hexagonal-architecture` 101 → 71, `improve-codebase-architecture` 97 → 60, `code-design-refactor` 96 → 60. The baseline is now **1226 / 1500 (`ok`)** and every bundle fits the 2200 session budget (worst: `nethttp` 1839), where seven were over. Only the `description:` line and a patch bump changed; the enumerations, credits and option lists the cuts removed stay in the bodies. `docs/TOKEN_COUNTS.md` regenerated.
- **Digest trim, and a band instead of a flat 500-token target (`go-architect` 1.20.2, `backend-performance-architect` 1.0.2, `repo-tooling-architect` 1.6.2, `wails-architect` 1.0.2).** Prose only: justification clauses, examples and enumerations the body already holds are gone, and no rule left any digest. `go-architect` 955 → 877 tokens, `backend-performance-architect` 790 → 751, `repo-tooling-architect` 772 → 730, `wails-architect` 756 → 750. Measuring the catalogue showed why a flat 500 was unreachable: 1,178 always-on rules across ~36k tokens, 26–42 tokens per rule, so a 500-token digest holds 12–21 rules and `go-architect` would have to drop 14 of its 29. The design now states a 500 target with a 500–750 band and records `go-architect` at 877 as the ceiling (`docs/designs/2026-11-06-skill-digests-and-skills-md.md`). The catalogue ends at 23 digests at or under 500, 41 inside the band, and that one above it.
- **`skill-builder` 1.2.0: the naming rules ADR 0002 settled, in the skill that scaffolds names.** The suffix table gains the role split the review produced (`-designer`, `-writer`, `-format` and what each delivers), and `-architect` now requires a stack or protocol prefix — no stack, no suffix. A published name is the registry key, so a rename needs an ADR plus one `[aliases]` entry in `registry/aliases.toml`, in the commit that renames the directory. The checklist and the always-on digest point at `internal/skill/names.go` and `task skills:check`, so an illegal, duplicated, mismatched or retired name fails the scaffold before it can publish; the one-skill `-arch` row is gone, and the invocation example no longer models "I want to add a `<topic>-architect`".
- **Digest audit across 27 skills (patch bumps).** Every `DIGEST.md` was read against its `SKILL.md` and the files a rule depends on, and 29 defects were fixed in 26 of them: 13 rules worded stronger than the body, 10 omitted hard constraints, 3 misleading paths, none invented. Examples: `cli-tool-architect` says "at most two positional args" where the body allows "most cases"; `backend-performance-architect` indexes "every FK" where the body exempts one a composite index already covers; `mcp-architect` gains the `server/discover` MUST; `commit-author` gains the harness-trailer rule; `landing-page-designer` and `uru-thesis-defense-architect` pointed at paths that do not exist. `go-architect` was also trimmed from 43 to 40 lines. Bumps are patch releases (`go-architect` 1.20.1, `mcp-architect` 2.4.1, `rsk-guide` 0.5.2 and 24 more). Findings per skill: `docs/reviews/2026-11-11-digest-audit.md`; method: `docs/plans/2026-11-11-digest-audit.md`. Published the same day as 27 patch releases, with 110 consumer projects refreshed.
- **Ten skills are renamed, each a MAJOR release, and the registry redirects the old names.** [ADR 0001](docs/adr/0001-keep-the-architect-skill-suffix.md) recorded the naming audit; [ADR 0002](docs/adr/0002-rename-ten-skills-with-registry-aliases.md) supersedes it after the review read every body and separated "names a role it does not play" from "less precise than `-standards`". The ten, old → new: `narration-architect` → `narration-writer` 2.0.0, `explainer-architect` → `explainer-designer` 2.0.0, `website-concept-architect` → `website-concept-designer` 2.0.0, `demo-presentation-architect` → `demo-deck-designer` 2.0.0, `demo-script-architect` → `demo-script-designer` 2.0.0, `ml-conference-paper-architect` → `ml-paper-format` 2.0.0, `uru-scientific-paper-architect` → `uru-paper-format` 2.0.0, `uru-thesis-architect` → `uru-thesis-writer` 1.0.0, `uru-thesis-defense-architect` → `uru-thesis-defense-designer` 2.0.0, `hexagonal-arch` → `hexagonal-architecture` 2.0.0. `registry/aliases.toml` carries the ten aliases in the same commit, `registry/index.json` moves to version 2 with each old name kept as `deprecated` at its last version, both `hexagonal-arch` lines move in the `global` and `llm-app` bundles, and the specification drops its one-skill `-arch` row. `rsk update` rewrites `rsk.mod`/`rsk.lock` and re-points the links, so no consumer edits a file by hand; a project pinned to `hexagonal-arch@1.2.1` keeps installing it, then moves to `2.0.0` on the next update. The other 57 names stay — the fifteen `-standards` candidates are recorded with their ideal name in [the review](docs/reviews/2026-11-11-skill-naming-review.md) — and the spec now requires a stack or protocol prefix on any new `-architect`. Skill count is unchanged at 67. Mechanism and rollout: [the design](docs/designs/2026-11-11-skill-rename-aliases.md).
- **`manim-architect` 1.2.0: timing from the audio.** RECIPES section 7 gives the base-class change: scene length is `lead-in + measured voice + tail + hold` and cue time is the phrase's share of the measured audio minus a short early offset, both read from the audio manifest; a clip with several parts gets one audio per part. Matches `explainer-architect` 1.1.0 and `remotion-architect` 1.2.0 on the Manim side.

- **`manim-architect` 1.1.0: contact sheet script and the library's own tools.** `scripts/contact_sheet.py` (stdlib and ffmpeg) turns a video and its sections file into one labelled image, a frame at 85% of every scene, one sheet per version, so a version is reviewed without playing it; it also tiles a frame every N seconds when there is no sections file. `FRAMEWORK.md` covers what Manim itself offers: scene classes (`MovingCameraScene`, `ZoomedScene`, `ThreeDScene`), isolated formula parts and `TransformMatching*`, graph and data mobjects, animation families and `ValueTracker` with `always_redraw`, the built-in `next_section` / `--save_sections` and `add_sound`, CLI flags (`-s`, `-n`, `-a`, `--disable_caching`) and an in-scene end-frame snapshot.

- **`go-architect` 1.19.0: no root layer buckets.** `internal/app`, `internal/application`, `internal/services`, `internal/core`, `internal/domain` and `internal/shared` name a category, not the work, and every package inside ends one level deeper for no gain. Name packages for what they do and let `internal/` be the privacy boundary; a layer folder belongs inside a feature, not above unrelated contexts. The survey evidence is in `LAYOUTS.md`: Grafana groups application services under `pkg/services/<domain>`, Gitea uses `services/`, and Argo CD, Prometheus, Vault, etcd, Tailscale and Moby name the domain or the role, none an `application/` or `app/` layer.

- **`go-architect` 1.18.0: adapter names.** A context's adapters are named by role and protocol, one axis per level: `postgres/` for the store, `client/<protocol>/` for outbound (`client/rest`, `client/grpc`), and `<protocol>/` at the context root for inbound handler packages (`mcp/`, later `rest/`, `grpc/`). `remote/`, `transport/` and `handler/` folders are rejected with the reason each one lies (a second word for client, a server the package does not own, and a Kubernetes subpackage read as a per-resource one). Servers stay app-level (`internal/api`, `internal/grpcserver`, `internal/<mcp>`), `rpc` names an in-house RPC layer while stock gRPC is `grpc`, single-context apps keep `transport/<protocol>`, and `pkg/` exists only when an external module imports it. The evidence is the etcd/Vault/Consul/Nomad/Prometheus/Grafana/Kubernetes trees.

- **go-architect:** package naming follows Go's own guidance — a package is named for what it provides, and `shared`, `common`, `types` and `model` join `util`/`helpers` as catch-alls. Adds the single-module shared-vocabulary rule (one tiny top-level package for cross-context values and pure rules: `money`, `permission` or the domain word, not a bucket; split it when it grows unrelated clusters) and the port-signature rule (a port may not name a sibling context's exported type; enforce it with an AST test, not only the import rank test). `DIGEST.md` carries both as always-on rules.
- **Breaking:** the module path is `go.ralva.dev/ralvaskills/v3` (was `github.com/ralvarezdev/ralvaskills/v3`); every import changes, and so does the `go install` path. The Go libraries it requires moved to `go.ralva.dev` too. Releases up to v3.x keep the old path.
- **The skill registry moves to `skills.ralva.dev`:** GitHub Pages serves the index under that host (the publish workflow is unchanged, so every skill version still appears on its own) and `skills.ralvarez.dev` stays alive as a 301 Redirect Rule to it. No Worker is involved in the registry path. The CLI side is in v3.6.0 below.

- **Landing page palette: Teal & Sand replaces Ember.** Deep teal on warm sand with a coral `--human` for the lines the person owns, chosen from `mockups/ui-proposals/2026-11-06/palettes-round-2.html` (seven candidates, WCAG 2.2 AA checked by `_tools/palettes2.py`). The layer at the end of `site/src/styles/tokens.css`, the terminal surface and the favicon are updated; `task site:check` passes. Focus rings, `forced-colors` and the wordmark decision are open in `docs/backlog/pending/5swee6-*`.
- **Go skills and this repo target Go 1.27.3.** `go-architect`, `gin-architect`, `nethttp-architect`, `hugo-architect`, `mcp-architect`, `go-library-builder` (its `go.mod` line, `STACK.md` and `assets/mise.toml`, previously 1.26) and the examples in `docker-architect`, `ci-cd-architect`, `cli-tool-architect`, `repo-tooling-architect` and `skill-builder` now say 1.27.3; `go.mod`, `mise.toml` and `.golangci.doccheck.yml` of this repo too. Statements about when a Go feature arrived (1.26 `goroutineleak`, `go fix`) are unchanged, and the per-module table in `go-house-libs` still records what each released module declares (1.27.1 or 1.27.2).
- **`demo-script-architect` and `demo-presentation-architect` move from `personal/` to `frontend/`.** They are generic, other published skills (`website-concept-architect`, `latex-architect`, `ml-conference-paper-architect`, `reveal-js-architect`) link to them, and those links dangled for anyone without `--include personal`. They are now installable like any other skill; links, the README and the specification are updated.
- **All 59 published skills get a minor version bump** (`mockup-architect` is new and keeps 1.0.0). Each gains a `DIGEST.md` (at most 40 lines of always-on rules, drafted extract-only and audited on a sample) that nothing consumes until `rsk` generates `.rsk/SKILLS.md` from the pinned skills, see `docs/designs/2026-11-06-skill-digests-and-skills-md.md`. Most skills also lost duplicated or verbose text, and several moved bulk examples and tables into `RECIPES.md` or `REFERENCE.md` with a pointer left behind (largest: `repo-tooling-architect` 403 to 245 lines, `go-architect` 252 to 181, `website-concept-architect` 211 to 161); the findings and the leftover content bugs are in `docs/reviews/2026-11-06-skill-digests-and-compaction.md`. The registry index was regenerated and these versions were published.
- **go-architect** (1.15.0): adds the external program behind a port (a subprocess CLI or vendor SDK): the domain owns the request and result types and a one-method port, the adapter reports through an event sink, a fake is the second adapter, and `RECIPES.md` has the worked code.
- **rsk-guide** (0.5.1): describes the generated `.rsk/SKILLS.md`: pinning loads a skill's digest, not its body, `.rsk/SKILLS.md` is committed with the rest of `.rsk/`, and the pinned set should stay small.
- **rsk-guide** (0.4.2): the `.rsk/` tree no longer shows a `skills/` folder that the CLI never creates (installed skills are symlinks in `.claude/skills/`, shared with OpenCode), and the commit guidance says to track `rsk.mod`, `rsk.lock` and `.rsk/CLAUDE.md`. The stale `.rsk/skills/` mentions in the `install`, `uninstall` and `pin` help and in the OpenCode tool comments are gone, along with the unused `ProjectSkillsPrefix` constant.

- **docs-architect** (1.1.0): `BACKLOG.md` documents the second layout — `project.md` plus one file per item under `pending/`, `active/`, `done/` and `archive/`, with the id in the filename, the item frontmatter (`title`, `priority`, `section`, `topics`, `blocked_by`, `related`, `resolution`), transitions as renames, and the conversion from a list (state mapping, trackers in tables, the `rdk migrate` command). `FRONTMATTER.md` gains both backlog schemas, `TEMPLATES.md` the `project.md` and item templates, and `MIGRATION.md` the layout decision. The linter understands both layouts: it validates `project.md` and the item files (id in the name, schema, section against `sections`, `resolution` only in `archive/`), skips list size limits in an item-layout backlog, and no longer reads `<project>#<id>` in `related` as a path.

- **go-architect** (1.13.2): rule 7 now offers both routes for the frontend build — copy `dist` into an embed dir, or give `frontend/` its own module with `embed.go` (which also keeps `go build ./...` out of `node_modules`) — and asks for the choice to be recorded instead of forbidding the second one.
- **go-architect** (1.13.1): the app-repo rule for binaries no longer requires `internal/<binary>` to exist for every `cmd/<binary>` — a shared `internal/bootstrap` (or a named root such as `internal/api`) is allowed, matching the cross-cutting composition-root rule. The review checklist asks the same.
- **go-architect** (1.13.0): adds the app-repo shape for a Go module with a SPA to `LAYOUTS.md` — `backend/` module root, module path matching its directory, `cmd/<binary>` paired with `internal/<binary>`, operational dirs at the root only, contracts as the source of truth with generated artefacts under `internal/`, the documented route from the frontend build to the binary, and the adapter-never-imports-another-adapter's-SDK rule — plus the frontend-directory naming table (`frontend/`, `web/`, `ui/`, product-named, `web_src/`), five review-checklist items and the module-boundary step in the migration order. The new description mentions the repo-shape case so the skill triggers on layout questions.
- **codebase-hygiene-reviewer** (1.1.0): adds a `jscpd` recipe for duplication across modules and in non-code files; `dupl` stays the single-module Go tool.
- **go-architect** (1.11.0): the dead-code guidance now covers shared libraries with several consumers.
- **react-architect** (1.1.0): adds `tsc --noEmit` and `knip` as static checks.
- **improve-codebase-architecture** (1.1.0): gathers hygiene evidence before exploring.
- The docs now live in typed folders with frontmatter, and `AGENTS.md` is imported from `CLAUDE.md`.

### Removed
- **The seven `personal/` skills moved to a private repository.** `go-house-libs`, `go-library-builder`, `pi-iteration-workflow`, `uru-paper-format`, `uru-thesis-defense-designer`, `uru-thesis-reviewer` and `uru-thesis-writer` are no longer in `skills/`, the README or the live catalogue (72 skills becomes 65). Their `registry/index.json` entries were first marked `deprecated` and are now removed (the index goes from 82 skills to 72, the three `uru-*` retirement entries below included); the release tarballs stay on GitHub Releases and R2, but a lock that restores through the index, such as `uns-platform`'s, needs the private source `ralvarezdev/skills` registered first. The three `uru-*` retirement aliases (`uru-scientific-paper-architect`, `uru-thesis-architect`, `uru-thesis-defense-architect`) are dropped from `registry/aliases.toml` and the index, so those old names no longer redirect and may be reused. They were public before this change, so earlier git history, index versions and tarballs still hold their content.

### Fixed
- **A versionless skill digests as its description.** `digest.Load` read the frontmatter through a function that requires a version, so an official or git skill (neither declares one) was written into `.rsk/SKILLS.md` as "no digest, and not readable here; is it installed?" instead of its description, and the new pin confirmation showed the same line. It now reads the frontmatter leniently; a skill that is not installed still says so. A project that pins an official skill gets its description on the next `rsk sync` or `rsk update`.
- **Symlink refusals name the target.** `linkTarget` called `os.Readlink` on the file's base name rather than its path, so every refusal printed `→ unknown` — the one piece of information that tells you where the link points. It takes the path now, and `refuseIfLink`/`refuseIfLinkDir` share one core so the wording no longer tells a Kimi or Antigravity user to "point CLAUDE.md at a real file".
- **The landing page's data script counted deprecated registry entries as skills.** `site/scripts/gen-data.mjs` asserted `Object.keys(index).length === 67`, which broke the moment the rename added ten `deprecated` entries to the index (77 keys): `task site:check` and the page build failed on `main` with `expected 67 skills, found 67`, a message that hid the real mismatch. It now compares against the live entries only, and prints both counts when it fails.
- **`task` was unusable in this repo; it is now pinned.** `mise.toml` gained `task = "3.54.0"`. With no pin the shim fell back to `/usr/bin/task` 3.4.2, which cannot parse this Taskfile, so `task --list` and every task printed `No matches.` and the gates had been run as bare commands by hand for days (`golangci-lint run --config .golangci.yml ./...`, `go test ./internal/skill/`, the site chain). `task lint`, `task skills:check`, `task tokens` and `task site:check` run as documented again.

- **`rsk update` now regenerates `.rsk/SKILLS.md`.** A pull replaced a pinned skill's linked `DIGEST.md` but left the generated index (the file the tool adapters import) holding the previous rules until the next `rsk pin` or `rsk install`; both the local and registry paths now re-render it after the lock bump, warning rather than failing when it cannot be written.
- **website-concept-architect** (1.0.1): the sample wireframe now uses a generic example instead of personal project details.
- `rsk new` no longer glues `@.rsk/CLAUDE.md` onto the last line of a `CLAUDE.md` that lacks a trailing newline.

- **go-architect** (1.13.3): `assets/check-no-anonymous-interfaces/main.go` now passes the repo's own `task lint` — named constant instead of the magic `1024`, no shadowed `ok`, an explicit `//nolint:reassign` for `flag.Usage`, and a named hint string so `golines` can format it. The checker's output and exit codes are unchanged.
- **`task tokens` now writes the docs frontmatter.** `docs/TOKEN_COUNTS.md` was the docs linter's last error — a generated page with no `status`, `project`, `date` or `related` — so `cmd/count-tokens/render.go` emits that block above the title and takes `date` from the day the header already prints, computed once, which keeps a same-day regeneration byte-identical. `docs_lint docs` reports 0 errors across 111 docs.

# CLI releases

## v3.10.1 (2026-11-22)

A refactor release: no command, flag, output or file format changes. Output of `catalog`, `tools`, `new`, `status`, `list`, `install` and `update` was compared with v3.10.0 on project copies, step by step, and matched byte for byte (the generated `AGENTS.md` title aside, which is the directory name).

### Changed
- **`cmd/rsk` holds less logic ([ADR 0004](docs/adr/0004-cmd-rsk-is-wiring-and-internal-never-imports-cobra.md)).** The logic of six commands moved into `internal/`, which returns plain structs and notices that `cmd/rsk` renders: `internal/catalog` (`List`, `BundleRows`), `internal/tool` (the `tools allow|deny|remove|list` rules), the new `internal/project` (`rsk new`) and `internal/status`, `internal/install` (`CheckNoPersonal`, `ResolveFromMod`; six pass-through wrappers removed) and `internal/update` (registry, git and lock planning). `skill.DetectSource` and `skill.ParseGitLink` moved into `internal/skill`. The six command files shrank from 3049 to 2173 lines; the local-clone update path and the permission-aware lock bump stay in `cmd/rsk`.
- **`internal/` never imports cobra**, except `cmdx` and `ui`. A `depguard` rule in `.golangci.yml` enforces it.
- **The registry host in the docs is `skills.ralva.dev`.** `skills.ralvarez.dev` only redirects to it. The stale root `CNAME` file is removed.

## v3.10.0 (2026-11-22)

Skills can now come from git repositories and directories as well as the hosted registry and `anthropics/skills`, with a per-machine trust gate. The entries under Unreleased above, from "Private sources and the local overlay" down to "`rsk source`", describe each piece in full.

### Added
- **Git and path sources, `rsk source` and trust.** `rsk source add|list|remove|test|scan|trust|untrust` declares sources in `~/.config/rsk/sources.json`. A git source is registered untrusted and nothing is contacted until the user runs `rsk source trust` in a terminal; a grant is keyed by identity and URL. Git is reached with the user's own SSH key or credential helper: rsk stores no credential. A hardened git runner accepts only `ssh://`, `https://` and `git@host:path`, never prompts, and scrubs credentials from errors.
- **A reference grammar.** `@owner/repo/name[@version]` resolves in exactly that source; a bare name must exist in exactly one source and fails if two have it or one cannot be consulted. `rsk resolve <ref>` explains the outcome.
- **Implicit sources and `--from`.** `rsk install @owner/repo/name` for an unregistered GitHub source shows the SSH and HTTPS URLs and asks, and only a person at a terminal can answer (`--yes` does not); CI passes `--trust @owner/repo` for one run. `--save` registers it untrusted. `rsk install --from <dir>` is a one-off. `rsk sync --trust` restores a lock naming an unregistered source.
- **Locks that name their source.** Installing from a git source records url, commit, tree and path; `rsk sync` restores at the locked commit and checks the tree, and `rsk update` compares tree ids.
- **Nine MCP tools.** `list_sources`, `test_source`, `scan_source`, `resolve_reference`, `add_source` and `remove_source` join `project_profile`, `search_skills` and `install_skills`. No tool can trust a source or take a secret.
- **Pin confirmation.** Pinning a skill from any source but the default registry shows the text that lands in `.rsk/SKILLS.md` and asks.
- **Private sources.** `rsk source add --private` keeps a source out of `rsk catalog` (unless `--include private`) and out of the MCP server entirely. Skills installed from it are recorded in gitignored `.rsk/rsk.local.mod` and `.rsk/rsk.local.lock` and pinned through `.rsk/SKILLS.local.md`, which Claude Code (through `CLAUDE.local.md`) and OpenCode load; none of it reaches a committed file, and `--shared` opts in to the committed ones for a project that is itself private. A teammate without the local files sees a clean project.
- **`rsk source scan`.** A dry run over a directory or a registered, trusted repository: the skills it would provide, what is left out and why, names two directories claim (which make resolving the source fail), and frontmatter problems.

### Changed
- **Migration: manifests become v2 when needed.** A project's `rsk.mod` and `rsk.lock` are written as v2 the first time it installs a skill from a non-default source, which includes an official one. An older `rsk` refuses a v2 file with "upgrade rsk", so move the pinned `rsk` version in `mise.toml` before running `rsk update` or `rsk install` on a project that uses official skills. Existing official links keep working and are re-pointed by the next `rsk update`.
- **Official skills come through the git transport.** `anthropics/skills` is the one built-in git source; an unreachable official source now fails a bare-name lookup instead of being skipped.
- **Bare names fail closed.** A name two sources provide is an error naming both, where the registry used to win silently.
- **A flag-parse failure exits `2`** instead of `1`, and `--version` prints the shared line.

### Fixed
- **A versionless skill digests as its description** instead of "no digest, and not readable here".

## v3.9.1 (2026-11-12)

### Fixed
- **`rsk sync` restores official skills and upgrades legacy OpenCode v2 entries.** Official-source skills have no version in their frontmatter, so their `rsk.lock` entry is versionless; sync treated that as an invalid lock and refused every project that used one. It now resolves them from the official cache the same way install does. OpenCode v2 configs whose `mcp.servers.rsk` was written in the older v1 shape (with `enabled`, and before v3.9.0 without `--read-only`) are upgraded in place instead of reported as a conflict, while a genuinely user-owned entry is still refused.

## v3.9.0 (2026-11-12)

### Added
- **`rsk sync` reconciles a project from its lockfile.** It restores missing skill links for every tool selected in `rsk.mod` using the exact cached versions in `rsk.lock`, refreshes pinned instructions and `.rsk/SKILLS.md`, and leaves both manifests byte-for-byte unchanged. `--dry-run` previews the plan. It refuses a link that points at another version or a user-owned path, reports missing, duplicate, or malformed lock entries instead of guessing, and a second run is a no-op. Registry, local-clone, and official sources are all resolved from their locked versions.

### Changed
- **MCP synchronization is guarded.** `rsk sync` touches MCP configuration only when an rsk server is already registered; `--mcp` adds one and `--mcp=false` skips it. Before writing anything, it preflights every selected client and requires an `rsk` on `PATH` that supports `mcp --read-only`, so Codex and OpenCode never get a registration their binary cannot serve. A pre-v2 OpenCode entry is upgraded in place, and alternate OpenCode config files are refused rather than edited.

## v3.8.0 (2026-11-12)

### Changed
- **Shared Go constants:** tool skill directories, atomic-write patterns, skill frontmatter markers, and repeated cancellation text use named constants across the CLI and generators. Codex adapter functions use multi-line bodies, and `task lint` checks for one-line function bodies.
- **Native skill directories:** Codex is available as an rsk target and uses `.agents/skills/`; OpenCode project installs now use `.opencode/skills/`. Existing projects can run `rsk new --for all` and `rsk install` to link their skills into the new targets. Codex discovers skills on demand; automatic pinned digests remain unsupported.
- **MCP registration:** Codex uses a managed project TOML block. Codex and OpenCode register a read-only server until their install approval behavior is verified; Claude retains its existing install tool. Registration refuses conflicting or symlinked config files.

## v3.7.1 (2026-11-12)
### Fixed
- **`rsk update` repairs a lock that fell behind the links.** It decided whether a skill was current from the `.claude/skills` symlink alone, so a `rsk.lock` left behind by a restored file or an aborted update never repaired itself — and the digest re-render that hangs off an applied update never ran either. It now reads the project lock and treats a skill as outdated when either the link or the lock disagrees with the registry's latest; a bare `rsk update` also checks lock entries whose link went missing, while a named update stays scoped to the names given.

## v3.7.0 (2026-11-12)
### Added
- **Alias-aware updates.** `registry/index.json` carries an `aliases` map and marks a renamed skill's old entry `deprecated` with its versions intact, so `rsk install <old>@<pinned>` still resolves and an older binary sees "outdated" rather than "gone". `rsk update` resolves a retired name to its replacement, rewrites `[skills]` and `pinned` in `rsk.mod` and `name` in `rsk.lock`, removes the stale links and re-links the new names; `--global` re-points the machine-wide links and `--dry-run` writes nothing. Ten skills were renamed; the catalogue side is in Unreleased above.
- **The `.rsk/SKILLS.md` budget warning.** `digest.Measure` estimates what `Sync` would write and each digest's share without writing anything; `rsk pin`, both project install paths and `rsk update` print one stderr warning naming the three largest digests once the file passes its 2000-token budget, and `rsk status` shows the size under its tables. `--output json` is untouched.
- **A retired name cannot come back.** `registry/aliases.toml` records every retired name and its replacement; `internal/skill/names.go` enforces kebab-case, `directory == frontmatter name` and uniqueness, and rejects a retired name or one containing it as a whole component. `go test ./...` fails on a violation and `cmd/generate-registry` refuses to publish one.

### Changed
- The module path is `go.ralva.dev/ralvaskills/v3` (was `github.com/ralvarezdev/ralvaskills/v3`); the shared libraries come from `go.ralva.dev` too. Binaries are unaffected, importers are not.
- Skills: 27 digests were audited (patch bumps) and ten skills renamed (MAJOR). The catalogue changes are in Unreleased above.

## v3.6.1 (2026-11-11)
### Fixed
- `rsk update` re-renders `.rsk/SKILLS.md` from the linked digests after a pull or a registry re-link, instead of leaving the previous rules in the file the adapters import. The tag was cut but no binary was published from it, so this ships first in v3.7.0.

## v3.6.0 (2026-11-07)
### Added
- **`RSK_REGISTRY_URL`:** overrides the registry base URL for one process, ahead of `registry_url` in `config.json` and the compiled-in default (`internal/config`: `Config.EffectiveRegistryURL`, used by `update`, the update check, `install` and `rsk mcp`). It must start with `http://` or `https://`, a trailing `/` is dropped, and it is never written back to `config.json`. `rsk init` offers it as the default of the registry prompt. A registry on another host needs no release.

### Changed
- The compiled-in default registry is now `https://skills.ralva.dev` (`config.DefaultRegistryURL`), and the `rsk init` prompt names the host in use instead of a fixed one. Installed binaries that still carry `skills.ralvarez.dev` keep working: that host answers with a 301 to the new one, which the Go HTTP client follows (checked with an installed 3.2.2 binary and with this build: both installed a skill).
- Skills: none changed since v3.5.0 (the registry holds 60); the landing page and catalogue notes are in Unreleased above.

## v3.5.0 (2026-11-06)
### Fixed
- Pinned skills reached the agent through a generated `.rsk/SKILLS.md` instead of the per-skill `SKILL.md` imports, which loaded nothing. Claude Code expands an `@` import only when it resolves inside the project, and the old `.rsk/CLAUDE.md` lines (`@../.claude/skills/<name>/SKILL.md`) went through symlinks into `~/.config/rsk/cache/`, so pinning delivered no instructions. `rsk new`, `pin`, `install`, `uninstall` and `update` now write `.rsk/SKILLS.md` from each pinned skill's `DIGEST.md` (a skill without one contributes `- name: description`; a pin that is not installed says so, and nothing pinned removes the file). `.rsk/CLAUDE.md` holds the single line `@SKILLS.md` and `opencode.json` `instructions` lists `.rsk/SKILLS.md`, replacing the per-skill entries, which are removed on the next sync. Commit `.rsk/SKILLS.md` with the rest of `.rsk/`; it is generated, do not edit it. Checked end to end with `claude -p`. Not in this release: a warning when the file passes its 2000-token budget (`digest.BudgetTokens` is defined, nothing reads it yet).

### Changed
- Built with Go 1.27.3 (`go.mod`, `mise.toml`).
- Skills: every skill now carries a `DIGEST.md` and a minor version bump; see Unreleased above for the catalogue changes.

## v3.4.1 (2026-11-02)
### Changed
- `rsk new` does not touch `.gitignore`: with the path gone the lock is portable, so it belongs in git like `go.sum`. A clone runs `rsk install` and gets the same versions.

## v3.4.0 (2026-11-02)
### Added
- `rsk new` bootstraps the `CLAUDE.md` → `@AGENTS.md` pattern: it writes a short `AGENTS.md` skeleton when the project has none, keeps `@AGENTS.md` as the first line of `CLAUDE.md` above `@.rsk/CLAUDE.md`, and leaves an existing `AGENTS.md` and later imports untouched. `uninstall`/`destroy` keep the import, since other tools read `AGENTS.md` directly.

### Changed
- `rsk.lock` no longer records the cache `path` of each skill. It is machine state that `rsk install` and `rsk update` resolve again anyway, and it made every committed lock carry `/home/<user>/...` and churn on each machine. Locks written before this change still decode; the field disappears on the next write.

## v3.3.0 (2026-10-02)
### Added
- `rsk mcp` runs a stdio MCP server for agent clients. It offers a skill search tool, a project profile tool that detects project signals (citing the file that proves each one) and proposes skills, and an `install_skills` tool that always requires user approval and never installs personal skills. The skill catalogue is exposed as the `rsk://catalog` resource, and the index is cached so the server starts without network.
- `rsk new` registers the MCP server in `.mcp.json` and `opencode.json`, and adds a workflow pointer to `CLAUDE.md`. Existing config is merged, writes are idempotent, and registration is skipped with a warning if `rsk` is not on `PATH`. `rsk destroy` removes both.
- `rsk new` offers to install and pin the rsk-guide skill (`--guide`). It is best-effort: a missing config or an unresolvable skill warns instead of failing.
- Skill descriptions are now read for local and official skills too, not only registry ones, and shown in the catalog.

### Fixed
- **go-architect** (1.13.3): `assets/check-no-anonymous-interfaces/main.go` now passes the repo's own `task lint` — named constant instead of the magic `1024`, no shadowed `ok`, an explicit `//nolint:reassign` for `flag.Usage`, and a named hint string so `golines` can format it. The checker's output and exit codes are unchanged.

### Changed
- **go-architect** (1.13.2): rule 7 now offers both routes for the frontend build — copy `dist` into an embed dir, or give `frontend/` its own module with `embed.go` (which also keeps `go build ./...` out of `node_modules`) — and asks for the choice to be recorded instead of forbidding the second one.
- Re-running `rsk new` on an already configured project now proceeds instead of returning early, so the MCP registration can be refreshed.

## v3.2.1 (2026-10-01)
Maintenance release.

## v3.2.0 (2026-10-01)
### Fixed
- `rsk` refuses to write `CLAUDE.md` when it is a symlink. This avoids an import loop with `.rsk/CLAUDE.md` and avoids silently replacing the link. It fails with an error and leaves the link alone.
- Atomic file writes keep the existing file's permissions. Before, overwriting a 0644 file (manifest, lock, config, registry files) left it at 0600.
- SIGINT and SIGTERM cancel in-flight work: downloads abort and temp directories are removed. rsk exits silently with code 130.

### Breaking
- Go module path changed to `.../ralvaskills/v3`. The previous `/v2` path made the v3 releases uninstallable, because `go install` resolved to v2.0.5. Migration: install with `go install github.com/ralvarezdev/ralvaskills/v3/cmd/rsk@latest`, and update any imports.

## v3.1.1 (2026-09-30)
Maintenance release.

## v3.1.0 (2026-09-29)
Maintenance release.

## v3.0.0 (2026-09-29)
### Added
- Global flags: `--config` (overrides the config directory, takes precedence over `RSK_CONFIG_HOME`), `--verbose` (also prints the resolved config directory), `--quiet` (suppresses informational lines; warnings, results and errors still print) and `--no-color` (overrides `NO_COLOR` and TTY detection).
- `--yes`/`-y` on `install`, `update`, `uninstall` and `destroy` to skip confirmation in scripts.
- `pin --remove` replaces `unpin`, and `--include personal|official` (repeatable) on `install`, `uninstall`, `update`, `list`, `status` and `catalog` replaces the separate scope flags. `--personal` and `--official` still work as hidden aliases.
- `rsk catalog bundles` and `rsk catalog bundle <name>`.
- `--for`, `--source` and `--output` values are validated up front, with usage text and shell completion drawn from the same list.
- In the interactive session, `list` rows get pin (`p`) and unpin (`n`) actions. Destructive commands show a confirm screen, invalid form input is reported on the field with the other values kept, recent commands and form values are remembered, and help renders as Markdown. Help is grouped by command category, with `help` and `completion` under "Other".

### Fixed
- **go-architect** (1.13.3): `assets/check-no-anonymous-interfaces/main.go` now passes the repo's own `task lint` — named constant instead of the magic `1024`, no shadowed `ok`, an explicit `//nolint:reassign` for `flag.Usage`, and a named hint string so `golines` can format it. The checker's output and exit codes are unchanged.

### Changed
- **go-architect** (1.13.2): rule 7 now offers both routes for the frontend build — copy `dist` into an embed dir, or give `frontend/` its own module with `embed.go` (which also keeps `go build ./...` out of `node_modules`) — and asks for the choice to be recorded instead of forbidding the second one.
- `rsk claude tools` is now `rsk tools <allow|deny|list|remove>`, with `--for` (default `claude-code`).
- The unused `catalog --stack` flag was removed.

### Breaking
- `rsk catalog --bundle` and `rsk catalog <name>` are removed. Migration: use `rsk catalog bundles` and `rsk catalog bundle <name>`.
- The legacy aliases `rsk unpin`, `rsk claude tools` and `catalog --bundles` are removed. Migration: use `rsk pin --remove`, `rsk tools` and `rsk catalog bundles`.

## v2.0.5 (2026-09-28)
### Added
- In the interactive session, `list`, `status`, `catalog` and the Claude tools view render as read-only tables. Rows have actions: install or uninstall from `catalog` and `list`, uninstall from `status` (scoped to the section the row is in), and allow, deny or remove a tool.
- `-o json` in the session shows the raw payload of the result view.

### Fixed
- **go-architect** (1.13.3): `assets/check-no-anonymous-interfaces/main.go` now passes the repo's own `task lint` — named constant instead of the magic `1024`, no shadowed `ok`, an explicit `//nolint:reassign` for `flag.Usage`, and a named hint string so `golines` can format it. The checker's output and exit codes are unchanged.

### Changed
- **go-architect** (1.13.2): rule 7 now offers both routes for the frontend build — copy `dist` into an embed dir, or give `frontend/` its own module with `embed.go` (which also keeps `go build ./...` out of `node_modules`) — and asks for the choice to be recorded instead of forbidding the second one.
- Tables, banner and palette are now drawn with termkit, and the banner wordmark gradient follows the active palette. The Claude tools list and `destroy` plan are shown as tables.

## v2.0.4 (2026-09-26)
### Fixed
- `rsk --version` prints the same bare version number (for example `2.0.3`) whether rsk was built with `go install` or from a release build.

## v2.0.3 (2026-09-26)
### Fixed
- Module path is now `github.com/ralvarezdev/ralvaskills/v2`. Before this, `go install .../cmd/rsk@latest` resolved to v1.4.3 and stayed there through all v2.0.x releases.

### Breaking
- Go module path changed to `.../ralvaskills/v2`. Migration: install with `go install github.com/ralvarezdev/ralvaskills/v2/cmd/rsk@latest`, and update any code that imports the old path.

## v2.0.2 (2026-09-26)
### Added
- `registry-remove` maintainer tool for pruning skills or versions from the registry.

### Fixed
- **go-architect** (1.13.3): `assets/check-no-anonymous-interfaces/main.go` now passes the repo's own `task lint` — named constant instead of the magic `1024`, no shadowed `ok`, an explicit `//nolint:reassign` for `flag.Usage`, and a named hint string so `golines` can format it. The checker's output and exit codes are unchanged.

### Changed
- **go-architect** (1.13.2): rule 7 now offers both routes for the frontend build — copy `dist` into an embed dir, or give `frontend/` its own module with `embed.go` (which also keeps `go build ./...` out of `node_modules`) — and asks for the choice to be recorded instead of forbidding the second one.
- Go toolchain requirement raised to 1.27.1.

## v2.0.1 (2026-09-22)
### Fixed
- The update-availability notice is now refreshed based on the actual outcome of an update, so it no longer lingers after you update.

## v2.0.0 (2026-09-22)
### Added
- Running `rsk` with no arguments shows a themed welcome banner and an interactive command picker (outside a terminal it prints the banner and help). Picked commands run inline, with nested pickers and parameter forms, instead of exiting to the shell. `q`/`esc` quit cleanly; `ctrl+c` aborts with exit code 130.
- A notice such as "N updates available" appears on bare `rsk` runs. It is read from a cache that is refreshed in the background at most daily, so commands are never delayed; `rsk update` also refreshes it.
- `-o`/`--output text|json` on `rsk status` and `rsk claude tools list`, so every read command supports it.

### Fixed
- **go-architect** (1.13.3): `assets/check-no-anonymous-interfaces/main.go` now passes the repo's own `task lint` — named constant instead of the magic `1024`, no shadowed `ok`, an explicit `//nolint:reassign` for `flag.Usage`, and a named hint string so `golines` can format it. The checker's output and exit codes are unchanged.

### Changed
- **go-architect** (1.13.2): rule 7 now offers both routes for the frontend build — copy `dist` into an embed dir, or give `frontend/` its own module with `embed.go` (which also keeps `go build ./...` out of `node_modules`) — and asks for the choice to be recorded instead of forbidding the second one.
- `rsk list --global` now has a Tool column, so a skill installed for several tools shows one labelled row per tool.

### Fixed
- `list`, `catalog`, `uninstall`, `update` and `new` no longer panic with "flag not registered".
- `claude` no longer appears twice in `--help`, and `rsk new` success messages now name the target tool.
- `rsk status --global` now works outside a project.
- The official-skills cache is cloned on demand instead of failing with "cache not found", and `rsk update --official` now works in registry mode instead of being ignored.
- `rsk --version` no longer shows "dev (rev none, built unknown)" for `go install` builds or release builds.

## v1.4.3 (2026-07-04)
### Added
- `RSK_CONFIG_HOME` environment variable to point rsk at a separate config and cache directory, useful for sandboxed testing.
- `rsk new` supports incremental tool initialization: on an already-initialized project it adds the missing tools instead of failing, and new tools inherit the existing pins.

### Fixed
- `rsk install <bundle> --pin` now pins every skill the bundle resolves to, not just the bundle entry.

## v1.4.2 (2026-07-04)
### Fixed
- `rsk update` now refreshes `rsk.lock` in registry mode (previously the update succeeded but left the lock stale), and a bare `rsk update` in local mode refreshes every local skill in `rsk.mod` and the lock.

## v1.4.1 (2026-07-04)

### Fixed
- `rsk destroy` now warns when a skill link cannot be removed instead of silently ignoring the failure.

## v1.4.0 (2026-07-04)

Maintenance release. No change to the `rsk` binary's behaviour.

## v1.3.2 (2026-06-10)

### Fixed
- **go-architect** (1.13.3): `assets/check-no-anonymous-interfaces/main.go` now passes the repo's own `task lint` — named constant instead of the magic `1024`, no shadowed `ok`, an explicit `//nolint:reassign` for `flag.Usage`, and a named hint string so `golines` can format it. The checker's output and exit codes are unchanged.

### Changed
- **go-architect** (1.13.2): rule 7 now offers both routes for the frontend build — copy `dist` into an embed dir, or give `frontend/` its own module with `embed.go` (which also keeps `go build ./...` out of `node_modules`) — and asks for the choice to be recorded instead of forbidding the second one.
- `rsk new` on an existing project now adds newly requested tools to `rsk.mod` instead of failing with "project already exists", and applies the already pinned skills to the new tools. It reports "updated" when it changes something and "already configured" when nothing needed changing.

### Fixed
- Interrupted or partial installs no longer leave an empty registry cache folder that is treated as valid, which left skill links pointing at empty directories. The cache is now checked for `SKILL.md` and extracted atomically.

## v1.3.1 (2026-05-23)

Maintenance release.

## v1.3.0 (2026-05-23)

Maintenance release.

## v1.2.0 (2026-05-23)

### Added
- Interactive prompts: when a required argument is missing, `install`, `uninstall`, `pin`, `unpin`, `claude tools allow|deny|remove` and `new` (which tools to configure, when `--for` is not given) ask for it instead of aborting. Prompts use rich widgets in a terminal and plain-text input in non-interactive environments such as CI.
- `rsk destroy` lists what it will remove (the `.rsk/` folder, pinned skill imports and skill links) and asks for confirmation first.

### Fixed
- **go-architect** (1.13.3): `assets/check-no-anonymous-interfaces/main.go` now passes the repo's own `task lint` — named constant instead of the magic `1024`, no shadowed `ok`, an explicit `//nolint:reassign` for `flag.Usage`, and a named hint string so `golines` can format it. The checker's output and exit codes are unchanged.

### Changed
- **go-architect** (1.13.2): rule 7 now offers both routes for the frontend build — copy `dist` into an embed dir, or give `frontend/` its own module with `embed.go` (which also keeps `go build ./...` out of `node_modules`) — and asks for the choice to be recorded instead of forbidding the second one.
- `rsk init` now uses the shared prompt components, with a multi-select for the AI tools. Cancelling a prompt (Ctrl+C) exits silently with status 130.

## v1.1.0 (2026-05-23)

### Added
- `rsk claude tools [list|allow|deny|remove]` manages tool permissions in a project's `.claude/settings.json`. It marks each tool as allowed, denied or not configured, and cleans up empty settings.

### Fixed
- **go-architect** (1.13.3): `assets/check-no-anonymous-interfaces/main.go` now passes the repo's own `task lint` — named constant instead of the magic `1024`, no shadowed `ok`, an explicit `//nolint:reassign` for `flag.Usage`, and a named hint string so `golines` can format it. The checker's output and exit codes are unchanged.

### Changed
- **go-architect** (1.13.2): rule 7 now offers both routes for the frontend build — copy `dist` into an embed dir, or give `frontend/` its own module with `embed.go` (which also keeps `go build ./...` out of `node_modules`) — and asks for the choice to be recorded instead of forbidding the second one.
- Project skill links now go directly into `<project>/.claude/skills/` instead of an intermediate `.rsk/skills/` folder, and `rsk new` no longer creates `.rsk/skills/`. OpenCode reads the same folder. The generated `.rsk/CLAUDE.md` imports now point to `../.claude/skills/<name>/SKILL.md`; projects created with 1.0.x need their skills reinstalled to move the links.
- `rsk destroy` now also removes the skill links it installed in the project.

### Fixed
- `rsk status` no longer misses Windows junction links.

## v1.0.5 (2026-05-23)

### Fixed
- On Windows, project skill links use directory junctions, so creating them no longer needs administrator privileges.

## v1.0.4 (2026-05-23)

### Fixed
- `rsk new` no longer fails with an empty `.rsk` directory path when the project folder cannot be resolved.
- `rsk destroy` now removes the `@.rsk/CLAUDE.md` import from the project's `CLAUDE.md` using the project path rather than the current working directory.

## v1.0.3 (2026-05-23)

### Fixed
- The global Claude Code skills folder is `~/.claude/skills` again; v1.0.2 had moved it under `~/.config`.

## v1.0.2 (2026-05-23)

### Fixed
- On Windows, the rsk config home now falls back to `~/.config` instead of `%APPDATA%`, so it matches the other platforms. A config created by an earlier version under `%APPDATA%` is no longer found; run `rsk init` again or move it.

## v1.0.1 (2026-05-23)

Maintenance release (build and release automation only).

## v1.0.0 (2026-05-23)

### Added
- Initial release of `rsk`, a CLI that installs Ralvaskills skills into Claude Code and OpenCode, with a built-in catalogue of 15 bundles (for example `global`, `docs`, `design`, `go-grpc`) that group skills from the local repo, the hosted registry and the official Anthropic skills.
- Commands: `init` (machine setup, writes `~/.config/rsk/config.json`; `--force` overwrites), `new` (create a project, `--for claude-code|opencode|all`), `destroy`, `install`, `uninstall`, `update`, `pin`, `unpin`, `list`, `catalog` and `status`.
- `install`, `uninstall` and `update` accept bundle or skill names and share `--global` (machine-wide, with `--for <tool>`), `--dry-run` and `--personal`; `install` also has `--pin` and `--version`, and `update --official` refreshes the official skills cache.
- Skills come from a local clone, the hosted registry (`skills.ralvarez.dev`) or the official Anthropic skills repo. Custom bundles can be added in `~/.config/rsk/catalog.toml`.
- Declarative project manifest: `.rsk/rsk.mod` records the tools, skills and pinned skills, and `.rsk/rsk.lock` records resolved versions, sources and paths. `rsk install` with no arguments reinstalls everything in `rsk.mod`.
- Claude and OpenCode adapters: pinned skills are imported into Claude Code through `.rsk/CLAUDE.md` (referenced from `CLAUDE.md`) and into OpenCode through `opencode.json`.
- `rsk catalog` lists skills (or bundles with `--bundles`, `--bundle <name>`, `--source`), showing a full, partial or none install status for bundles. `rsk list` and `rsk catalog` support `-o json`. `rsk status` combines project and global installs (`--project`, `--global`); `--stack` is not implemented yet.
- Coloured terminal output with aligned tables.

# Skill releases

## api-contract-reviewer

Reviews REST and gRPC contracts for stability, versioning and backwards compatibility, running mechanical breaking-change checks and reporting severity-keyed findings.

### 1.0.0 (2026-05-22)
First release. The skill defers to the REST, Protobuf and gRPC architect skills for the rules and enforces them mechanically with `buf breaking` and `openapi-diff`, so schema regressions across REST and gRPC boundaries are caught before a breaking-change release.

Patch release 1.0.1: updated the RFC 9457 citation (replacing RFC 7807) in line with the related API skills.

## astro-architect

Standards for building Astro sites around a static-first, zero-JavaScript-by-default model.

### 1.0.0 (2026-09-30)
First release. Everything follows from one invariant: ship no JavaScript by default. Interactivity is a cost ladder (CSS, then native elements, then a processed script, then an island) so a content site does not ship a framework runtime for one dropdown. It also covers Content Layer collections with Zod validation, script processing and `is:inline`, routing and `getStaticPaths`, Actions, Sessions and Server Islands, rendering modes and adapters, and theming through custom properties so a theme picker never needs to be an island. It stays biased toward `output: 'static'` and documents the runtime cost of adapters wherever they become necessary.

## caveman

An ultra-compressed communication mode that drops filler and pleasantries while keeping technical accuracy.

### 1.0.0 (2026-05-22)
First release, brought into the catalogue from an external skill collection. It was then given a version field and author attribution, and its guidance was made language-agnostic.

## ci-cd-architect

CI/CD principles for designing, reviewing and scaffolding pipelines, with GitHub Actions recipes.

### 1.2.0 (2026-10-11)
#### Added
- A new section on running CI locally with `act`, with a matching recipe covering the `act` model, the caching that makes it viable, and the `--concurrent-jobs` race.
- Two caching pitfalls that silently disable caching: a tool-installer action that caches binaries but not the package store, and `cache-dependency-path` defaulting to the repo root when the module lives in a subdirectory (workflow-level `defaults.run.working-directory` does not apply to `uses:` steps).
- A note that the classic combined `repo` + `read:packages` token is a single-token alternative to two fine-grained tokens.

### 1.1.0 (2026-10-10)
#### Added
- Guidance that private Go modules and private npm packages need distinct, scoped tokens.

### 1.0.0 (2026-05-22)
First release. Covers pipeline taxonomy, trigger design, supply-chain hygiene, caching, matrix strategy, test gates, release automation and deployment strategies.

## cli-tool-architect

Cross-language standards for designing and reviewing command-line tools, with Go (cobra) and Python (typer) recipes.

### 1.0.0 (2026-05-22)
First release. Standardizes subcommand structure and a flag, then environment, then config, then default precedence. New user configs use TOML in XDG paths, data goes to stdout and logs to stderr, and user-facing errors follow a concise three-line remediation shape with no raw stack traces.

## code-design-refactor

Function-boundary refactoring moves (extract, decouple, single responsibility) that follow requirement slicing in the design workflow.

### 1.0.0 (2026-05-22)
First release. It completes the design ladder from vertical-sliced requirements down to concrete refactoring moves. A rule was added later that a directory's size is a signal, never a target: split folders on a real responsibility seam plus navigability, not on file count. It notes that in languages where a directory is a package, splitting changes import paths and the exported surface.

Patch release 1.0.1: added the folder-splitting-on-cohesion rule above, which the language and framework architect skills now link from their structure sections.

## commit-author

Generates concise Conventional Commits messages from a staged diff.

### 1.11.0 (2026-10-08)
#### Added
- Guidance for merge commit bodies: instead of a bare merge subject, the body now summarizes the changes the merge brings in, grouped by type or area.

### 1.0.0 (2026-05-22)
First release. Enforces conventional commit types and imperative subjects. A section requires explicit user permission before the agent commits, with GPG signing guidance when it does, and the commit-safety rules were later tightened so there are no blanket session-wide permissions.

## connectrpc-architect

Standards for ConnectRPC services that serve Connect, gRPC and gRPC-Web from a single handler.

### 1.0.0 (2026-10-15)
First release. Covers serving one `.proto` through `protoc-gen-connect-go`, `connect.Code` error mapping, a mandatory interceptor chain, streaming caveats (HTTP/2 for client and bidi streaming, server-stream only for gRPC-Web), browser callers without a proxy, generic typed clients and conformance testing.

## ddd-architect

Domain-Driven Design guidance, strategic first, for shaping domain models and aggregate boundaries.

### 1.0.0 (2026-05-22)
First release. Starts from bounded contexts and context mapping, then codifies tactical building blocks: small aggregates with clear transaction bounds, value objects, repositories and immutable, past-tense domain events.

## demo-presentation-architect

Designs slide-deck specifications as a slide-by-slide markdown file, never HTML, PDF or PPTX.

### 1.1.0 (2026-05-22)
First tagged release (no earlier tag exists; the skill was already at version 1.1.0 when it was first committed). An interview-first workflow (deck language, then topic, audience, goal and duration) that proposes an outline for approval before writing slides. It sets a slide budget from the talk length, picks one of five narrative arcs, applies a one-idea-per-slide splitting rule with takeaway-led titles, and specifies each slide with a layout from a fixed catalog of primitive blocks and 14 layouts, plus per-layout word budgets and a review checklist.

## demo-script-architect

Designs presenter-centric demo scripts with narrative flow, visual cues and a redundancy audit.

### 1.0.0 (2026-05-22)
First release. A six-step narrative engine reveals a system progressively, with strict mapping between each spoken claim and the UI element being shown. Anti-patterns for robotic jargon and redundancy are collected in a right/wrong table, and the skill can audit existing demos and walkthroughs.

## design-patterns

A skeptical design-patterns catalogue for Go and Python that flags most patterns as anti-patterns.

### 1.0.1 (2026-05-22)
- Maintenance release. The catalogue keeps repository, adapter, strategy, decorator, observer and builder, applies a "rule of three" before introducing any abstraction, and was trimmed as part of the repository-wide prompt-size reduction.

## docker-architect

Docker standards for Dockerfiles and Compose files: multi-stage builds, non-root, multi-arch and image scanning.

### 1.3.0 (2026-10-10)
#### Added
- Build secrets must come from the environment, never from a `file:` outside the build context (BuildKit and Bake sandbox file reads), with the build-time versus runtime secret rule spelled out.
- A secret read by a non-root container is a direct bind mount, so the host file needs mode 644 rather than 600.
- A gotcha: a frontend stage that fetches from a private registry must copy `.npmrc` and `pnpm-workspace.yaml` before `pnpm install`.

### 1.2.0 (2026-07-07)
#### Added
- `CHECKLIST.md`, the new-project Docker checklist that 1.1.0 already referenced: Dockerfile and base image, Compose, runtime configuration (restart policy, resource limits, logging, healthchecks), security, scanning and registry, and dev-versus-prod Compose split.

### 1.1.0 (2026-07-07)
#### Added
- A "new project checklist" section in SKILL.md pointing at the checklist and calling out the restart-policy rule (`unless-stopped` for long-running services, `no` for batch jobs). The checklist file itself shipped in 1.2.0.

### 1.0.0 (2026-05-22)
First release. Covers multi-stage builds, per-language base image defaults, BuildKit cache mounts, non-root users, multi-arch builds, digest-pinned bases, Trivy scanning and Compose v2.

## docs-architect

Sets up and maintains a project documentation system as a typed `docs/` tree.

### 1.0.0 (2026-10-20)
First release. Defines a folder-per-document-type layout (ADRs, backlog, ideas, plans, designs, reviews, changes, guides) with mandatory frontmatter, lifecycle by moving files, and ADR supersede mechanics. It offers scaffold, write-doc and migrate modes and ships a standard-library linter.

## event-driven-architect

Event-driven architecture guidance that is independent of any particular broker.

### 1.0.0 (2026-05-22)
First release. Provides a broker-agnostic taxonomy of events and commands, Protobuf event envelopes, consistent topic and routing-key naming, and a mandatory transaction-bound outbox pattern.

## fastapi-architect

Architectural standards for FastAPI services: feature-based layout, Pydantic v2 request/response boundaries and lifespan-managed connection pools.

### 1.0.3 (2026-10-12)
- Patch releases 1.0.1-1.0.3: boilerplate moved into a RECIPES.md side-card, problem-details guidance now cites RFC 9457 instead of RFC 7807, and the structure section links to a new rule to split folders on cohesion rather than file count.

## feature-planner

Upstream feature planning: turns a vague request into clarified requirements, a design outline and a risk-ordered vertical-slice task breakdown.

### 1.0.1 (2026-05-22)
- Patch release: joined the global design and workflow set as the planning step that feeds the refactoring ladder (vertical slicing into extract, decouple and single-responsibility moves); no change to the skill's guidance.

## gin-architect

Architectural standards for Go services built on Gin: router groups, strict request validation and structured problem-details middleware.

### 1.0.3 (2026-10-12)
- Patch releases 1.0.1-1.0.3: boilerplate moved into RECIPES.md, problem-details guidance now cites RFC 9457 instead of RFC 7807, and the structure section links to the new rule to split folders on cohesion rather than file count.

## go-architect

Architectural standards for writing, reviewing and scaffolding Go code, backed by a ready-to-use golangci-lint configuration and hygiene scripts.

### 1.10.0 (2026-10-13)
#### Added
- A new LAYOUTS.md catalogue of Go repo layouts (library, flat by concept, feature-first, escalated feature-first, grouped at the root, multi-module workspace, layer-first) with a selector table, a lightest-fit-first rule and a per-project review checklist.
- Guidance on module count and versioning, process types, generated code and SQL, test layout, ownership and CI scoping, and the smells that signal a layout needs review.
- A new "layout at scale" section: feature-first organisation, flat packages by default with layers only when earned, implementations as technology-named sibling subpackages, a composition root per binary, and an enforced rank rule between layers.

#### Changed
- Layout guidance now says there is no single correct layout and tells you to pick the lightest one that fits the project's shape, moving to a heavier one only when a concrete pain appears.

### 1.8.0 (2026-10-13)
#### Added
- First version of the layout-at-scale section: a project-shape table (library, flat, feature-first, escalated, grouped, multi-module, layer-first), the feature-first recommendation with flat packages by default, and the rank rule between layers.

### 1.7.0 (2026-09-26)
#### Changed
- sqlc is now the default database-access pattern (schema-first code generation); sqlx with embedded SQL remains documented for query shapes sqlc cannot express as a static named query.

#### Added
- deadcode documented as an opt-in companion to golangci-lint, with its caveats (needs `-test`, does not follow dynamic dispatch).
- Rule that a library exposes `New(deps...)` and never imports a DI container; the deployable owns the container at the composition root, with an optional `fxmod` subpackage for fx users.
- Cross-language rule linked from the structure section: split folders on cohesion, not file count.

#### Fixed
- The bundled golangci-lint template no longer references dead linters (stylecheck, looppointer), so it loads again; target Go version raised to 1.27.1 and golangci-lint to 2.14.0.

Patch releases 1.7.1-1.7.4: RFC 9457 citation updates, the folder-cohesion link, the linter-template fix, deadcode guidance and the DI-container rule.

### 1.5.0 (2026-07-08)
#### Added
- A multi-module workspace (go.work) section covering `pkg/*` cross-cutting utilities, a root shared-kernel `domain/`, and per-service `internal/<service>/` modules.
- Rules separating thin `cmd/` process wrappers from `app/` configuration roots, and distinguishing infrastructure "services" from DDD domain/application services.
- A RECIPES.md with a complete workspace blueprint for a multi-context system.

Patch release 1.6.2: testcontainers-go recommended for Docker-backed integration tests, and testcontainers-go and golangci-lint pins tightened.

### 1.4.0 (2026-07-06)
#### Added
- About 21 more linters in the bundled config: performance and safety (prealloc, reassign, makezero, predeclared), context rules (containedctx, fatcontext), type and time safety (durationcheck, forcetypeassert, mirror, exptostd), and test and structure checks (paralleltest, tparallel, thelper, testifylint, funcorder, wrapcheck, unparam, dogsled, usetesting).
- Guidance to use `net.JoinHostPort` instead of string formatting for addresses, checked type assertions, parameter-driven context boundaries, error-wrapping at package edges, and parallel tests.

#### Changed
- Declaration order is now type, then const, var and func, matching the decorder linter that enforces it.

### 1.3.0 (2026-07-06)
#### Added
- A "Code quality" subsection covering nolintlint (suppressions must name a linter and give a reason), varnamelen and errname, plus a "Testing linters" index for testifylint and thelper.
- An "Optional: scoped linters" block isolating adoption-sensitive linters (exhaustruct, tagliatelle, depguard) and forbidigo tuning notes.

### 1.2.0 (2026-07-05)
#### Added
- A 27-linter golangci-lint v2 template including decorder, mnd, gocognit, maintidx, ireturn, interfacebloat, exhaustive, forbidigo (bans `map[string]any` in favour of structs), gochecknoinits, copyloopvar, perfsprint, intrange and modernize.
- Two shell hygiene checks (no one-line functions, no decorative separator comments) and a secondary doc-coverage lint config.
- gocritic rules (rangeValCopy, hugeParam, rangeExprCopy, forcetypeassert) and Go 1.22+ `range n` guidance.

#### Changed
- Sections 1, 2 and 4 now map each written rule to the linter that enforces it, and the tooling section describes the Taskfile wiring.

#### Fixed
- Removed an invalid gocritic rule reference in favour of the intrange linter.

### 1.1.0 (2026-06-10)
#### Added
- A bundled opinionated golangci-lint v2 config (fieldalignment, testifylint, sqlclosecheck) with setup pointers in the tooling section.

#### Changed
- File-level `type`, `const` and `var` declarations must each be grouped into a single parenthesised block per file, aligned with gofmt conventions.

### 1.0.0 (2026-05-22)
Go standards for the 1.26 toolchain: memory-aligned structs, typed enums, interface design, goroutine safety (`sync.WaitGroup.Go`, `testing/synctest`, container-aware GOMAXPROCS), log/slog structured logging, and an anti-ORM persistence approach using sqlx with `//go:embed` SQL files, alongside golangci-lint v2 settings.

## go-house-libs

Maps a need to the author's shared Go modules (REST, Gin, Postgres, MCP, identity, rate limiting, email, web push, terminal UI and more), with a reference per module.

### 0.6.0 (2026-10-15)
#### Added
- New references for protos, connectrpckit and corekit, and for viperkit (file-sourced secrets that resolve `<VAR>_FILE` into `<VAR>`), registered in the package table and STACK.md.

#### Changed
- Identity reference now describes v2 tenancy, service accounts and asymmetric tokens.

Patch release 0.6.1: identity v2 documentation refresh.

### 0.5.0 (2026-09-30)
#### Added
- References for grpckit, svckit, tick, sqlitekit and resilience, with updated router table and rules.

#### Changed
- Every module reference and STACK.md refreshed to the current tags, Go 1.27.1 policy and sibling pins.

Patch release 0.5.1: removed project-specific names, consumers table and examples so the skill describes only the modules.

### 0.3.0 (2026-09-29)
#### Changed
- Renamed from house-kits to go-house-libs to match go-architect and go-library-builder; the intro no longer claims every module follows the library builder (only email, ratelimit, webpush and identity share its shapes; others are helper toolkits or framework adapters).
- Notes that the webpush Send status handling is merged but not yet tagged.

## go-library-builder

Blueprint for building new Go libraries with hexagonal structure, narrow ports, and shared tooling assets.

### 1.1.0 (2026-09-29)
#### Added
- Four library shapes (flat single-port, vertical-slice, toolkit libraries, framework-adapter modules), each with a folder tree.
- A manual-dispatch CI workflow, and a bootstrap that begins by checking go-house-libs and ends by adding the new module to it.

#### Changed
- Now follows go-architect on generics, uses sqlc rather than sqlx for small queries, and points Postgres and Valkey tests and goose-based migrations at the shared pgtest, valkeytest and migrate helpers instead of hand-written harnesses.

Patch release 1.1.1: libraries use constructor injection only and never import a DI container, with an optional `fxmod` subpackage for fx users.

### 1.0.0 (2026-07-17)
A 14-section guide to library design covering strict domain isolation (standard library plus uuid), narrow composed ports, "accept interfaces, return concrete structs", and sentinel error translation in technology-named adapter packages, with layout recipes for small single-port modules and multi-slice contexts, pinned Go and tooling versions, and copyable Taskfile, mise and Renovate assets.

## grafana-architect

Dashboards-as-code and alerting standards for Grafana, designed to pair with observability-architect.

### 1.0.0 (2026-05-22)
Covers Grizzly-managed dashboards-as-code with per-service folders, one question per panel, unified alerting with runbooks, low-cardinality discipline and SLO tracking panels.

## grill-with-docs

Grilling session that challenges a plan against the project's domain model and updates documentation (CONTEXT.md, ADRs) as decisions crystallise.

### 1.0.1 (2026-05-22)
- Patch release: repaired broken relative links across the format specifications and removed stray conversational residue.

## grpc-architect

Vanilla gRPC standards: service definitions, standard status codes, domain-to-code mapping and the interceptor chain.

### 1.0.0 (2026-05-22)
Covers strict request/response messages, an error-code map, and a six-stage runtime interceptor chain, with framework boilerplate kept in a RECIPES.md side-card.

Patch release 1.0.1: citation updates from RFC 7807 to RFC 9457.

## hexagonal-arch

Hexagonal (ports and adapters) architecture: dependencies point inward and the domain never imports framework, database or HTTP code.

### 1.1.0 (2026-07-08)
#### Added
- Common-mistakes rule forbidding an infrastructure folder named "ports"; ports are internal abstract interfaces owned by `domain/` or `app/`.
- Prescribed `adapters/primary/` (driving) and `adapters/secondary/` (driven) folder naming.
- Compile-time interface assertions (`var _ port.Interface = (*Adapter)(nil)`) as the standard check.
- Cross-context process management via sagas and orchestrators, with consumers defining outbound ports and anti-corruption layers over peer services' public APIs.

### 1.0.0 (2026-05-22)
Pure inward dependency flow with consumer-declared interface locations, warning against folder-as-architecture and anemic domain traps, with code recipes in a RECIPES.md side-card.

## house-kits

Earlier name of go-house-libs: maps a need to the author's shared Go modules.

### 0.2.0 (2026-09-29)
#### Changed
- Split into a router over ten modules (restkit, ginkit, pgkit, mcpkit, identity, identitygin, ratelimit, email, webpush, termkit), each with its own reference covering package layout, a recipe, and rules and gotchas.
- STACK.md now records current tags, Go versions and sibling pins.

#### Added
- Cross-cutting rules on never leaking 5xx details, keeping infrastructure in its own module, and treating a nil-to-error change as breaking.

#### Fixed
- Routing table no longer sends CORS needs to gin-contrib/cors when ginkit ships its own.

## hugo-architect

Standards for Hugo static sites: layout, front matter, templates, Hugo Modules, Page Bundles and the asset pipeline.

### 1.0.0 (2026-05-23)
Opinionated 12-section guide targeting Hugo Extended with Tailwind and PostCSS, preferring Hugo Modules over git submodules, Page Bundles, Hugo Pipes asset processing and TOML front matter, with recipes for layouts, asset pipelines and GitHub Pages deployment.

## improve-codebase-architecture

Finds deepening opportunities in a codebase, informed by CONTEXT.md domain language and docs/adr decisions.

### 1.0.0 (2026-05-22)
Produces its architecture findings as a self-contained HTML report (side-by-side cards and Mermaid dependency diagrams) written to a temporary directory, and ties the "Deepen" step to the rules in DEEPENING.md.

## latex-architect

LaTeX document standards on TeX Live for writing, building and structuring documents.

### 1.0.0 (2026-08-10)
Covers latexmk-based builds, load-bearing package order (mathtools, hyperref, cleveref), semantic markup and one-sentence-per-line sources, with recipes and a pinned stack; Beamer presentations are out of scope.

## logic-cleaner

Expression-level code cleanup: guard clauses, naming, magic values, conditional simplification and duplication removal, language-agnostic.

### 1.0.0 (2026-05-22)
Expression-level cleanup with explicit out-of-scope directives that send architecture and module-decomposition concerns to the appropriate sibling skills.

## mcp-architect

Standards for designing Model Context Protocol servers: tools, resources, prompts, transports, auth and schema contracts, with recipes for Python, Go and TypeScript.

### 2.3.0 (2026-10-13)
#### Added
- Guidance on MCP Apps panels as an enhancement only: every tool must return a complete text result without the extension, the panel adds value when present, content is identical either way, and every capability stays reachable through a model-visible tool.
- Rules that guards stay on the server and that capability detection happens per request on a stateless server, plus a Go skeleton and a with/without-extension test in the recipes.
- The three strategies for sharing enums across tool schemas: `$defs` in one shared file, one file per enum when the generator would emit a colliding per-consumer type, or no shared schema files (typed Go constants checked in a switch).

#### Changed
- Documented tool-schema tree is now `schema/` instead of `json/`, named for what it holds rather than the file format.

### 2.2.0 (2026-10-02)
#### Added
- Notes that `destructiveHint` alone does not make Claude Code prompt the user, whereas the `anthropic/requiresUserInteraction` meta does.

### 2.1.0 (2026-10-02)
#### Added
- A schema-driven tool-contract pipeline for Go for servers past roughly ten tools: author the schemas when the tool surface differs from the API surface, derive them when the tool is a thin pass-through, and never share MCP enums with API enums.
- Three generator traps: the SDK cannot resolve a cross-document `$ref` for output schemas (panics at registration), go-jsonschema silently degrades referenced properties to `interface{}`, and `allOf` is opaque to the generator.
- The rule that a schema must describe the wire format, covering money as a string alias, re-wrapped envelopes and `omitempty` fields.
- Stack notes for go-jsonschema, including its module-root invocation.

Patch releases 2.1.1-2.1.2: corrected the `--only-models` guidance (it removes validation, so choose by whether anything outside the SDK unmarshals the structs), reworded the `$ref`-with-siblings claim, removed a duplicated recipe section, and set the Go SDK floor to v1.7.0.

### 2.0.0 (2026-08-10)
#### Changed
- Retargeted the skill from the 2025-11-25 spec to the final 2026-07-28 revision.
- A stateless protocol core is now assumed: no initialize handshake and no session ID, with routing by `Mcp-Method` / `Mcp-Name` headers.
- Multi Round-Trip Requests replace server-initiated elicitation, sampling and roots; list results must carry `ttlMs` and `cacheScope`.
- OAuth guidance hardened (issuer validation per RFC 9207, client ID metadata documents preferred over dynamic registration); Tasks moved to an extension; Roots, Sampling and Logging are treated as deprecated under the new lifecycle policy.

#### Breaking
- Session- and handshake-based designs from 1.x no longer match the guidance.

### 1.0.0 (2026-05-23)
Covers server-side MCP design (tools, resources, prompts, transports) with a short client-connection section, favouring stdio and Streamable HTTP, JSON-RPC error handling, OAuth 2.1 boundaries and MCP Inspector checks, with recipes in Python, Go and TypeScript.

## ml-conference-paper-architect

Guidance for writing and preparing ML conference papers (NeurIPS, ICML, ICLR, AAAI) that survive desk-reject checks.

### 1.0.0 (2026-08-10)
Covers per-venue requirements and desk-reject checklists, anonymization rules, page-limit accounting and how to obtain venue templates, with a LaTeX-based recipe set and a stack note on the NeurIPS styling approximation.

## nethttp-architect

Architecture standards for Go services built on the standard-library `net/http` server, ServeMux and middleware.

### 1.0.1-1.0.3 (2026-05-22 to 2026-10-12)
Patch releases only: the initial content landed with the catalogue build-out (Go 1.22+ method-pattern routing, middleware chains, mandatory production socket timeouts), then problem-details references were updated to RFC 9457 (replacing 7807), and the structure section gained a rule to split folders on cohesion rather than file count.

## nextjs-architect

Standards for Next.js 16 apps: App Router only, server components by default and explicit client boundaries.

### 1.0.0 (2026-05-22)
Covers the App Router paradigm with a hybrid data-access model (direct reads from server components, REST routes for mutations), server/client boundary auditing and standalone Docker output, with framework boilerplate moved into a recipes file.

Patch releases 1.0.1-1.0.2: updated the RFC citation to 9457 and added a rule to split folders on cohesion, not file count.

## observability-architect

Application-side observability: structured logs, Prometheus metrics, OpenTelemetry traces and what a service should emit.

### 1.0.0 (2026-05-22)
Standardizes metrics via Prometheus and traces/logs via OTLP, requires trace ID propagation and log-to-trace correlation, applies a 10% deterministic head-sampling default, and covers PII discipline and RED/USE naming.

## performance-reviewer

Cross-language performance review grounded in measurements rather than speculation.

### 1.0.0 (2026-05-22)
Reviews for N+1 queries, missing indexes, blocking I/O in async code, allocation hot paths, unbounded memory and slow algorithms, requiring findings to be backed by profiling or query-plan evidence (pprof, py-spy, EXPLAIN ANALYZE, metrics).

## pi-iteration-workflow

An edit-test deploy workflow for developing a robot codebase on a Raspberry Pi from a Windows machine.

### 1.0.0 (2026-07-07)
Covers the Windows-to-Pi SSH deploy loop, when pixi/ROS 2 rebuilds are needed, surviving flaky WiFi with `screen`, PowerShell SSH quoting pitfalls, and sudo caching on a Pi Zero.

## protobuf-architect

Protocol Buffers (proto3) schema design standards, language-agnostic.

### 1.0.0 (2026-05-22)
Covers Buf-style hierarchical package naming, explicit `optional` for patch semantics, enum zero-value rules, protovalidate (CEL) constraints, the buf toolchain for lint, breaking-change checks and generation, field-number reservation and well-known types.

## python-architect

Python 3.14 enterprise standards for writing, reviewing and scaffolding code.

### 1.4.2 (2026-10-12)
#### Added
- A rule to split a package on cohesion (two unrelated responsibilities, or no longer scannable) rather than to hit a file count, linking to the code-design refactor guidance.

### 1.4.1 (2026-07-10)
#### Added
- `testcontainers-python` for container-backed integration tests (real Postgres, Redis, Kafka and similar instead of mocked drivers), with a dedicated pytest marker excluded by default; pinned in the stack notes.

Note: there is no 1.4.0 release. The testcontainers change was committed as version 1.4.0 but never tagged or published, and 1.4.1 was a later patch bump that triggered the registry workflow without content changes. The tags are 1.0.0, 1.3.0, 1.4.1, 1.4.2.

### 1.3.0 (2026-07-08)
#### Added
- A strict `mypy.ini` template (strict baseline, extra checks, targeted overrides) and a curated `ruff.toml` for Python 3.14 whose rule families are mapped to the skill's sections, with carve-outs for Pydantic and FastAPI.
- Tooling section now categorizes ruff rule families, including the pytest-style family, and specifies mandatory CI gates.
- Guidance on `Enum`/`StrEnum`/`IntEnum` and on typed models (`dataclass`, `NamedTuple`, `TypedDict`) in place of raw dicts and tuples.
- Sections on generators versus iterators, mutable default arguments, ordering, and PEP 654 exception groups.

### 1.0.0 (2026-05-22)
Covers modern typing, immutable dataclasses, Protocol-based dependency injection, asyncio discipline, pytest, and psycopg with SQL kept in `.sql` files.

## react-architect

React 19 standards with strict TypeScript and feature-based structure.

### 1.0.0 (2026-05-22)
Covers hooks-first composition, TanStack Query for server state, zustand for cross-tree client state, Suspense and error boundaries at async boundaries, Radix for accessibility, and isolated feature folders, with boilerplate in a recipes file.

Patch release 1.0.1: added a rule to split folders on cohesion, not file count.

## repo-tooling-architect

Repo-root developer tooling: editor config, version pinning, task runner, CI, pre-commit, env handling and dependency updates.

### 1.4.0 (2026-10-14)
#### Added
- A `TASKFILE.md` reference with the task naming grammar, a canonical verb and module vocabulary, and a standard task set for Go libraries.

#### Changed
- The Go-library template was brought in line with that set (default task, dependency check, split scan).

### 1.3.0 (2026-09-27)
#### Added
- Docker-push-under-act gotchas: a registry-host variable to bypass a tunnel in front of a same-machine registry, host networking for the buildx builder, and the `tee`/`tail` exit-code trap that makes a failure look like a pass.

### 1.2.0 (2026-09-27)
#### Added
- A CI section: GitHub Actions by default, with `act` to run the same workflow locally when hosted runners are unavailable, covering `workflow_dispatch`-only triggers, `.actrc` and secrets-example conventions, task wiring, and an event-file approach for tag-gated jobs.

### 1.1.0 (2026-07-07)
#### Added
- A `module:verb` task naming convention so `task --list` groups alphabetically by module, with un-prefixed names reserved for repo-wide entry points and guidance on moving to `includes:` sub-taskfiles as a module grows.

#### Changed
- Taskfile examples were rewritten to the new pattern (for example `proto:generate`, `test:unit`, `docker:up`).

### 1.0.0 (2026-05-22)
Covers `.editorconfig` and `.gitignore` layouts, Taskfile as the default runner, dotenv-based configuration with secrets kept in an external manager, and Renovate update ranges.

## rest-api-architect

Cross-language, framework-agnostic REST conventions for designing and auditing endpoints.

### 1.1.0 (2026-07-18)
#### Added
- OpenAPI 3.1 as an automatically validated single source of truth: `redocly lint` in CI for syntax and consistency, and Scalar as a suggested renderer for interactive docs; both are pinned in the stack notes.

Patch release 1.1.1: cites RFC 9457 (which obsoletes 7807) for problem-details errors, corrects the Idempotency-Key reference to an IETF draft, and adds RFC 9457 notes to the payload examples.

### 1.0.0 (2026-05-22)
Covers resource URLs, snake_case JSON, cursor pagination, Idempotency-Key replays and ETag-based optimistic concurrency, with authentication patterns split into a separate reference file.

## reveal-js-architect

Architecture guidance for reveal.js 6 presentations, including the React wrapper.

### 1.0.0 (2026-07-16)
Covers section and fragment structure, HTML versus Markdown authoring, theming, plugin configuration, `Reveal.initialize()` options, vanilla setup and the `@revealjs/react` extension.

Patch releases 1.0.1-1.0.2: forbids mutating `position`, `overflow` or `display` on core `<section>` elements, fixes bundle import paths for reveal.js 6 (no `dist/` prefix, conditional-export entry points), and adds fixed-height slide canvas, nested-`em` typography and viewport-colour rules to avoid letterboxing.

## ros2-architect

ROS 2 workspace standards across Jazzy, Kilted and Lyrical, for scaffolding and reviewing packages.

### 1.0.0 (2026-05-22)
Covers colcon with ament_cmake/ament_python layouts, lifecycle nodes, explicit QoS profiles, services, actions and parameters, Python launch files, and reproducible cross-platform environments with Pixi and RoboStack, with C++ and Python treated equally and multi-distro parameterized templates.

## rsk-guide

Operator's guide to the `rsk` CLI for installing, pinning and syncing skills in a project, and to the `rsk mcp` server.

### 0.4.0 (2026-10-02)
#### Added
- Documentation of the `rsk mcp` server: its four primitives and the profile, propose, install flow, with a note that approval is enforced by the client via the `requiresUserInteraction` meta rather than by the skill.
- A wider trigger so the skill also applies when starting work in a project or scaffolding, not only when rsk is mentioned.

#### Changed
- `pin --remove` replaces `unpin` (kept as a hidden alias), and `--include personal|official` replaces the separate `--personal` and `--official` flags (also kept as hidden aliases).

#### Breaking
- `rsk catalog --bundle` and the positional `rsk catalog <name>` form are removed; use `rsk catalog bundles` to list bundles and `rsk catalog bundle <name>` to list one bundle's skills.

### 0.3.0 (2026-05-22)
Covers the declarative `.rsk/` project manifest, the consolidated command surface (`new`, `install`, `pin`, `update`, `status`, `list`), bundle and global installs, and the official Anthropic skill cache.

Patch release 0.3.1: republished to verify the registry publish flow, with no content change.

## secrets-architect

Standards for wiring credentials into repos, containers, systemd units and CI from a single external store consumed by reference.

### 1.1.0 (2026-10-10)

#### Added
- Build-secret rule: a Compose `build.secrets` entry must be sourced from the environment, never from a `file:` path outside the build context, because of the BuildKit/Bake filesystem-read sandbox.
- Pitfalls for private-module tokens used in a Go build step and for variables the caller forgets to export.

#### Changed
- The world-readable (644) file exception is generalized from a specific case to any non-root container reader.

Patch release 1.1.1: renamed the example CI token to `ci-modules`.

### 1.0.0 (2026-10-10)

Introduces the skill: one secret store consumed by reference, a decision matrix for choosing the mechanism per consumer (Compose secrets, `*_FILE`, systemd credentials, bind mounts, CI), a by-kind-then-owner layout with 700/600 permissions, `_FILE` naming, a per-secret migration workflow, a live verification checklist and a list of common pitfalls.

## security-reviewer

Cross-language security review covering injection, authn/authz, secrets, insecure defaults and dependency vulnerabilities, reported by severity with file and line references and fixes.

### 1.0.0 (2026-05-22)
First release. A two-pass security review (static analyzers first, then a read of the diff) that checks injection, authn/authz, secrets, insecure defaults, unsafe deserialization, CSRF/SSRF/IDOR, rate limiting and dependency hygiene. Findings go into a Critical/High/Medium/Low table with location, evidence and fix, and the skill states what it does not cover (penetration testing, threat modelling, compliance audits).

## skill-builder

Scaffolds a new ralvaskills skill from the spec, interview-first, without guessing.

### 1.0.0 (2026-05-22)
First release. An interview-first scaffolder for new skills: it asks about topic, category, version targets, bundle membership and cross-skill ties before writing anything, then generates the frontmatter and a section skeleton, decides whether STACK and RECIPES files are needed, lists the atomic SPECS.md edits, and ends with a validation checklist. Content authoring is handed back to the user.

## sql-architect

SQL standards for schema design, queries and migrations, with PostgreSQL as the primary engine and MySQL and SQLite differences noted.

### 1.0.0 (2026-05-22)
First release. Covers schema design (UUID v7 primary keys, declared foreign keys, NOT NULL by default, soft delete), naming, indexing, parameter-bound queries, N+1 prevention, transactions, forward-only migrations that stay safe on large tables, security, EXPLAIN-driven tuning and when to use JSON columns. PostgreSQL 18 is the primary engine, with PostgreSQL-specific and MySQL/SQLite notes split into separate reference files.

## study-artifact-builder

Builds a single-file interactive HTML artifact for studying a paper's pipeline or dataset until it can be defended from memory.

### 1.1.0 (2026-10-20)

#### Added
- A fixed explanation form for each pipeline stage: why it exists, inputs and outputs, paper-versus-code steps, a real example, measured figures, non-obvious details, consequences and what was not verified.
- Guidance on probing a lexical or rule-based stage on real data (copy the construction exactly, print distributions, sweep arbitrary thresholds, record the environment) with a runnable probe skeleton.
- Dataset checks for derived reference sets (whole-word presence, frequency outliers, coverage, consumer behaviour) and a numeric audit procedure for results tables.

#### Changed
- References to the shared contracts repository were renamed accordingly.

### 1.0.0 (2026-10-15)

Initial release: an artifact workflow covering source pinning, paper-versus-code separation, per-component notes, ablation toggles, a detailed SVG diagram and headless verification, with separate guides for pipelines and datasets and a recipes file of skeletons.

## tdd

Test-driven development with a red-green-refactor loop, integration-style tests and test-first feature and bug work.

### 1.0.0 (2026-05-22)
First release. A language-agnostic red-green-refactor workflow built on vertical slices (one test, then one implementation, repeated, starting with a tracer bullet) rather than writing all tests first, with a per-cycle checklist. It favours integration-style tests through public interfaces and ships supporting guides on deep modules, interface design, mocking, refactoring and writing good tests.

## ui-ux-architect

UI/UX standards for building components, design systems and accessible interfaces.

### 1.0.0 (2026-05-22)
First release. A UI/UX standard built on a WCAG 2.2 AA accessibility floor, Radix primitives with Tailwind 4 and shadcn/ui, design-token theming, four required async states (loading, error, empty, success), mobile-first layout, forms, motion, icons, internationalization and accessibility testing, with a design-system maturity ladder and reference implementations in a recipes file.

## uru-scientific-paper-architect

Formats scientific manuscripts to the Revista Tecnocientifica URU submission rules.

### 1.1.0 (2026-07-28)

#### Added
- Rule requiring every acronym to be expanded on first use in each manuscript section, plus a matching item in the review checklist.

### 1.0.0 (2026-07-17)

Initial release: a manuscript spec covering cover page fields, typography, article structure by type, figure/table/equation numbering, bracketed-numeric citations, reference formats and an ethics checklist.

## uru-thesis-architect

Interview-first drafter for URU undergraduate thesis chapters, written one section at a time in Spanish toward the jury's evaluation rubric.

### 0.1.0 (2026-07-17)

Initial release: drafts sub-sections iteratively in the URU chapter order, marks missing user data with explicit `[falta: ...]` tokens instead of inventing content, and bundles a self-contained copy of the URU 2020 thesis norms.

## uru-thesis-defense-architect

Designs URU thesis-defense slide decks as a slide-by-slide spec.

### 1.0.0 (2026-07-16)

Initial release: a 10-field interview protocol, a fixed nine-section institutional slide structure, Spanish-only content, logo placement rules, per-section content weighting and a review checklist. Patch release 1.0.1 only renamed the bundled logo asset.

## uru-thesis-reviewer

Continuous-feedback reviewer for URU theses that emits ordered diff files for the author to apply manually.

### 0.2.0 (2026-07-22)

#### Added
- Cross-session issue tracking with stable issue IDs, a status axis separate from severity, and mandatory carry-forward of unresolved issues from the previous session's index.
- A required reversal note whenever a decision is reverted, and tutor comments must be paired with verbatim quotes.
- A standard handoff file at the end of each session, and an index template with an issue-tracking table and a file map.

### 0.1.0 (2026-05-22)

Initial release: reviews substance, structure, prose and citations against the URU norms, with checklists and templates moved into side files and the norms document trimmed of OCR noise.

Patch release 0.1.1: generated output files now use lowercase, accent-free kebab-case names.

## website-concept-architect

Walks through designing a website concept before any code is written.

### 1.0.1 (2026-10-22)
#### Fixed
- The sample homepage wireframe uses a generic example instead of personal project details.

### 1.0.0 (2026-05-22)
First release. A six-stage interactive walk (purpose, audience, content inventory, tone, visual direction, synthesis) that ends in two or three genuinely distinct concept documents, each with an information architecture, homepage strategy, sample copy voice, an explicit list of what it sacrifices and an ASCII homepage wireframe, then hands off to ui-ux-architect.
