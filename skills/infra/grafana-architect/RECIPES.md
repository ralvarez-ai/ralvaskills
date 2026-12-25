# Grafana - Reference Templates

Layouts, panel reference, and Unified Alerting provisioning YAML for the rules in [SKILL.md](SKILL.md). Loaded on demand.

## 1. Observability repo layout

```
observability/
├── provisioning/                      # native file provisioning (OSS/self-hosted)
│   ├── datasources/prometheus.yaml
│   ├── dashboards/providers.yaml
│   └── alerting/
│       ├── orders-slo.yaml
│       └── policies.yaml              # notification policies + inhibition rules
├── resources/                         # manifests pushed via `gcx resources push`
│   └── orders/
│       ├── orders-api-overview.json
│       ├── orders-database.json
│       └── orders-slo.json
└── scripts/                           # optional Foundation SDK generators
    └── generate-dashboard.go
```

- **Sync on merge to main.** CI runs `gcx resources push -p ./resources/ --dry-run` on PRs, applies against staging on push to `main`, and applies against production on tagged releases (or syncs via Terraform / Git Sync / mounted provisioning files).
- **Never edit in the UI for production dashboards.** File-provisioned and `gcx`-managed resources overwrite or lock UI edits; resolve by pulling the change into git JSON/YAML and committing it.
- **Exploration dashboards are different.** Build them in the UI; once they earn a permanent home, export and commit.

## 2. Service folder layout

```
Orders                    ← service folder
├── API overview         ← entry-point dashboard for the service
├── Database             ← specific subsystem
├── Queue                ← specific subsystem
├── SLO                  ← burn rate + error budget
└── Runbook links        ← links to runbook docs
```

- **Folder permissions match service ownership.** Editors of `Orders/` = the team that owns the Orders service.
- **General dashboards** (infrastructure overview, fleet-wide cost) live in a top-level `Platform` folder owned by SRE.
- **No personal folders for production.**

## 3. Panel-type reference

| Type | Use for |
|---|---|
| **Time series** | Default. Rates, latencies, gauges over time. |
| **Stat (single value)** | One number that matters right now: current error rate, in-flight requests, last-deploy timestamp. |
| **Gauge** | A single value against a known scale (CPU%, error-budget %). Use sparingly. |
| **Heatmap** | Distribution over time (latency histogram). When line-per-bucket would be unreadable. |
| **Bar chart / Table** | Top-N: top 10 slow endpoints, top 10 noisy errors. |
| **Logs panel** | Live tail of structured logs filtered by query. Pairs with traces panel for incident investigation. |
| **Traces panel** | Recent traces matching a service/operation filter. |
| **Text / Markdown** | Section headers, runbook links, oncall context. |

## 4. Unified Alerting provisioning YAML

Multi-window, multi-burn-rate SLO alerts (Google SRE Workbook Ch. 5: fast `1h AND 5m @ 14.4x` **OR** slow `6h AND 30m @ 6x`, expressed as two `severity: page` rules in the same group so either firing pages). Zero-traffic `0/0 = NaN` is guarded with `or vector(0)` and `noDataState: OK` (use `NoData` only on scrape-health alerts where missing data means the target is down).

