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

Prerequisite: push `ralvaskills` `main` so CI publishes the 80 updated skills to `registry/index.json` (and update consumer locks via `rsk update` once published).

Audit active libraries and projects against the newly fixed rules, assets, and pitfalls:
- **Go libraries & services:** `.golangci.yml` `gosec.includes` allowlist bug & `golangci.doccheck.yml` (`default: none`); `check-no-separator-comments.sh` BRE regex; `sqlc` default vs `sqlx` fallback; `net/http` / `gin` auth+scope+timeout+body-cap checks; `singleflight` caller-ctx cancellation & `backoff` int64 shift overflow; `connectrpc` / `grpc` plaintext h2c, `MaxConnectionAge`, health-drain, `WithReadMaxBytes`; `wails` `Proxy.ServeHTTP` `RequestURI` & cookie jar; `testing/synctest` & `go test -race`.
- **Python services & notebooks:** `ruff.toml` (`FA` vs PEP 649, `TC` `runtime-evaluated-decorators`), `mypy.ini` (`namespace_packages = true`), `asyncio.get_event_loop()` on Python 3.14 (`get_running_loop()` + debug mode), FastAPI middleware LIFO / `ASGITransport` lifespan / `PATCH` `model_fields_set`, `psycopg` pool concurrency, `joblib.Memory` cache invalidation & stratified/grouped/temporal splits.
- **TypeScript / Web / UI / Storybook:** TS 7 / Zod 4 / `noEmit` vs `tsc -b` (`TS6310`) / `erasableSyntaxOnly`; Vitest `pool: "vmThreads"` with `jsdom`; Next.js 16 `useActionState` `prevState`, `layout.tsx` auth bypass, `"use cache"` / `updateTag()`; React `QueryErrorResetBoundary`; Storybook Vitest `setupFiles`/a11y annotations & MSW `initialize()`; Tailwind 4 scoped dark-mode tokens; `motion-designer` reduced-motion specificity; AI UI Markdown image exfiltration & URL-scheme sanitization; SVG XSS / static `<defs>` ID collisions.
- **Android / Kotlin:** Compose `collectAsStateWithLifecycle` & process-death state; `allowBackup="false"` API 31+ D2D `dataExtractionRules`; Keystore AES-GCM IV/invalidation; `NonCancellable` cleanup, `TimeoutCancellationException`, `ignoreUnknownKeys` on unknown enums, `data class` array equality.
- **Databases, Messaging, APIs & Security:** B-tree composite indexes (ESR equality-sort-range order); PgBouncer tx-mode vs `pg_advisory_lock` / session RLS; soft-delete partial `UNIQUE` indexes; lock-free DDL (`CONCURRENTLY`, `NOT VALID`); atomic outbox (`FOR UPDATE SKIP LOCKED`) & idempotency TOCTOU; REST idempotency (no 5xx caching, lock lease TTL, auth-scoped keys) & gzip weak ETag `If-Match`; SSRF (`172.16/12`, IPv6/mapped, redirects, DNS rebinding), Zip Slip, constant-time secret compare, Fetch Metadata CSRF.
- **Infra, CI/CD, Tooling & Robotics:** GitHub Actions (`release-please` token, `paths-ignore` required-check deadlock, shell injection in `run:`, `pull_request_target`, `golangci-lint-action` v2, retired `macos-14`); Dockerfiles (Go `/go/pkg/mod` cache mount, non-curl `HEALTHCHECK` on distroless/slim, `no-new-privileges`, exec-form SIGTERM); Taskfiles (`dotenv: ['.env.local', '.env']` override order, `ci:local:release` `.secrets` outside `--bind`); Grafana (migrate off archived Grizzly/`grafanactl` to `gcx`/provisioning/Terraform, fix burn-rate alerts); Observability (no UUIDs in Prometheus metric labels, Collector tail sampling for 100% error retention, stable OTel semconv); Secrets (`0644` tightening, Go cache mount vs secret widening, trailing newline); Traefik (`forwardedHeaders.trustedIPs`, socket-proxy `ENV`); ROS 2 (Kilted EOL -> Lyrical/Jazzy, `ROS_DOMAIN_ID`, `use_sim_time`).

Done when: every active library and project has been audited against the applicable sections above, fixes or repo-local backlog items are filed, and consumer `rsk.lock` / `.rsk/SKILLS.md` files are synced after publishing.
