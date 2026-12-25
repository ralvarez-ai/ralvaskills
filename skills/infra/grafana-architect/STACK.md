# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| Grafana | 13.0 | Dashboards + unified alerting (embedded Alertmanager) + explore |
| gcx | current release | Official Grafana CLI for OSS/Enterprise v12+ and Cloud (replaces archived Grizzly and `grafanactl`) |
| Grafana Foundation SDK / Terraform | current release | Programmatic dashboard generation and declarative resource provisioning |
| Prometheus | 3.11 | Default metrics data source (see [observability-architect](../observability-architect/STACK.md)) |
| Loki | 3.7 | Default logs data source (when used) |
| Tempo | 2.10 | Default traces data source (when used) |

## Notes

- **Dashboards-as-code via `gcx`, native file provisioning, Terraform (`grafana/grafana`), Foundation SDK, or Git Sync** is the default. Both Grizzly (`grr`) and `grafanactl` were archived in June 2026 - do not use them for new pipelines. The Grafana UI is for exploration; production dashboards live in git.
- **Single Grafana instance with per-environment data sources** (rather than per-env Grafana instances). Data source names: `prometheus-prod`, `prometheus-staging`, `loki-prod`. Bind panels to a `$datasource` template variable so one dashboard serves both envs (use `$environment` label queries only when backed by a unified multi-env store).
- **Unified alerting** (built-in since Grafana 8) **embeds Alertmanager** (notification policies, contact points, mute timings, silences, and inhibition rules). Route `severity=page`, `severity=ticket`, and `DatasourceNoData`/`DatasourceError` explicitly.
- **No anonymous access**, even in staging. SAML/OIDC for humans; service-account tokens for `gcx` + CI automation.
- **Folder permissions** match service ownership. Editors of a service's folder = the team that owns the service. SRE / Platform admin handles cross-service concerns.
- **Pin Grafana to a specific minor version** (e.g. 13.0.x) in deployment manifests; bump via Renovate per [repo-tooling-architect](../../tooling/repo-tooling-architect/SKILL.md). Major upgrades go through a staging run + dashboard render diff before production.

_Last reviewed: 2026-12-25_
_Skill version at last review: 1.2.0_