```yaml
# observability/provisioning/alerting/orders-slo.yaml
apiVersion: 1
groups:
  - orgId: 1
    name: orders-slo-burn
    folder: Orders
    interval: 1m
    rules:
      - uid: orders-slo-fast-burn
        title: "Orders API - fast burn (14.4x: 1h and 5m)"
        condition: C
        for: 2m
        noDataState: OK        # ratio uses `or vector(0)` to avoid 0/0 NaN false alarms
        execErrState: Error
        labels:
          severity: page
          team: orders
          service: orders
        annotations:
          summary: "Orders API burning 30d error budget at >14.4x (2%+/hour)"
          runbook_url: "https://wiki.example.com/runbooks/orders-api-burn"
        data:
          - refId: A
            relativeTimeRange: { from: 3600, to: 0 }
            datasourceUid: prometheus-prod
            model:
              refId: A
              # 1h error ratio > 14.4 * (1 - 0.999); guard 0/0 when traffic is zero.
              expr: >-
                (
                  (sum(rate(orders_http_requests_total{status_class="5xx"}[1h])) / sum(rate(orders_http_requests_total[1h])))
                  > bool (14.4 * 0.001)
                ) or vector(0)
          - refId: B
            relativeTimeRange: { from: 300, to: 0 }
            datasourceUid: prometheus-prod
            model:
              refId: B
              expr: >-
                (
                  (sum(rate(orders_http_requests_total{status_class="5xx"}[5m])) / sum(rate(orders_http_requests_total[5m])))
                  > bool (14.4 * 0.001)
                ) or vector(0)
          - refId: C
            relativeTimeRange: { from: 0, to: 0 }
            datasourceUid: __expr__
            model:
              refId: C
              type: math
              expression: "$A == 1 && $B == 1"

      - uid: orders-slo-slow-burn
        title: "Orders API - slow burn (6x: 6h and 30m)"
        condition: C
        for: 5m
        noDataState: OK
        execErrState: Error
        labels:
          severity: page
          team: orders
          service: orders
        annotations:
          summary: "Orders API burning 30d error budget at >6x (5%+/6h)"
          runbook_url: "https://wiki.example.com/runbooks/orders-api-burn"
        data:
          - refId: A
            relativeTimeRange: { from: 21600, to: 0 }
            datasourceUid: prometheus-prod
            model:
              refId: A
              expr: >-
                (
                  (sum(rate(orders_http_requests_total{status_class="5xx"}[6h])) / sum(rate(orders_http_requests_total[6h])))
                  > bool (6 * 0.001)
                ) or vector(0)
          - refId: B
            relativeTimeRange: { from: 1800, to: 0 }
            datasourceUid: prometheus-prod
            model:
              refId: B
              expr: >-
                (
                  (sum(rate(orders_http_requests_total{status_class="5xx"}[30m])) / sum(rate(orders_http_requests_total[30m])))
                  > bool (6 * 0.001)
                ) or vector(0)
          - refId: C
            relativeTimeRange: { from: 0, to: 0 }
            datasourceUid: __expr__
            model:
              refId: C
              type: math
              expression: "$A == 1 && $B == 1"
```

- A panel and its alert rule are version-controlled together. Note: in Grafana Alerting, `A` and `B` must be instant queries (`instant: true`) when evaluated by a math expression `$A == 1 && $B == 1`; confirm with `GET /api/v1/provisioning/alert-rules/export` after prototyping in the UI.
- `for:` is mandatory - minimum `2m` on noisy signals; `5m`+ for slow burns.
- `runbook_url` annotation is mandatory - the first thing on-call clicks.
- Pair with a `policies.yaml` defining Notification Policies (`severity=page`, `severity=ticket`, `alertname=DatasourceNoData` / `DatasourceError`) and Inhibition Rules (suppress service pages during cluster/datasource outages).

## 5. Common pitfalls

- **Dashboard sprawl.** Every engineer creates a "my service" dashboard; six versions exist; nobody knows which is current. Per-service folder owned by the service team is the structural fix; one canonical dashboard per question.
- **Unactionable alerts.** Alerts that fire without a clear response erode trust. Review every page-severity alert quarterly; delete or downgrade what no one actioned.
- **Dashboards built on raw labels.** Direct PromQL on `request_id` (unbounded cardinality) is slow and wrong. Build on templatized labels per [observability-architect §2](../observability-architect/SKILL.md#2-metrics-prometheus).
- **Mixing units silently.** A panel showing both `_seconds` and `_milliseconds` lies. Convert at query time (`* 1000`) or set the unit explicitly.
- **Static-threshold alerts.** A threshold that worked at 100 req/s breaks at 1000. Use SLO-based alerts (burn rate) for traffic-relative signals.
- **Edit-in-UI drift.** Production dashboards edited in the Grafana UI bypass review. Detect with `gcx resources push --dry-run` (or Terraform plan / Git Sync diff); fix by pulling the change into git JSON/YAML.
- **Too many panels.** A scroll-forever dashboard means nothing gets read. Soft cap: ~15 panels per dashboard. Beyond that, split.
