# Evidence index

Every claim on the front page, with the file that proves it.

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
