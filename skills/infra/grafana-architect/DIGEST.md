# grafana-architect digest

Operator side of observability: dashboards and alerts as code (`gcx`, native provisioning, Terraform, Foundation SDK, Git Sync), one service per folder, one question per panel, actionable alerts.

## Always-on rules
- Dashboards and alerts live in git and sync via `gcx`, file provisioning, Terraform, Foundation SDK, or Git Sync (not archived Grizzly/`grr` or `grafanactl`).
- Sync staging on merge to main, prod on tagged releases; run `--dry-run` on PRs.
- Build in the UI only to explore; export and commit once a dashboard earns a home.
- One folder per service; folder permissions match service ownership; fleet dashboards go in top-level `Platform` (SRE).
- Every panel answers one question; title is a question or noun phrase; y-axis unit is mandatory.
- PromQL: use `$__rate_interval` in `rate()`/`increase()` and `sum by (le, ...)` before `histogram_quantile()`; never average quantiles.
- Keep time range consistent across a dashboard unless comparison is its purpose.
- Bound legends (`sum by (route)`); high-cardinality data becomes heatmap or top-N.
- Per-env datasources (`prometheus-prod`, `prometheus-staging`) require a `$datasource` variable wired to panel `datasource.uid`; use `label_values(..., environment)` only on a unified multi-env backend. Never split prod/staging dashboards.
- Every service has one SLO dashboard: compliance, error budget, burn rate, top contributors.
- Every alert is actionable; severity is two-tier (`severity=page`, `severity=ticket`).
- SLO alerts (SRE Workbook Ch. 5): page on `(1h > 14.4x AND 5m > 14.4x) OR (6h > 6x AND 30m > 6x)`; ticket on `(3d > 1x AND 6h > 1x)`; guard `0/0=NaN`.
- Unified Alerting embeds Alertmanager: configure notification policies (`page`/`ticket`, plus `DatasourceNoData`/`DatasourceError`) and inhibition rules. Group by `team` and `service`.
- Soft cap ~15 panels per dashboard; split beyond that.
- Data sources provisioned in git; service-account tokens rotated quarterly.

## Hard constraints
- Never edit production dashboards in the UI; pull changes into git JSON/YAML.
- `for:` is mandatory on every alert (`2m` min on noisy signals, `5m`+ on slow burns).
- `runbook_url` annotation is mandatory on every alert.
- No CPU > 80% alerts, no per-instance alerts on horizontally scaled services, no static thresholds on traffic-growing metrics.
- "Disk full" alerts need `for: 15m`.
- Anonymous access off in any non-public environment, staging included; SSO for humans.
- No personal folders for production; read-only data sources for dashboards.

Invoke the full skill when: designing dashboards or folder layout, writing alert rules or provisioning YAML, building SLO burn-rate alerts, configuring notification policies, or auditing Grafana drift.

Full guide: invoke the grafana-architect skill.
