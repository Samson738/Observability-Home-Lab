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
