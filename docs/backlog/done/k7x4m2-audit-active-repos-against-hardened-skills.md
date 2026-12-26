---
title: Audit active libraries and projects against hardened 80-skill catalogue
priority: p1
section: ralvaskills
topics:
    - skills
    - audit
    - rollout
---
Source: 80-skill catalogue hardening pass in commit `9aca232` (`feat(skills): harden 80 skills from full audit`, all Tiers 0-4 complete; `adhd-mode` unchanged).

Prerequisite (done 2026-12-25): `ralvaskills` `main` pushed (`69f4641..0b8306f`), `publish-registry.yml` published all 80 updated skills to `registry/index.json` (CI commit `fc08aae`, live index verified), and `ralvaskills` itself refreshed via `rsk update` (`site:check` green; `.rsk/SKILLS.md` ~4438 tokens vs 4000 default tracked in `q7m2xd`).

Scope (surveyed 2026-12-25): **121 unique primary repos** (111 with `.rsk/rsk.mod`) across `~/Dev/active/libraries` (21 repos across 5 org folders) and `~/Dev/active/projects` (100 unique repos across 10 org folders). Excludes 22 git worktrees (`*.wt/*`, `*-lint`, etc.), `projects/web-review-2026-12-09/`, and 2 duplicate checkouts under `projects/ralvarez-studio/` whose canonical copies live under `libraries/ralvarez-studio/`. Execute in four blast-radius-ordered waves:
- **Wave 1 — Shared libraries** (`~/Dev/active/libraries`, 21 repos: Go, Kotlin/Android, TS/UI/Storybook, APIs/Proto, Studio libs).
- **Wave 2 — Apps, infra, edu & robotics** (`~/Dev/active/projects`, 24 repos: app services, homelab/infra, edu/thesis, commerce, ROS 2/robotics).
- **Wave 3 — AI, tooling, personal & external** (`~/Dev/active/projects`, 23 repos: AI configs/CLI incl. `ralvaskills`, personal sites/tools, external ML).
- **Wave 4 — Studio projects** (`~/Dev/active/projects/ralvarez-studio`, 53 unique repos: Go/Python/TS services, benchmarks, notebooks, Docker/PLC tooling).

Audit active libraries and projects against the newly fixed rules, assets, and pitfalls:
- **Go libraries & services:** `.golangci.yml` `gosec.includes` allowlist bug & `golangci.doccheck.yml` (`default: none`); `check-no-separator-comments.sh` BRE regex; `sqlc` default vs `sqlx` fallback; `net/http` / `gin` auth+scope+timeout+body-cap checks; `singleflight` caller-ctx cancellation & `backoff` int64 shift overflow; `connectrpc` / `grpc` plaintext h2c, `MaxConnectionAge`, health-drain, `WithReadMaxBytes`; `wails` `Proxy.ServeHTTP` `RequestURI` & cookie jar; `testing/synctest` & `go test -race`.
- **Python services & notebooks:** `ruff.toml` (`FA` vs PEP 649, `TC` `runtime-evaluated-decorators`), `mypy.ini` (`namespace_packages = true`), `asyncio.get_event_loop()` on Python 3.14 (`get_running_loop()` + debug mode), FastAPI middleware LIFO / `ASGITransport` lifespan / `PATCH` `model_fields_set`, `psycopg` pool concurrency, `joblib.Memory` cache invalidation & stratified/grouped/temporal splits.
- **TypeScript / Web / UI / Storybook:** TS 7 / Zod 4 / `noEmit` vs `tsc -b` (`TS6310`) / `erasableSyntaxOnly`; Vitest `pool: "vmThreads"` with `jsdom`; Next.js 16 `useActionState` `prevState`, `layout.tsx` auth bypass, `"use cache"` / `updateTag()`; React `QueryErrorResetBoundary`; Storybook Vitest `setupFiles`/a11y annotations & MSW `initialize()`; Tailwind 4 scoped dark-mode tokens; `motion-designer` reduced-motion specificity; AI UI Markdown image exfiltration & URL-scheme sanitization; SVG XSS / static `<defs>` ID collisions.
- **Android / Kotlin:** Compose `collectAsStateWithLifecycle` & process-death state; `allowBackup="false"` API 31+ D2D `dataExtractionRules`; Keystore AES-GCM IV/invalidation; `NonCancellable` cleanup, `TimeoutCancellationException`, `ignoreUnknownKeys` on unknown enums, `data class` array equality.
- **Databases, Messaging, APIs & Security:** B-tree composite indexes (ESR equality-sort-range order); PgBouncer tx-mode vs `pg_advisory_lock` / session RLS; soft-delete partial `UNIQUE` indexes; lock-free DDL (`CONCURRENTLY`, `NOT VALID`); atomic outbox (`FOR UPDATE SKIP LOCKED`) & idempotency TOCTOU; REST idempotency (no 5xx caching, lock lease TTL, auth-scoped keys) & gzip weak ETag `If-Match`; SSRF (`172.16/12`, IPv6/mapped, redirects, DNS rebinding), Zip Slip, constant-time secret compare, Fetch Metadata CSRF.
- **Infra, CI/CD, Tooling & Robotics:** GitHub Actions (`release-please` token, `paths-ignore` required-check deadlock, shell injection in `run:`, `pull_request_target`, `golangci-lint-action` v2, retired `macos-14`); Dockerfiles (Go `/go/pkg/mod` cache mount, non-curl `HEALTHCHECK` on distroless/slim, `no-new-privileges`, exec-form SIGTERM); Taskfiles (`dotenv: ['.env.local', '.env']` override order, `ci:local:release` `.secrets` outside `--bind`); Grafana (migrate off archived Grizzly/`grafanactl` to `gcx`/provisioning/Terraform, fix burn-rate alerts); Observability (no UUIDs in Prometheus metric labels, Collector tail sampling for 100% error retention, stable OTel semconv); Secrets (`0644` tightening, Go cache mount vs secret widening, trailing newline); Traefik (`forwardedHeaders.trustedIPs`, socket-proxy `ENV`); ROS 2 (Kilted EOL -> Lyrical/Jazzy, `ROS_DOMAIN_ID`, `use_sim_time`).

