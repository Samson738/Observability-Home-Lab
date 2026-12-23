# Block 5: Splunk Cloud trial, from HEC to dashboard and alert

[← Block 4](../04-grafana-alert-itop/README.md) · [All blocks](../README.md)

Home lab, 23 December 2026. Splunk Cloud Platform free trial, with events sent from ap-south-1 (Mumbai). Status: Done.

## What I built

- An index, `lab_cloud`, and an HTTP Event Collector (HEC) token, `lab-hec`, limited to that index.
- 200 lines of the Block 3 backend's JSON logs, sent from `obs-lab` to Splunk Cloud over HEC.
- A search for `db timeout`, a Dashboard Studio column chart and a scheduled alert.

```mermaid
flowchart LR
  a["backend.log on obs-lab"] -->|"jq and curl over HTTPS"| h["HEC token lab-hec"]
  h --> i["index lab_cloud"]
  i --> s["search"]
  s --> d["dashboard"]
  s --> al["scheduled alert"]
```

## Evidence

![Column chart of db timeout events for the backend](screenshots/B5-03-dashboard.png)
*`db timeout` events by service in Splunk Cloud (home lab, 23 December 2026).*

| What it proves | File |
| --- | --- |
| Events reach Splunk Cloud over HEC | [B5-01](screenshots/B5-01-curl-success.png) |
| The search finds 32 `db timeout` events for the backend | [B5-02](screenshots/B5-02-search-results.png) |
| A Dashboard Studio column chart from that search | [B5-03](screenshots/B5-03-dashboard.png) |
| The scheduled alert fired | [B5-04](screenshots/B5-04-triggered-alerts.png) |
| The alert's settings: schedule, trigger and throttle | [B5-13](screenshots/B5-13-alert-schedule.png), [B5-14](screenshots/B5-14-alert-trigger.png) |
| Splunk's own log records the disabled token and the wrong index | [B5-12](screenshots/B5-12-internal-hec-errors.png) |

The server's public IP address and the Splunk host name are blacked out in the screenshots.

## Faults I made on purpose

| Drill | What I broke | What I saw | Fix | Proof |
| --- | --- | --- | --- | --- |
| A | Sent a made-up token | 403, `Invalid token` (code 4) | Sent the real token | [B5-05](screenshots/B5-05-hec-errors-token-and-data.png) |
| B | Sent cut-off JSON | 400, `Invalid data format` (code 6) | Sent complete JSON | [B5-05](screenshots/B5-05-hec-errors-token-and-data.png) |
| C | Disabled the token | 403; Splunk's log says `Token disabled` | Enabled it, then `Success` | [403](screenshots/B5-06-hec-errors-index-and-disabled.png), [log](screenshots/B5-12-internal-hec-errors.png), [fixed](screenshots/B5-07-token-enabled-again.png) |
| D | Asked for index `main`, which the token does not allow | 400, `Incorrect index` (code 7) | Removed `index` from the event | [B5-06](screenshots/B5-06-hec-errors-index-and-disabled.png) |

## What broke by accident and how I found it

1. **The first send failed on the certificate.** The trial's HEC port presented `SplunkServerDefaultCert`, which does not match its host name ([error](screenshots/B5-10-certificate-error.png)). I added `-k` for the lab tests only. `-k` skips the check, so I would not use it with a real token or real data.
2. **A bad paste gave `Invalid token`.** I printed the length of the token variable: it was 45 and then 107 instead of 36, so extra text had been pasted ([proof](screenshots/B5-11-token-length.png)).
3. **Every match was counted twice:** 32 events but a count of 64 ([proof](screenshots/B5-09-count-doubled.png)). My `| spath` step read fields that Splunk had already read. Without it the count was 32.

## What I would do differently

- Write a timestamp into the application log. It has none, so Splunk used the time I sent the events.
- Alert on a number that matters for the service, not on any single `db timeout`.

## Commands I want to remember

```bash
echo ${#HEC_TOKEN}   # a HEC token is 36 characters; this does not show the token
```

```
index=_internal sourcetype=splunkd HttpInputDataHandler
```

`curl -i` shows the HTTP status with the reply.

## Not done

- ITSI: the trial would not install it and asked for a support case ([proof](screenshots/B5-08-itsi-not-installable.png)). I studied it but did not run it.
- No forwarder, and no Splunk Cloud administration beyond one index and one token.
- Every send that worked had certificate checking turned off.
- Test data only.

## Files

- [`configs/`](configs/): the search, the alert settings and the HEC commands
- [Runbook: HEC returns an error](../runbooks/hec-returns-an-error.md)
- [Splunk Cloud and Splunk Enterprise: what I saw](../runbooks/splunk-cloud-vs-enterprise.md)
