# Runbook: checkout is slow or failing, find the span

Practised in my home lab, Block 3.

## Symptom

`/checkout` requests are slow (about 1.5 s) or return HTTP 500.

## Checks

Go in order, in Grafana → Explore.

1. **Confirm it.**
   Duration (Prometheus): `histogram_quantile(0.95, sum by (le, service_name) (rate(http_server_duration_milliseconds_bucket[5m])))`
   Errors (Loki): `{service_name="backend"} |= "db timeout"`
2. **Find example traces** (Tempo, TraceQL).
   Slow: `{ resource.service.name = "backend" && duration > 1s } with (most_recent=true)`
   Failing: `{ status = error }`
3. **Open a trace and find where the time or the error is.** If the backend span is almost as long as the whole request, the delay is in the backend, not the network.

   | In the waterfall | Meaning |
   |---|---|
   | Long backend span | The backend is slow |
   | Error on both backend and frontend | The backend's error surfaced upstream |
   | No backend span, frontend shows a connection error | The backend is down |
   | No backend span, but the call got an answer | The backend is not instrumented |

4. **Read the logs for that one request** (Loki), using its trace ID:
   `{service_name=~"frontend|backend"} |= "<trace-id>"`
5. **Escalate** with what, when, impact, the trace ID, what you checked and what should happen next.

## Cause

What I met in my lab:

- Slow: the app delays a quarter of backend calls by 1.5 s. In one trace the backend's `GET /price/<item>` span took 1.5 s of 1.51 s.
- Errors: 15% of backend calls return 500 and log `db timeout`.
- No backend span, and an all-zero trace ID in `backend.log`: the backend had been started without `opentelemetry-instrument` (drill).
- Frontend 500 and no backend spans: the backend was stopped (drill).

## Fix

- Slow or failing by design: nothing to fix in this lab. For a real service, pass the trace to its owner.
- Not instrumented: restart it with `opentelemetry-instrument --service_name backend python backend.py`.
- Stopped: start it again.
