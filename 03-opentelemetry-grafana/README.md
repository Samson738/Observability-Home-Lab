# Block 3: OpenTelemetry traces, metrics and logs in Grafana

[← Block 2](../02-cloudwatch-eventbridge/README.md) · [All blocks](../README.md) · [Block 4 →](../04-grafana-alert-itop/README.md)

Home lab, 23 December 2026. Region: ap-south-1 (Mumbai). Status: Done.

## What I built

- One EC2 instance (`obs-lab`, Amazon Linux 2023) running `grafana/otel-lgtm` in Docker: an OpenTelemetry collector, Tempo, Loki, Prometheus and Grafana in one container, meant for development and testing.
- Two small Flask services, `frontend` and `backend`, started with OpenTelemetry's automatic instrumentation for Python.
- JSON logs that carry the trace ID, so a log line can be matched to its trace.
- The backend is slow a quarter of the time and fails 15% of the time, on purpose.

```mermaid
flowchart LR
  u["curl traffic"] --> f["frontend"]
  f --> b["backend"]
  f -->|"OTLP"| c["collector in otel-lgtm"]
  b -->|"OTLP"| c
  c --> t["Tempo: traces"]
  c --> l["Loki: logs"]
  c --> p["Prometheus: metrics"]
  t --> g["Grafana"]
  l --> g
  p --> g
```

## Evidence

![Trace waterfall: the backend span takes almost the whole request](screenshots/B3-02-trace-waterfall-slow-span.png)
*A 1.51 s request: the backend's `GET /price/<item>` span takes 1.5 s of it (home lab, 23 December 2026).*

| What it proves | File |
| --- | --- |
| Loki, Prometheus and Tempo are connected to Grafana | [B3-01](screenshots/B3-01-lgtm-datasources.png) |
| A slow trace, with the time spent in the backend | [B3-02](screenshots/B3-02-trace-waterfall-slow-span.png) |
| p95 request duration from the Prometheus histogram | [B3-03](screenshots/B3-03-p95-latency.png) |
| Searching one trace ID in Loki returns the log lines of both services | [B3-04](screenshots/B3-04-loki-trace-id-search.png) |
| The same trace ID opens in Tempo, with a 500 error in the backend | [B3-05](screenshots/B3-05-tempo-same-trace-id.png) |
| Without instrumentation, the backend logs an all-zero trace ID | [B3-06](screenshots/B3-06-drill-c-zero-trace-id.png) |

## Faults I made or built in

| Drill | What was broken | What I saw | Proof |
| --- | --- | --- | --- |
| A. Slow dependency | Built in: some backend calls sleep 1.5 s | Slow traces, with the time in the backend span | [B3-02](screenshots/B3-02-trace-waterfall-slow-span.png) |
| B. Errors | Built in: some backend calls return 500 | An error trace (56.84 ms), and `db timeout` in Loki with the same trace ID | [B3-04](screenshots/B3-04-loki-trace-id-search.png), [B3-05](screenshots/B3-05-tempo-same-trace-id.png) |
| C. Broken propagation | Started the backend as plain `python backend.py` | Its trace IDs were all zeros | [B3-06](screenshots/B3-06-drill-c-zero-trace-id.png) |
| D. Dependency down | Stopped the backend | Checkout failed within 11 to 14 ms | No screenshot kept |

## Two things to read correctly

- **The p95 graph shows about 2.2 s, but slow requests take 1.5 s.** `histogram_quantile` estimates inside a bucket. A 1.5 s request lands in the bucket from 1 s to 2.5 s, so the estimate can sit well above the real value.
- **A TraceQL search does not return the newest traces by default.** `with (most_recent=true)` does.

## What I would do differently

- Give the container a restart policy. Later the same day it was found stopped and had to be started by hand.
- Run the two services under systemd, so they come back after a reboot.

## Commands I want to remember

```bash
sudo docker start lgtm
cd ~/labapp && source ~/venv/bin/activate
OTEL_METRIC_EXPORT_INTERVAL=10000 nohup opentelemetry-instrument --service_name backend python backend.py > backend.out 2>&1 &
OTEL_METRIC_EXPORT_INTERVAL=10000 nohup opentelemetry-instrument --service_name frontend python frontend.py > frontend.out 2>&1 &
```

## Not done

- No custom spans, saved dashboard, SLO or sampling setup.
- Two toy services only.

## Files

- [`configs/`](configs/): the two services, the log helper and the queries
- [Runbook: checkout is slow or failing, find the span](../runbooks/checkout-slow-find-the-span.md)
