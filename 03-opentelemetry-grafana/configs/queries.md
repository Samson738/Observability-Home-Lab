# Queries used in Block 3 (Grafana → Explore)

**Tempo (TraceQL)**

```
{ resource.service.name = "backend" && duration > 1s } with (most_recent=true)
{ status = error }
```

**Prometheus: p95 request duration by service**

```
histogram_quantile(0.95, sum by (le, service_name) (rate(http_server_duration_milliseconds_bucket[5m])))
```

**Loki**

```
{service_name="backend"} |= "db timeout"
{service_name=~"frontend|backend"} |= "<trace-id>"
```
