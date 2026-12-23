# Runbook: HEC returns an error

Practised in my home lab, Block 5.

## Symptom

A script or app sends events to Splunk's HTTP Event Collector (HEC) and gets an error back.

## Checks

1. Read the HTTP status and the reply. `curl -i` shows both.

| Reply | Where to look |
| --- | --- |
| 403, code 4, `Invalid token` | The token value. `echo ${#HEC_TOKEN}` should print 36. |
| 403, code 1, `Token disabled` | Settings, Data inputs, HTTP Event Collector: enable the token. |
| 400, code 6, `Invalid data format` | The body: is the JSON complete? |
| 400, code 7, `Incorrect index` | The token's allowed indexes, and any `index` set in the event. |
| curl `(60)`, certificate error | The certificate does not match the host name. On the free trial, port 8088 uses Splunk's default certificate. |

2. Search Splunk's own log. `status_message` and `parsing_err` say what was wrong, and `source_IP` says which machine sent it.

```
index=_internal sourcetype=splunkd HttpInputDataHandler
```

3. Send one small test event. `{"text":"Success","code":0}` means HEC accepted it.

## Fix

Change the one thing the reply points to, then send the test event again.

See [Block 5](../05-splunk-cloud/README.md) for the drills behind this.
