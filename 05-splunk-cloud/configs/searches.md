# Block 5: search, alert and HEC commands

## The search

```
index=lab_cloud sourcetype=labapp:json msg="db timeout"
| stats count by service
```

## The alert, `lab-cloud-db-timeouts`

| Setting | Value |
| --- | --- |
| Type | Scheduled, cron `*/5 * * * *` |
| Time range | Last 60 minutes |
| Expires | 24 hours |
| Trigger | Once, when the number of results is greater than 0 |
| Throttle | 30 minutes |
| Action | Add to Triggered Alerts, severity High |

The dashboard, `lab-cloud-dashboard`, is a Dashboard Studio column chart of the same search.

## Sending events over HEC

The token is typed at a hidden prompt and is not stored anywhere in this repository. Run each block on its own.

```bash
read -s -p 'HEC token: ' HEC_TOKEN && export HEC_TOKEN
```

```bash
read -r -p 'Splunk address: ' U; H=${U#https://}; export HEC_URL="https://inputs.${H%%/*}:8088/services/collector/event"
```

```bash
curl -sS "$HEC_URL" -H "Authorization: Splunk $HEC_TOKEN" \
  -d '{"event":{"msg":"hello from the lab","service":"frontend"},"sourcetype":"labapp:json"}'
```

```bash
head -n 200 /var/log/labapp/backend.log \
  | jq -c '{event: ., sourcetype: "labapp:json"}' \
  | curl -sS "$HEC_URL" -H "Authorization: Splunk $HEC_TOKEN" --data-binary @-
```

On the free trial these stop with a certificate error, because port 8088 presents Splunk's default certificate. For the lab tests only I added `-k`, which turns certificate checking off. Do not do that with a real token or real data.