## Progress (2026-12-25)

All **4 waves (121 unique primary repos)** have been audited, safe Critical/High/Medium fixes applied & verified, and **137 GPG-signed Conventional Commits** created across **78 modified repos** (all local, unpushed; no `rsk update`, no applied SQL migrations edited, pre-existing unrelated dirty files & `.rsk/*` untouched):
- **Wave 1 (21 shared libraries, 19 modified):** **48 commits** (incl. `ralvarez-go/lib` `c1fe70c` after deduping `fmt:check:` in `Taskfile.yml`). **117/117** newly exposed `gosec` findings cleared to 0.
- **Wave 2 (24 project repos, 20 modified):** **29 commits** (incl. all 5/5 Critical repos: `klevor`, `ralvadocket`, `repuestos-edge-insiders`, `ralvagym`, `ralvafi`).
- **Wave 3 (23 AI/tooling/personal/external repos, 7 modified):** **15 commits** (incl. `ralvaskills` `388e1db`, `8fef829`, `6651670`, `31644dd`, `43fb4ab`; `m2p` `fc40e58`, `1a5ad39`; `ralvarez.dev` `f2374e5`, `9e914a6`, `47e6861`; `skills` `564523c`).
- **Wave 4 (53 unique studio repos, 32 modified):** **45 commits** (all 46 bare-SHA malformed `uses:` lines restored, validated `CHECKED=17 BARE_SHA=0`, plus security/Docker/lint/MD-exfil/path-traversal hardening).

### Uncommitted / skipped during commit (surgical hold-backs)
- `automation-labs-coding-agents-benchmarks`: 2 filtered commits held back (permission timeout): `chore(docker): keep secrets off cache mounts` (`Dockerfile`, `Dockerfile.worker`, `Dockerfile.checker`, `Dockerfile.mcp`) and `chore(lint): enable all gosec rules and race` (`.golangci.yml`, `Taskfile.yml`).
- `repuestos-edge-insiders/web/tsconfig.app.json`: excluded (pre-existing duplicate `exactOptionalPropertyTypes` key).
- `ralvarez.dev/.storybook/preview.ts`: excluded (entire `.storybook/` dir untracked; part of uncommitted Storybook work).
- Heavily mixed WIP files left unstaged intentionally (see Wave 2/4 commit logs: `uns-platform/deploy/compose.{isolation,load-test-local-containers}.yaml`, `ralvadocket/Taskfile.yml` `client:test` hunk, `repuestos-edge-insiders` Android Phase 3 WIP files, `ralvapass` landing WIP).

