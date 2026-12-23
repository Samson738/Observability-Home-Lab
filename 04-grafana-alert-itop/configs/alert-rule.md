# Grafana alert rule and contact point (home lab)

**Rule** `lab-db-timeouts` (Grafana-managed, Loki), folder `lab`

```
sum by (service_name) (count_over_time({service_name="backend"} |= "db timeout" [5m]))
```

| Setting | Value |
|---|---|
| Condition | is above 2 |
| Evaluate every | 1m |
| Pending period | 0 |
| No data | Normal |
| Execution error | Error |
| Group wait | 1m |
| Repeat interval | 5m |

**Contact point** `lab-relay`, type Webhook

```
http://host.docker.internal:8080/alert?token=<RELAY_TOKEN>
```

The token is set when the relay starts and is not stored in this repository.
