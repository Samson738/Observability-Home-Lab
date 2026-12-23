# Observability home lab

**Splunk, AWS monitoring, OpenTelemetry, Grafana and incident management: built hands-on, broken on purpose, and written up with proof.**

This is practice work in my own accounts, not production work. December 2026.

**Tools:** Splunk Enterprise and Splunk Cloud · AWS (EC2, VPC, CloudWatch, SNS, EventBridge, IAM, Flow Logs) · OpenTelemetry · Grafana, Tempo, Loki, Prometheus · iTop (ITSM) · Linux, Docker, Python, bash

`6 blocks` · `17 deliberate faults` · `5 runbooks` · `64 screenshots`

## The blocks

| Block | What I built | What I practised |
| --- | --- | --- |
| 0 | [One Splunk Enterprise server](00-splunk-server/README.md) | Install from tarball, systemd, index, HEC, SSH tunnel |
| 1 | [AWS networking and Flow Logs](01-aws-networking/README.md) | VPC peering, route tables, security groups, Reachability Analyzer |
| 2 | [CloudWatch and EventBridge](02-cloudwatch-eventbridge/README.md) | CloudWatch agent, memory alarm, SNS email, EventBridge rule, IAM role |
| 3 | [OpenTelemetry and Grafana](03-opentelemetry-grafana/README.md) | Traces, p95 latency, logs tied to traces by trace ID |
| 4 | [Grafana alert to iTop incident](04-grafana-alert-itop/README.md) | Alert rule, webhook relay, iTop REST API, handoff note |
| 5 | [Splunk Cloud trial](05-splunk-cloud/README.md) | HEC, SPL search, dashboard, scheduled alert, HEC error codes |

## From a slow request to an incident

Blocks 3 to 5 use the same small application.

```mermaid
flowchart TD
  subgraph obs["obs-lab (EC2)"]
    app["frontend and backend<br/>Flask services"]
    lgtm["Grafana, Tempo,<br/>Loki, Prometheus"]
    relay["alert relay<br/>(Python)"]
  end
  itop["iTop incident<br/>on itop-lab (EC2)"]
  sc["Splunk Cloud trial<br/>search, dashboard, alert"]
  app -->|"OpenTelemetry"| lgtm
  lgtm -->|"alert webhook"| relay
  relay -->|"REST API"| itop
  app -->|"200 log lines over HEC"| sc
```

**A slow request, traced to the service that caused it** ([Block 3](03-opentelemetry-grafana/README.md))

![Trace waterfall: the backend span takes almost the whole request](03-opentelemetry-grafana/screenshots/B3-02-trace-waterfall-slow-span.png)

**An incident that the alert opened by itself, with a handoff note** ([Block 4](04-grafana-alert-itop/README.md))

![iTop incident opened by a Grafana alert, with a handoff note](04-grafana-alert-itop/screenshots/B4-08-handoff-monitoring-origin.png)

## Problems I hit, and what was wrong

| What I saw | What was wrong | Block |
| --- | --- | --- |
| My first server allowed SSH, HTTP and HTTPS from the whole internet | The launch wizard's default security group. A review of my screenshots showed it | [0](00-splunk-server/README.md#what-broke-and-how-i-found-it) |
| Reachability Analyzer said "Reachable" while `curl` timed out | I had left the destination port empty, so SSH counted | [1](01-aws-networking/README.md#what-broke-by-accident-and-how-i-found-it) |
| My alarm sent no email | A 300-second period, and no action for the ALARM state | [2](02-cloudwatch-eventbridge/README.md#what-broke-by-accident-and-how-i-found-it) |
| The p95 graph showed 2.2 s for requests that take 1.5 s | `histogram_quantile` estimates inside a bucket | [3](03-opentelemetry-grafana/README.md#two-things-to-read-correctly) |
| I could not resolve my first incident | iTop needs a service on resolve, and the organisation had no customer contract | [4](04-grafana-alert-itop/README.md#what-broke-by-accident-and-how-i-found-it) |
| Splunk counted every match twice | My `spath` step read fields that Splunk had already read | [5](05-splunk-cloud/README.md#what-broke-by-accident-and-how-i-found-it) |

## Runbooks

| Runbook | Open it when |
| --- | --- |
| [VPC peering](runbooks/vpc-peering-no-connectivity.md) | two instances cannot reach each other |
| [CloudWatch alarm](runbooks/alarm-insufficient-data-or-no-email.md) | an alarm shows INSUFFICIENT_DATA or sends no email |
| [Slow checkout](runbooks/checkout-slow-find-the-span.md) | checkout is slow or failing |
| [Alert without an incident](runbooks/alert-fired-no-incident.md) | an alert should have opened an incident and there is none |
| [HEC errors](runbooks/hec-returns-an-error.md) | Splunk rejects events sent over HEC |

Also: [Splunk Cloud and Splunk Enterprise, what I saw](runbooks/splunk-cloud-vs-enterprise.md).

## How I work in the lab

- Passwords and tokens are typed at hidden prompts or read from configuration. None are in this repository.
- Account IDs, public IP addresses, email addresses and token values are covered or cropped out of screenshots.
- Lab servers are deleted or stopped after use, to keep the bill small.
- Every block page says what I would do differently and what I did not do.

The claims from each block are listed with their proof in the [evidence index](docs/evidence-index.md).