### Wave 1 — Shared libraries (21 repos, `~/Dev/active/libraries`): audited, fixed, `gosec` cleared & committed
- All targeted Wave 1 fixes applied & verified (Go `lib`, `busbar`, `identity`, `finance`, `repokit`, `stylekit`, `notifier`, `fx`; API contracts `contracts`, `uns-contracts`; Kotlin `shared`, `identity`, `compose`, `charts`; TS `ui`, `charts`, `tokens`; Studio `scada-kit`, `busbar-py`). `uns` & `.github` clean.
- **All 117 newly exposed `gosec` findings cleared to 0** across all 5 Go libraries (`repokit`: 1→0, `finance`: 11→0, `identity`+`gin`: 40→0, `automation-labs-busbar`: 16→0, `lib`: 49→0 across 14 modules), either fixed properly or narrowly annotated with real rationale.
- **Deferred (Wave 1):** `ralvarez-kt/compose` (70 errors) & `charts` (13 errors) `explicitApi()` reverted pending visibility pass; `ralvarez-kt/identity` `MockEngine`/`runTest` (deps absent); `ralvarez-ts/ui` `Error.isError` (absent in TS 7.0.2 `ES2022` lib) & Storybook 11 vs TS 7 pairing (also `scada-kit`); `scada-kit` 91 CSS-only `<defs>` refs; `busbar-py` `shell=True` in `cli.py:247,258` (CLI contract); pre-existing `notifier` stale `sqlc diff`, `fx` dirty `go.sum` (`postgres`), `contracts` missing `gen/ts/`.

### Wave 2 — Apps, infra, edu & robotics (24 repos, `~/Dev/active/projects`): audited, fixed & committed
- **Critical fixed (5/5 repos):**
  - `teamsteelbot/klevor`: added `docker-socket-proxy` (removed `user: root` + rw `docker.sock` on `alloy`), disabled Grafana anonymous Admin, required `${GRAFANA_ADMIN_PASSWORD:?}`, bound host ports to `127.0.0.1:`, hardened all 7 services (`no-new-privileges:true`), non-root `USER` + Python `HEALTHCHECK` in `log-test/Dockerfile`, `editable: false` datasources.
  - `ralvarez-apps/ralvadocket`: scoped `idempotency.Config.Owner` to `subjectOf(c)` + unit test; `ci.yml` scoped `cancel-in-progress`; `.secrets` moved outside `--bind`; `-race`, `dotenv` order, `.golangci.yml` (`gosec.includes` & `sqlclosecheck` removed), default TLS 1.2+ rejecting remote plaintext bearer tokens, gRPC `MaxConnectionAge` + `NOT_SERVING` drain, `no-new-privileges`, `sharing=locked`, Storybook `a11yAddonAnnotations`, `Mark.tsx` `useId()`, `erasableSyntaxOnly` (web).
  - `repuestos-edge/repuestos-edge-insiders`: restored bare-SHA `uses:` prefixes (`ci.yml`: 12, `release.yml`: 19), `umask 077` token writes, `-race`, `.golangci.yml` (`go: "1.27"`, `shadow` comment, `gosec.includes` & `sqlclosecheck` removed), `.golangci.doccheck.yml` v2 migration, forward-only `00045_shipment_items_partial_unique.sql`, `Taskfile.yml` fixes (`compose.yaml`, Windows `2>nul`, `-race`), `compose.yaml` hardening, UTC `time.Now().UTC()`, `QueryErrorResetBoundary`/`AppErrorBoundary`. *(Manual step needed: `chmod 600 .env && chmod 644 Dockerfile.dev` — interactive prompt timed out.)*
  - `ralvarez-apps/ralvagym`: restored bare-SHA `uses:` (11 lines), `.golangci.yml` (`gosec.includes` & `sqlclosecheck`), Android `dataExtractionRules`, `-race`, `FamilyMark.tsx` `useId()`, reduced-motion without `!important`, `erasableSyntaxOnly` (site).
  - `ralvarez-apps/ralvafi`: restored bare-SHA `uses:` in `deploy-site.yml` (3) & `check-site.yml` (3), scoped `cancel-in-progress`, `-race`, `.secrets` outside `--bind`, `dotenv` order, `.golangci.yml` `gosec.includes`, Android `dataExtractionRules` + `collectAsStateWithLifecycle()`, gRPC `MaxConnectionAge` + `Unmap()`, `compose*.yaml` `no-new-privileges`, `sharing=locked`, Storybook `a11yAddonAnnotations`, reduced-motion `0.01ms`, `erasableSyntaxOnly` (site). *(Upstream: `profiles_owner_name_unique` belongs in `go.ralva.dev/finance`.)*
