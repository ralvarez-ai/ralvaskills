# Observability - Implementation Recipes

Wiring code for the signals enforced in [SKILL.md](SKILL.md). Loaded on demand.

## 1. Correlation: `trace_id` in log lines

### Python (structlog + OTel)

```python
import structlog, opentelemetry.trace

def add_trace_context(_, __, event):
    span = opentelemetry.trace.get_current_span()
    if span.is_recording():
        ctx = span.get_span_context()
        event["trace_id"] = f"{ctx.trace_id:032x}"
        event["span_id"]  = f"{ctx.span_id:016x}"
    return event

structlog.configure(processors=[add_trace_context, structlog.processors.JSONRenderer()])
```

### Go (slog wrapper handler)

```go
type traceHandler struct {
    inner slog.Handler
}

func (h *traceHandler) Enabled(ctx context.Context, level slog.Level) bool {
    return h.inner.Enabled(ctx, level)
}

func (h *traceHandler) Handle(ctx context.Context, r slog.Record) error {
    if sc := trace.SpanContextFromContext(ctx); sc.IsValid() {
        r.AddAttrs(
            slog.String("trace_id", sc.TraceID().String()),
            slog.String("span_id", sc.SpanID().String()),
        )
    }
    return h.inner.Handle(ctx, r)
}

func (h *traceHandler) WithAttrs(attrs []slog.Attr) slog.Handler {
    return &traceHandler{inner: h.inner.WithAttrs(attrs)}
}

func (h *traceHandler) WithGroup(name string) slog.Handler {
    return &traceHandler{inner: h.inner.WithGroup(name)}
}
```

## 2. Full instrumentation stack - Go

```go
import (
    "context"
    "log/slog"
    "net/http"
    "os"

    "github.com/prometheus/client_golang/prometheus"
    "github.com/prometheus/client_golang/prometheus/promhttp"
    "go.opentelemetry.io/contrib/instrumentation/net/http/otelhttp"
    "go.opentelemetry.io/otel"
    "go.opentelemetry.io/otel/propagation"
    "go.opentelemetry.io/otel/trace"
)

// Metrics - register explicitly; use bounded status_class (2xx/4xx/5xx)
var httpRequests = prometheus.NewCounterVec(prometheus.CounterOpts{
    Namespace: "orders",
    Subsystem: "http",
    Name:      "requests_total",
    Help:      "HTTP requests by method, route, status_class.",
}, []string{"method", "route", "status_class"})

reg := prometheus.NewRegistry()
reg.MustRegister(httpRequests)
// EnableOpenMetrics: true is required for Prometheus exemplars (pair with
// Prometheus --enable-feature=exemplar-storage).
metricsHandler := promhttp.HandlerFor(reg, promhttp.HandlerOpts{
    EnableOpenMetrics: true,
})

// Tracing - set propagator explicitly (default is no-op)
tp := initTracerProvider()
otel.SetTracerProvider(tp)
otel.SetTextMapPropagator(propagation.NewCompositeTextMapPropagator(
    propagation.TraceContext{},
    propagation.Baggage{},
))
client := &http.Client{Transport: otelhttp.NewTransport(http.DefaultTransport)}
mux := http.NewServeMux()
mux.Handle("/metrics", metricsHandler)
handler := otelhttp.NewHandler(mux, "orders-api")

// Logging - pass *traceHandler pointer with slog JSONHandler on stderr (see §1)
logger := slog.New(&traceHandler{
    inner: slog.NewJSONHandler(os.Stderr, &slog.HandlerOptions{Level: slog.LevelInfo}),
})
slog.SetDefault(logger)
```

## 3. Full instrumentation stack - Python

```python
import logging
import sys

import structlog
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from prometheus_client import Counter

# Metrics - use bounded status_class (2xx/4xx/5xx)
http_requests = Counter(
    "orders_http_requests_total",
    "HTTP requests by method, route, status_class",
    ["method", "route", "status_class"],
)

# Tracing (ensure W3C TraceContext propagator is configured; it is the OTel default)
FastAPIInstrumentor().instrument_app(app)

# Logging - structlog JSON to stderr with trace context (see §1)
structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        add_trace_context,  # from §1
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.JSONRenderer(),
    ],
    logger_factory=structlog.PrintLoggerFactory(file=sys.stderr),
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
)
```

For Python exemplars, serve OpenMetrics exposition (`prometheus_client.openmetrics.exposition.generate_latest`) and scrape with Prometheus `--enable-feature=exemplar-storage`.

## 4. Default histogram buckets

For latency histograms, choose buckets explicitly - don't accept defaults.

```
[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10]   // seconds
```

Tune at the edges for the service's actual latency distribution; the middle bands are usually fine across services.

## 5. Sampling - env-var and Collector configuration

Head-only sampling (drops 90% of **all** traces, including errors - an SDK `SpanProcessor` cannot rescue head-dropped spans):

```
OTEL_TRACES_SAMPLER=parentbased_traceidratio
OTEL_TRACES_SAMPLER_ARG=0.1
```

Override to `1.0` in dev/staging.

For **100% error retention**, set the SDK to `OTEL_TRACES_SAMPLER=always_on` and run tail sampling in the OTel Collector (use trace-ID-aware load balancing if running multiple Collector replicas):

```yaml
processors:
  tail_sampling:
    decision_wait: 10s
    num_traces: 100000
    policies:
      - name: errors-policy
        type: status_code
        status_code: { status_codes: [ERROR] }
      - name: slow-traces
        type: latency
        latency: { threshold_ms: 1000 }
      - name: baseline-10pct
        type: probabilistic
        probabilistic: { sampling_percentage: 10 }
```
