---
name: grafana-architect
version: 1.2.2
description: Grafana dashboards + alerts - dashboards-as-code (gcx, native provisioning, Terraform, Foundation SDK, Git Sync), per-service folders, one-question-per-panel, PromQL rate/histogram rules, unified alerting with routing/inhibition and runbooks, low-cardinality discipline. Use when designing dashboards, writing alert rules, or auditing.
---

# Grafana Architecture - Signal Consumption

How an operator *uses* what [observability-architect](../observability-architect/SKILL.md) emits. Dashboards, alerts, data sources, exploration. **Dashboards-as-code** via `gcx`, native file provisioning, Terraform (`grafana/grafana`), the Grafana Foundation SDK, or Git Sync is the default; the Grafana UI is for exploration, not authoring. Layouts, panel reference, and alert YAML in [RECIPES.md](RECIPES.md).

## 1. Dashboards-as-code workflow

Dashboards and alert rules live in the application repo (or a sibling `observability/` repo), versioned in git, and applied via modern Grafana 13+ as-code tooling: **`gcx`** (Grafana's official CLI for OSS/Enterprise v12+ and Cloud), **native file provisioning** (`/etc/grafana/provisioning/`), the **Terraform Grafana provider**, **Grafana Foundation SDK** (Go/TypeScript/Python generators), or **Git Sync**. Do **not** adopt Grizzly (`grr`) or `grafanactl` for new pipelines - both were archived in June 2026 (`grafana-cold-storage/grizzly` and `grafana/grafanactl`). Repo layout in [RECIPES § 1](RECIPES.md#1-observability-repo-layout).

- **Sync on merge to main** - staging on every push, prod on tagged releases (`gcx resources push -p ./resources/ --dry-run` in PRs). Dashboards drift only via reviewed PRs.
- **Never edit in the UI for production dashboards.** File-provisioned and `gcx`-managed resources lock or overwrite UI edits on sync; resolve by pulling the change into git JSON/YAML.
- **Exploration is different.** Build in the UI; once it earns a home, export and commit.

## 2. Folder organization - per service

One folder per service. Operators on call find dashboards by what they own, not by which team made them (teams reshuffle; services don't). Folder structure example in [RECIPES § 2](RECIPES.md#2-service-folder-layout).

- **Folder permissions match service ownership.**
- **General / platform dashboards** live in a top-level `Platform` folder owned by SRE.
- **No personal folders for production.**

## 3. Panel design - one question per panel

Every panel answers exactly one question. If the title is "stuff," redesign.

- **Panel title is a question or noun phrase:** `"Request rate (req/s)"`, `"p95 latency by route"`. Not `"Stats"`.
- **Y-axis unit is mandatory** - `seconds`, `bytes`, `req/s`, `percent`. Auto-formatting hides confusion.
- **Time range is consistent across the dashboard** unless the dashboard's purpose is the comparison.
- **Thresholds where they exist.** SLO at 99.9% gets a red line at 99.9%.
- **Legends are bounded.** Templatize the query (`sum by (route)`) to bound it. High natural cardinality -> heatmap or top-N.
- **Use `$__rate_interval` in `rate()` / `increase()`.** Never hardcode `[1m]` (misses scrapes when `scrape_interval` > 15s) or use `$__interval` (too short when zoomed in, producing gaps/spikes).
- **Always preserve `le` in histograms:** `histogram_quantile(0.95, sum by (le, route) (rate(http_request_duration_seconds_bucket[$__rate_interval])))`. Omitting `le` collapses buckets into invalid math; never average pre-computed quantiles across instances.

Panel-type reference (time series / stat / gauge / heatmap / bar / logs / traces / text) in [RECIPES § 3](RECIPES.md#3-panel-type-reference).

## 4. Variables and templating

Variables let one dashboard serve many slices.

- **Choose the environment variable shape to match your datasource layout:**
  - **Per-env datasources (`prometheus-prod`, `prometheus-staging`, see §6):** use a **`datasource` template variable** (`$datasource`, type `datasource`, query `prometheus`, regex `/^prometheus-(prod|staging)$/`) and bind every panel's `datasource.uid` to `${datasource}`. Label queries (`label_values(up, job)`) cannot cross separate datasources; scope them to `${datasource}`.
  - **Single multi-env datasource (e.g. Mimir/Thanos/VictoriaMetrics):** use an `environment` label variable from `label_values(up{job="$service"}, environment)`.
- **Standard variables** on every service dashboard: `$datasource` (or `$environment` for unified multi-env backends), `$service`, and `$region` if multi-region.
- **`All` is dangerous** on high-cardinality metrics - fans out into millions of series. Disable or restrict to a curated regex.
- **Don't split dashboards on an environment.** `Orders Prod` and `Orders Staging` are one dashboard switching `$datasource` (or `$environment`).

## 5. Alerting - Grafana unified alerting

Grafana Unified Alerting **embeds Alertmanager** (rules, contact points, notification policies, mute timings, silences, and inhibition rules). Alerts live alongside dashboards in git (provisioned via `/etc/grafana/provisioning/alerting/`, `gcx`, or Terraform). Full provisioning YAML in [RECIPES § 4](RECIPES.md#4-unified-alerting-provisioning-yaml).

### Alert hygiene

- **Every alert is actionable.** If the response is "I'll look in the morning," it's a dashboard, not an alert.
- **Two-tier severity:** `severity=page` (wakes someone) and `severity=ticket` (queues for next business day). No middle ground.
- **Multi-window, multi-burn-rate for SLOs (Google SRE Workbook Ch. 5):**
  - **Page (`severity=page`):** `(1h burn > 14.4x AND 5m burn > 14.4x) OR (6h burn > 6x AND 30m burn > 6x)` (2% of 30d budget in 1h, or 5% in 6h). Each tier **ANDs** a long and short window to suppress brief spikes and reset fast; tiers combine with **OR** so severe outages page within minutes, not hours.
  - **Ticket (`severity=ticket`):** `(3d burn > 1x AND 6h burn > 1x)` (10% of 30d budget in 3d).
  - Guard zero-traffic services against `0/0 = NaN` (use denominator check `> 0` or `or vector(0)` and intentional `noDataState`).
- **`for:` is mandatory.** Minimum `2m` on noisy signals; `5m`+ for slow burns.
- **Annotations include a `runbook_url`.** First thing on-call clicks; if it doesn't exist, the alert is half-built.
- **Group related alerts** under labels (`team`, `service`) so silencing and routing target the owning team.

### Notification policies and inhibition rules

- **Notification policies** route by matcher: `severity=page` -> paging contact point (short `group_wait` / `repeat_interval`), `severity=ticket` -> ticketing or async channel.
- **Route `alertname=DatasourceNoData` and `DatasourceError` explicitly** so broken scrapes alert platform SRE instead of silently disappearing or waking app teams.
- **Inhibition rules** suppress downstream noise during parent outages (e.g. cluster-down or datasource-down inhibits service-level error/latency pages sharing `cluster` / `env` labels).

### Alerts NOT to write

- **CPU > 80%.** Useless without context. Use saturation (run queue, GC) or RED (latency/errors) instead.
- **"Disk full" without `for:`** - needs `for: 15m` so log rotation spikes don't page.
- **Per-instance alerts on horizontally scaled services.** Fleet-level signal; one bad pod isn't a page.
- **Static thresholds on metrics that grow with traffic.** Use rate-of-change or anomaly instead.

## 6. Data sources

- **Provisioned via file provisioning, Terraform, or `gcx`**, not the UI. Datasource `.yaml` lives next to dashboards.
- **One data source per signal type per environment** (default single-instance layout): `prometheus-prod`, `prometheus-staging`, `loki-prod`, `tempo-prod`. Pair with a `$datasource` template variable (§4), or use a unified multi-env backend if you need `$environment` label queries across envs.
- **Service account tokens**, not personal API keys. Rotate quarterly.
- **Read-only data sources for dashboards.** Write access (Alertmanager mute rules, etc.) goes through dedicated service accounts with audit logging.

## 7. Permissions

- **Editor at the folder level.** A service team gets `Editor` on `Orders/`; everyone else has `Viewer`.
- **Admin sparingly.** Two or three admins per Grafana instance.
- **`Anonymous` access off** in any environment with non-public data - including staging.
- **SSO (SAML/OIDC) for humans**, service accounts for automation. No shared passwords.

## 8. Common pitfalls

Sprawl, unactionable alerts, raw-label dashboards, unit mixups, static thresholds, UI drift, panel overload - full list with diagnostics + fixes in [RECIPES § 5](RECIPES.md#5-common-pitfalls).

## 9. SLO dashboards - the special case

Every service has exactly one **SLO dashboard** showing:

- **Current SLO compliance** - percentage over the rolling window (last 30 days).
- **Error budget remaining** - `(1 - SLO_target) * total_requests` is the budget (allowed bad requests in the window, where `SLO_target` is a fraction such as `0.999`, not `99.9`); remaining = budget - bad requests so far, shown as a count and as a percentage of the budget.
- **Burn rate** - instantaneous burn rate, with fast/slow window thresholds visible as red lines.
- **Top contributors** - table of endpoints/operations driving the failure rate.

This dashboard is the single source of truth during an incident. Link to it from the runbook, the page, and the post-incident review.

## 10. Cross-skill ties

- [observability-architect](../observability-architect/SKILL.md) - produces what Grafana consumes. Naming and cardinality discipline established there must hold for queries here to work.
- [docker-architect §10](../docker-architect/SKILL.md#10-vulnerability-scanning---trivy) - Trivy scan results can be dashboards too (security metric over time).
- [rest-api-architect](../../protocols/rest-api-architect/SKILL.md) - SLO burn rate alerts reference REST status codes (`5xx` → error budget) and latency.
- [improve-codebase-architecture](../../refactoring/improve-codebase-architecture/SKILL.md) - friction visible in dashboards is input to architecture review.
- [grpc-architect §2](../../protocols/grpc-architect/SKILL.md) - gRPC status codes feed equivalent metrics; same SLO mechanics apply.