- **High/Medium fixed across remaining 16 repos:** `autoreports`, `product-photo-editor` (SSRF `validateDownloadUrl`), `ralvabacklog`, `ralvaledger`, `ralvapass`, `ralvarates` (gRPC `NOT_SERVING` drain + `MaxConnectionAge` + PgBouncer comment), `ralvasend` (`singleflight` `WithoutCancel` + timeout + test), `wro-fe-2027` (`X-Frame-Options` + CSP), `go-vanity` (verified clean), `homelab` (`dozzle-socket-proxy`, `chmod 700`/`600`, stopped stdout password print, `no-new-privileges`, `dotenv` order), `uns-platform` (`.golangci.yml`, `.golangci.doccheck.yml` v2, ERE separator script, 17 Dockerfiles split secret/cache mounts, `promtail-socket-proxy`, `no-new-privileges`, `${...:-...}` dev JWT, `TimeChart` `useId()`, `dotenv`), `uns-thesis` (pinned `actions/checkout`), `vtitan` (both `.golangci.yml`, `hugo-docs.yml` dead `if:`, `exec` in `Dockerfile.ml-service`, `no-new-privileges`, `.secrets` trailing newline, Ruff/mypy updates), `repuestos-edge-brand`, `repuestos-edge-site`, `repuestos-edge-skills` (hardcoded local paths removed). Clean/docs/scaffold: `ralvacar`, `ralvamedia`, `ralvacommerce`.

### Wave 3 — AI, tooling, personal & external (23 repos): audited, fixed & committed
- `m2p`: restored bare-SHA `uses:` (`ci.yml`: 3, `release.yml`: 2) + `-race` (`golangci-lint` 0 issues).
- `ralvarez.dev`: restored bare-SHA `uses:` (`ci.yml`: 2, `sync-projects.yml`: 3), `erasableSyntaxOnly`, Storybook `a11y: { test: 'error' }`, `dotenv` order.
- `ralvaskills`: bounded `extractTarball` in `internal/source/registry.go` (`DefaultMaxTotalBytes` 32 MiB, `DefaultMaxFileBytes` 8 MiB, `DefaultMaxFiles` 2000) + tests; removed `gosec.includes:` in `.golangci.yml` & cleared all findings (`golangci-lint` 0 issues); `site/tsconfig.json` `erasableSyntaxOnly`; `FamilyMark.tsx` `useId()`; `Taskfile.yml` `-race` + `dotenv` (`site` build & prerender pass).
- `ralvarezdev/skills`: removed `finance-platform` leak from `go-library-builder` asset CI + added `-race`.
- `kaucrow`, `ports` (already clean), `cdg` (`ignore_missing_imports` comment), `ingenieria-control-ml` (data-leakage note in cell 6, outputs preserved).
- Flagged untouched: `chezmoi/tasks/secrets.yml` (`chmod 644` inside `0700` dirs for uid 65532), `zed/config/settings.json` (personal config).

### Wave 4 — Studio projects (53 unique repos, `~/Dev/active/projects/ralvarez-studio/`): audited, fixed & committed
- **All 46 bare-SHA malformed `uses:` lines restored** across 10 repos (`agents4plc-harbor`, `autoplc`, `explainers`, `openhands-plc`, `openplc-scan-recorder`, `planttalk-components`, `plc-memories`, `plc-platform-py`, `plc-prompts`, `plclang`) — validated `CHECKED=17 BARE_SHA=0`.
- **High/Medium fixed across 22+ additional repos:**
  - `openplc` (`os.OpenRoot` Zip-Slip/path-traversal guard + test, Dockerfile split, `docker.sock:ro` + `no-new-privileges`, `gosec.includes`, `-race`).
  - `blackboard` (`chmod 700 .compose-secrets` preserving uid 65532/10001 read, `docker.sock:ro` + `no-new-privileges`, `gosec.includes`, `DependencyDiagram.tsx` `useId()`, `-race`).
  - `openhands-plc` (`Markdown.tsx` `ImageRenderer` blocking external image exfil + 3 tests, `dotenv`, Ruff `FA` removed + `py315`).
  - `plc-workbench` (`Markdown.tsx` `ImageRenderer` + test, `pool: "forks"`, `a11yAddonAnnotations`, `dotenv`, `sqlclosecheck`).
  - `plc-platform`, `coding-agents-benchmarks`, `codesys`, `tiaportal` (secret/cache mount splits, `gosec.includes`/`sqlclosecheck`, `no-new-privileges`, `http.Client` timeout, `dotenv`, `-race`).
  - `agent-runtime`, `apiatlas` (`Graph.tsx` `useId()`, `http.Client` timeout), `codex-atlas`, `idebridge` (loopback warn), `mando` (`exclude_unset=True`), `mcp-solver`, `iec-diagrams` (`pool: "forks"`), `plcverif-viz`, `snap`, `vtscada-testing` (`get_running_loop()`), `openevolve-plc`, `plcruntime`, `plcopenxml`, `st-corpus`, `sandbox-tmpfs-bench`, `planttalk-components` (`erasableSyntaxOnly`), `openplc-scan-recorder` (`DEFAULT_BRANCH` env var, `-race`), `plclang` (`-race`), `plc-platform-py` (Ruff `FA` removed + `py315`).

