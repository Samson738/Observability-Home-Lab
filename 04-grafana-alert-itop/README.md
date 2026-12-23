# Block 4: Grafana alert to iTop incident

[← Block 3](../03-opentelemetry-grafana/README.md) · [All blocks](../README.md) · [Block 5 →](../05-splunk-cloud/README.md)

Home lab, 23 December 2026. Region: ap-south-1 (Mumbai). Status: Done.

## What I built

- iTop 3.3.0 (open-source ITSM) on a second EC2 instance, `itop-lab` (Ubuntu 24.04, Apache, PHP, MariaDB), with ITIL Incident Management and sample data.
- A Grafana alert on `db timeout` log lines, sent by webhook to a small Python relay on `obs-lab`.
- The relay uses iTop's REST API: it opens an incident, or adds to the one already open with the same title.
- iTop accepts HTTP only from the `obs-lab` security group. I reached it from my laptop through an SSH tunnel.

The names `svc_splunk` and `Splunk Relay` come from an earlier design that used Splunk for the alert.

```mermaid
flowchart LR
  l["Loki logs"] --> r["Grafana alert rule"]
  r -->|"webhook with token"| p["relay on port 8080"]
  p -->|"open incident with this title?"| i["iTop REST API"]
  i -->|"no: create"| n["new incident"]
  i -->|"yes: update"| u["Private log entry"]
```

## Evidence

![Incident opened by the alert, with a handoff note and a repeat entry](screenshots/B4-08-handoff-monitoring-origin.png)
*Incident I-000005: opened by the alert, Origin `Monitoring`, with a handoff note and the relay's `Alert fired again` entry (home lab; iTop shows its own time zone, 4.5 hours behind IST).*

| What it proves | File |
| --- | --- |
| iTop is installed with sample data | [B4-00](screenshots/B4-00-itop-welcome.png) |
| The REST API created a test incident from `obs-lab` | [B4-01](screenshots/B4-01-curl-incident.png) |
| The alert rule: the query, a threshold above 2, checked every minute, sent to `lab-relay` | [B4-02](screenshots/B4-02-alert-config.png) |
| The alert opened an incident by itself, priority High | [B4-03](screenshots/B4-03-incident-created.png) |
| A repeat firing added to the open incident | [B4-04](screenshots/B4-04-private-log-update.png) |
| After that incident was resolved, the next firing opened a new one | [B4-05](screenshots/B4-05-new-incident-after-resolve.png) |
| The trace quoted in the handoff: the backend returned 500 after 1.5 s | [B4-07](screenshots/B4-07-trace-for-handoff.png) |

The handoff note records what happened, when, the impact, the evidence, what was checked and the next step.

## Faults I made on purpose

| Drill | What I broke | What I saw | Fix | Proof |
| --- | --- | --- | --- | --- |
| A | Started the relay with a wrong iTop password | Test: `500`. Relay log: `iTop error 1: Error: Invalid login` | Entered the right password and restarted the relay | [500](screenshots/B4-10-drill-a-grafana-500.png), [log](screenshots/B4-11-drill-a-invalid-login-and-fix.png), [fixed](screenshots/B4-12-drill-a-restored.png) |
| B | Stopped the relay | Test: `connection refused` | Started it again | [test result](screenshots/B4-09-drill-b-relay-down.png) |
| C | Gave the relay a new token and left the old one in Grafana | `403` once a minute in the relay log | Put the new token in the contact point | [403 then 200](screenshots/B4-06-drill-c-403-then-200.png) |

## What broke by accident and how I found it

1. **I launched `itop-lab` on Ubuntu 26.04.** `apt` could not find `php-imap`, so nothing was installed. I relaunched on 24.04.
2. **The iTop setup failed at 30%.** I had chosen "Create a new database" although the database already existed. "Use the existing database" worked.
3. **The first API call from `obs-lab` timed out.** It had no rule for port 80. I could not change an IP range rule into a security group rule, so I deleted it and added a new one.
4. **Grafana stopped responding.** Its container had exited and has no restart policy. I started it and the two services again.
5. **I made the contact point an Email one instead of Webhook.**
6. **I could not resolve the first incident.** Service is mandatory on resolve, and the `Demo` organisation had no customer contract, so the list was empty. I added a contract with a service.

The checks in order are in the [runbook](../runbooks/alert-fired-no-incident.md).

## What I would do differently

- Send the token in a header, not in the URL: the relay's log records the full URL, so I hid the token every time I read it.
- Run the relay as a service behind a production web server, not Flask's development server.
- Set iTop's time zone to mine.
- Make the alert link open somewhere the on-call person can reach; it points to `localhost`.
- Send `origin` from the start: iTop filled in `Phone` until the relay set `monitoring`.

## Commands I want to remember

```bash
pgrep -af relay.py
curl -s -o /dev/null -w '%{http_code}\n' -X POST http://localhost:8080/alert
sed 's/token=[^ ]*/token=HIDDEN/' ~/labapp/relay.out | tail -n 5
```

## Not done

- The relay ignores Grafana's "resolved" notice, so nothing closes by itself.
- No escalation or SLA rules.
- Plain HTTP between the lab instances.

## Files

- [`configs/`](configs/): the relay and the alert rule. Passwords and the token are entered at a hidden prompt and are not stored here.
- [Runbook: alert fired but no incident](../runbooks/alert-fired-no-incident.md)
