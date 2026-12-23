# Runbooks

One-page checklists for faults I practised in the lab.

| Runbook | Open it when | Block |
| --- | --- | --- |
| [VPC peering](vpc-peering-no-connectivity.md) | two instances cannot reach each other | [1](../01-aws-networking/README.md) |
| [CloudWatch alarm](alarm-insufficient-data-or-no-email.md) | an alarm shows INSUFFICIENT_DATA or sends no email | [2](../02-cloudwatch-eventbridge/README.md) |
| [Slow checkout](checkout-slow-find-the-span.md) | checkout is slow or failing | [3](../03-opentelemetry-grafana/README.md) |
| [Alert without an incident](alert-fired-no-incident.md) | an alert should have opened an incident and there is none | [4](../04-grafana-alert-itop/README.md) |
| [HEC errors](hec-returns-an-error.md) | Splunk rejects events sent over HEC | [5](../05-splunk-cloud/README.md) |

Notes from two blocks: [Splunk Cloud and Splunk Enterprise, what I saw](splunk-cloud-vs-enterprise.md).

[All blocks](../README.md)