### Follow-up pass (2026-12-26, +16 GPG-signed local commits, unpushed)
- **Item 1 quick cleanups (done, except manual `chmod`):**
  - `repuestos-edge-insiders` `b59ad2b`: `chore(web): document skipLibCheck setting` (confirmed no duplicate `exactOptionalPropertyTypes` key exists).
  - `automation-labs-coding-agents-benchmarks` `31e30a49` (`chore(docker): keep secrets off cache mounts`) and `45daabaf` (`chore(lint): enable all gosec rules and race`, filtered `Taskfile.yml` without `contracts/gen/go` hunks).
- **Item 2 `gosec` cleanup (Wave 2 & Wave 4):**
  - Wave 2: `ralvafi` `b204c651` (`21→0`, 360 passed `-race -short` on touched pkgs; 3 pre-existing unrelated repo-wide failures), `ralvagym` `60cd40b` (`53 [2.15]/66 [2.16]→0`, 339 passed `-race -short`; 2 pre-existing unrelated), `ralvadocket` `51e94e4` (`74→38`, all 36 clean-file findings cleared; 38 deferred in 9 pre-existing dirty files with `contracts/gen/` import WIP), `repuestos-edge-insiders` (`0→0`, no commit needed).
  - Wave 4: `openplc` `96fe18a` (`58→0`, 560 passed `-race`), `agent-runtime` `3b1d9fc` (`25→0`, 359 passed `-race`), `blackboard` `343d641` (`21→0`, 1000 passed, 1 pre-existing SIGHUP fail in `internal/playground/app/exit_unix_test.go:178`), `codesys` `8487d46` (`12→0`, full `golangci-lint run ./...` 0 issues), `apiatlas` `fd32c8d` (`6→0`, 508 passed, 2 pre-existing/timing fails), `idebridge` (`0→0`, all 4 modules Linux + Windows clean, no commit needed).
  - `coding-agents-benchmarks` (read-only): `internal/checkersvc/board_client_test.go:32,36,41,65` compile error (`blackboard.Evidence` passed instead of `blackboard.ReplayRequest` per `blackboard@v1.11.0`); partial `cmd/...` `gosec` shows 9 issues (2 G101, 7 G115).
- **Item 3 `.golangci.yml` v2 schema fixes (all 5 pass `golangci-lint config verify`):**
  - `uns-platform` `a8f2467` (65-module `go.work`), `codesys` `675a8b9`, `idebridge` `069260e`, `plc-workbench` `b79cfd6` (`go test -race -count=1 ./...` pass), `tiaportal` `dc58660` (`go test -race -count=1 ./...` pass).
- **Item 4 follow-up pass (2026-12-26, +8 GPG-signed local commits across 7 repos, unpushed; `vtitan` omitted per user):**
  - `ralvarez-go/finance` `fb36c6f`: `feat(db): scope profile name uniqueness to live rows` (`067_profiles_owner_name_live_index.sql`, `sqlc` clean, 45/45 unit tests pass).
  - `coding-agents-benchmarks` `3ab53cf`: `feat(db): scope api key uniqueness to active rows` (`00089_api_keys_provider_label_live_index.sql`, `sqlc` clean).
  - `coding-agents-benchmarks` `ed94b79c`: `fix(security): clear cmd gosec findings` (7/9 `cmd/` issues cleared; 2 remain in dirty `cmd/bench-worker/worker.go:642,671`; `./cmd/server/...` 0 issues, 64 passed `-race -short`).
  - `ralvarez-go/notifier` `f3acc0b`: `chore(db): regenerate stale sqlc models` (`postgres/db/models.go`, `sqlc diff` clean, `postgres` tests pass).
  - `ralvarez-kt/compose` `a226b00`: `refactor(api): enable explicit api mode` (12 files, `./gradlew check` pass).
  - `ralvarez-kt/charts` `fb378b5`: `refactor(api): enable explicit api mode` (5 files, `./gradlew check` pass).
  - `ralvarez-kt/identity` `827d098`: `test(http): use ktor mock engine and runTest` (4 files, `./gradlew check` pass).
  - `automation-labs-scada-kit` `a3f3f21`: CSS-only `<defs>` ID scoping via `var(--pt-def-<id>, url(#<id>))` across 21 CSS files / 94 rules (24 files; fixed 2 active collisions `lp-clip`/`ls-clip`; 308/308 tests + Chromium 1260 Playwright pass).
  - Manual `chmod` verified: `repuestos-edge-insiders/.env` is `0600`, `Dockerfile.dev` is `0644`.

