# Evidence index

The claims from each block, with the file that proves each one. [All blocks](../README.md)

| Claim | Proof | Block |
| --- | --- | --- |
| Splunk runs as a systemd service: enabled at boot and active | [B0-01](../00-splunk-server/screenshots/B0-01-systemd-status.png) | 0 |
| The HTTP Event Collector accepted a test event and I found it by search | [B0-02](../00-splunk-server/screenshots/B0-02-hec-event-search.png) | 0 |
| The HEC test returned Success, with the token read from Splunk's configuration instead of typed | [B0-03](../00-splunk-server/screenshots/B0-03-hec-test-success.png) | 0 |
| The server runs on the Splunk Enterprise trial license, which expires on 20 February 2027 | [B0-04](../00-splunk-server/screenshots/B0-04-license-trial.png) | 0 |
| The lab_app index exists and holds the test events | [B0-05](../00-splunk-server/screenshots/B0-05-index-lab-app.png) | 0 |
| Receiving port 9997 is enabled for forwarders | [B0-06](../00-splunk-server/screenshots/B0-06-receiving-9997.png) | 0 |
| The HEC token is enabled and writes to lab_app | [B0-07](../00-splunk-server/screenshots/B0-07-hec-token-list.png) | 0 |
| The security group allows SSH from my own IP only, with no rule for port 8000 | [B0-08](../00-splunk-server/screenshots/B0-08-security-group.png) | 0 |
| Two VPCs are joined by a peering connection that is Active | [B1-02](../01-aws-networking/screenshots/B1-02-peering-active.png) | 1 |
| The private subnet's route table sends traffic for the other VPC to the peering connection | [B1-03](../01-aws-networking/screenshots/B1-03-route-table-lab-b.png) | 1 |
| The first instance reaches the second one's private address through the peering | [B1-04](../01-aws-networking/screenshots/B1-04-curl-success.png) | 1 |
| The second instance allows SSH, ping and port 8080 from the first VPC's range only | [B1-07](../01-aws-networking/screenshots/B1-07-security-group-lab-b.png) | 1 |
| With the port 8080 rule removed, Reachability Analyzer reports Not reachable | [B1-05](../01-aws-networking/screenshots/B1-05-drill-c-analyzer.png) | 1 |
| With the service stopped, the connection is refused | [B1-05](../01-aws-networking/screenshots/B1-05-drill-d-curl-refused.png) | 1 |
| Flow Logs recorded an ACCEPT on port 8080 and a REJECT on port 9999 | [B1-06](../01-aws-networking/screenshots/B1-06-flowlogs-reject.png) | 1 |
| The CloudWatch agent sends memory metrics from the instance | [B2-01](../02-cloudwatch-eventbridge/screenshots/B2-01-cwagent-memory-metric.png) | 2 |
| A memory alarm went to In alarm and back to OK | [B2-02](../02-cloudwatch-eventbridge/screenshots/B2-02-alarm-history.png) | 2 |
| The ALARM state emailed me through SNS | [B2-03](../02-cloudwatch-eventbridge/screenshots/B2-03-alarm-email.png) | 2 |
| An EventBridge rule watches for stopped and terminated instances | [B2-04](../02-cloudwatch-eventbridge/screenshots/B2-04-eventbridge-rule.png) | 2 |
| With the instance role removed, the agent logged a credentials error | [B2-05](../02-cloudwatch-eventbridge/screenshots/B2-05-agent-log-error.png) | 2 |
| An alarm with the wrong dimensions stays INSUFFICIENT_DATA | [B2-06](../02-cloudwatch-eventbridge/screenshots/B2-06-wrong-dimensions.png) | 2 |
| Stopping the instance emailed me the event | [B2-07](../02-cloudwatch-eventbridge/screenshots/B2-07-event-email.png) | 2 |
| The lab's alarms, rule, topic and instance were deleted afterwards | [B2-08](../02-cloudwatch-eventbridge/screenshots/B2-08-cleanup-check.png) | 2 |
| A slow request spends its time in the backend span | [B3-02](../03-opentelemetry-grafana/screenshots/B3-02-trace-waterfall-slow-span.png) | 3 |
| p95 request duration comes from the Prometheus histogram | [B3-03](../03-opentelemetry-grafana/screenshots/B3-03-p95-latency.png) | 3 |
| One trace ID finds the log lines of both services | [B3-04](../03-opentelemetry-grafana/screenshots/B3-04-loki-trace-id-search.png) | 3 |
| The same trace ID opens in Tempo and shows the backend error | [B3-05](../03-opentelemetry-grafana/screenshots/B3-05-tempo-same-trace-id.png) | 3 |
| Without instrumentation the backend logs an all-zero trace ID | [B3-06](../03-opentelemetry-grafana/screenshots/B3-06-drill-c-zero-trace-id.png) | 3 |
| A Grafana alert opened an iTop incident through the relay | [B4-03](../04-grafana-alert-itop/screenshots/B4-03-incident-created.png) | 4 |
| A repeat firing updated the open incident | [B4-04](../04-grafana-alert-itop/screenshots/B4-04-private-log-update.png) | 4 |
| After the incident was resolved, the next firing opened a new one | [B4-05](../04-grafana-alert-itop/screenshots/B4-05-new-incident-after-resolve.png) | 4 |
| The incident carries a handoff note and Origin Monitoring | [B4-08](../04-grafana-alert-itop/screenshots/B4-08-handoff-monitoring-origin.png) | 4 |
| With the relay stopped, the test notification is refused | [B4-09](../04-grafana-alert-itop/screenshots/B4-09-drill-b-relay-down.png) | 4 |
| A wrong iTop password shows as Invalid login in the relay log | [B4-11](../04-grafana-alert-itop/screenshots/B4-11-drill-a-invalid-login-and-fix.png) | 4 |
| A wrong token is rejected with 403, then accepted once corrected | [B4-06](../04-grafana-alert-itop/screenshots/B4-06-drill-c-403-then-200.png) | 4 |
| App logs reach Splunk Cloud over HEC | [B5-01](../05-splunk-cloud/screenshots/B5-01-curl-success.png) | 5 |
| A search finds the backend `db timeout` events | [B5-02](../05-splunk-cloud/screenshots/B5-02-search-results.png) | 5 |
| A Dashboard Studio chart shows them | [B5-03](../05-splunk-cloud/screenshots/B5-03-dashboard.png) | 5 |
| A scheduled alert fired on them | [B5-04](../05-splunk-cloud/screenshots/B5-04-triggered-alerts.png) | 5 |
| A wrong token and bad data return 403 and 400 | [B5-05](../05-splunk-cloud/screenshots/B5-05-hec-errors-token-and-data.png) | 5 |
| Splunk's own log records a disabled token and a wrong index | [B5-12](../05-splunk-cloud/screenshots/B5-12-internal-hec-errors.png) | 5 |
| The alert's search, schedule and time range | [B5-13](../05-splunk-cloud/screenshots/B5-13-alert-schedule.png) | 5 |
| The alert's trigger, throttle and action | [B5-14](../05-splunk-cloud/screenshots/B5-14-alert-trigger.png) | 5 |
