# Runbook: a Grafana alert should have opened an iTop incident and there is none

Practised in my home lab, Block 4.

## Symptom

The app is failing, or an alert is expected, and no new incident appears in iTop.

The chain is: app log, Loki, Grafana alert rule, webhook contact point, relay on port 8080, iTop REST API. Each check below proves one link.

## Checks

Go in order. Replace the `<...>` parts. Run the commands on the app host.

1. **Did the rule fire?** Grafana → Alerting → Alert rules → `lab-db-timeouts`. `Normal` means nothing is sent. The rule needs 3 or more of these lines in 5 minutes (Explore → Loki):
   `{service_name="backend"} |= "db timeout"`
2. **Is an incident already open?** The relay updates an open incident with the same title instead of creating another. Look in Incident Management → Incidents → Open, then in that ticket's Private log for `Alert fired again`.
3. **Does the contact point get through?** Open `lab-relay` and click Test. This is quicker than waiting for Grafana to resend. A successful test writes to its own ticket, `[LAB] TestAlert on unknown-service`.

   | Test says | Meaning |
   |---|---|
   | `connection refused` | Nothing is listening on 8080: the relay is down |
   | status `403` | The token in the URL is wrong |
   | status `500` | The relay got the call and failed while working: read `relay.out` |
   | sent successfully | Grafana can reach the relay: go back to checks 1 and 2 |

4. **Is the relay running and listening?**
   `pgrep -af relay.py`
   `curl -s -o /dev/null -w '%{http_code}\n' -X POST http://localhost:8080/alert`
   `403` means it is listening (this call sends no token). `000` means nothing is.
5. **What did the relay receive?** Hide the token before reading or sharing the log:
   `sed 's/token=[^ ]*/token=HIDDEN/' ~/labapp/relay.out | tail -n 5`
   No new `POST` lines means Grafana is not calling. Check that its container is up: `sudo docker ps`.
6. **Can the relay's account use iTop?** `curl` asks for the password:
   `curl -s -u svc_splunk --data-urlencode 'json_data={"operation":"list_operations"}' 'http://<itop-private-ip>/itop/webservices/rest.php?version=1.3'`
   `"code":0` is good. A timeout points to the network: iTop's security group must allow HTTP 80 from the app host's security group. `"code":1` is the login: check the password and the user's profiles (REST Services User and Support Agent).

## Cause

What I met in my lab:

- Relay stopped (drill): the Test said `connection refused`.
- Wrong iTop password (drill): the Test said `500`, and `relay.out` showed `iTop error 1: Error: Invalid login`.
- Wrong token (drill): `403` in `relay.out` once a minute until the contact point URL was corrected.
- No new incident after I resolved the old one: the rule was `Normal`. The incident opened after I restarted the test traffic.

## Fix

- Relay down or wrong password: set `ITOP_URL`, `ITOP_USER` and `ITOP_ORG`, enter `ITOP_PASS` and `RELAY_TOKEN` at a hidden prompt (`read -rs`), start [relay.py](../04-grafana-alert-itop/configs/relay.py), then Test again.
- Wrong token: put the relay's current token in the contact point URL, Test, then save.
- Rule `Normal`: check that traffic is running and that logs are reaching Loki.
- Rule and contact point settings: [alert-rule.md](../04-grafana-alert-itop/configs/alert-rule.md).