- **Optional/deferred pass (2026-12-26, +4 GPG-signed local commits, unpushed):**
  - `ralvadocket` `6ed6b12`: `38→0` `gosec` findings across all 9 pre-existing dirty files (filtered index staging; `contracts/gen/` import WIP left unstaged; 189 passed `-race -short`).
  - `automation-labs-coding-agents-benchmarks` `f5c0b23`: `cmd/bench-worker/worker.go:642,671` filtered RNG seed annotations (`./cmd/...` now `0` `gosec` issues; `contracts/gen/go/openapi/apigen` import WIP left unstaged). Root cause of `internal/checkersvc/board_client_test.go:32,36,41,65` identified: `1274efa3` bumped `blackboard` to `v1.11.0`, which moved `remote.Client.Replay()` to `/v2/replay` + `ReplayRequest`, while `internal/checkersvc/handlers.go` still serves `/v1/replay` (`board_client_test.go` reverted clean; temporary compile check revealed **60 `gosec` issues** in `internal/...`).
  - `ralvarez-go/fx` `e20ad71`: `build(deps): update pgtest and tidy go.sum` (`go mod tidy` fixed missing `go.sum` entries; `go vet` + `go test -race -short` pass).
  - `ralvarez-apis/contracts` `0a5ab29`: `feat(finance): generate typescript proto clients` (added `buf.build/bufbuild/es:v2.16.0` to `finance/v2/buf.gen.yaml`; generated `finance/v2/gen/ts/proto/`).
  - Manual `chmod` verified: `automation-labs-openevolve-plc/.env` is now `0600`.

### Final rollout (2026-12-26)
- **`automation-labs-coding-agents-benchmarks` closed out:**
  - `af285535`: `feat(checkersvc): migrate replay to v2 protocol` (`/v1/replay` → `/v2/replay` + `blackboard.ReplayRequest` matching `blackboard@v1.11.0`; 35/35 passed `-race -short`).
  - `894d64cc`: `fix(security): clear internal gosec findings` (**60→0** across `internal/...`; 1783 pass, 7 skip + 19/19 `jobcompact`; all 11 dirty `contracts/gen/` import WIP files left unstaged).
- **Pushes:** **73/76** repos with tracked upstreams pushed cleanly (**277 commits** via `git push`, plus `ralvaskills` on this close-out commit):
  - **3 failed (left untouched, no force-push):** `automation-labs-busbar` (diverged `31` behind / `7` ahead), `ralvarez-ts/ui` (diverged `5` behind / `17` ahead), `external/ingenieria-control-ml` (external repo `Galuito/ingenieria-control-ml`).
  - **9 skipped (no upstream):** `product-photo-editor`, `ralvacar`, `codex-atlas`, `iec-st-lsp`, `openhands-plc`, `plc-skills`, `plcopenxml`, `plcopenxml-py`, `plcopenxml-ts`.
- **`rsk update --skip-permissions -y`:** **109/109 OK, 0 FAIL** across consumer repos with `.rsk/rsk.mod` (`ralvaskills` refreshed earlier; 4000-token `.rsk/SKILLS.md` budget warnings remain tracked in `ralvaskills#q7m2xd`).
- **Omitted:** `vtitan` ROS 2 Kilted → Jazzy/Lyrical (omitted per user request).

Done (2026-12-26): all four waves (121 unique primary repos) audited, hardened, `gosec` cleared across target repos, commits pushed where fast-forward/permitted, and consumer `.rsk/rsk.lock` / `.rsk/SKILLS.md` synced via `rsk update`.
