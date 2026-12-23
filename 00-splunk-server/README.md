# Block 0: One Splunk Enterprise server

[All blocks](../README.md) · [Block 1 →](../01-aws-networking/README.md)

Home lab, December 2026. Region: ap-south-1 (Mumbai). Status: Done.

## What I built

One Splunk Enterprise 10.9.0.3 server on a single EC2 instance (t2.large with 2 vCPUs and 8 GiB of memory, Ubuntu 26.04 LTS) in my own AWS account. I added a swap file, created a dedicated `splunk` user, installed Splunk from the tarball under `/opt/splunk` and set it to start by itself through systemd.

On top of the install I created:

- an index, `lab_app`;
- a receiving port, 9997, for forwarders;
- an HTTP Event Collector (HEC) token, `Lab_HEC`, that writes to `lab_app`.

Splunk Web runs on port 8000, which is not opened in the security group. I reach it through an SSH tunnel to `localhost:8000`. The server runs on the Splunk Enterprise trial license (500 MB a day), which expires on 20 February 2027.

## Evidence

![A search of the lab_app index returns the two HEC test events](screenshots/B0-02-hec-event-search.png)
*Both HEC test events found by searching the lab_app index (home lab, 22 December 2026).*

| What it proves | File |
| --- | --- |
| Splunk runs as a systemd service: enabled at boot and active | [B0-01-systemd-status.png](screenshots/B0-01-systemd-status.png) |
| A test event sent to the HTTP Event Collector was accepted and I found it by search | [B0-02-hec-event-search.png](screenshots/B0-02-hec-event-search.png) |
| The HEC test returned Success, with the token read from Splunk's configuration instead of typed | [B0-03-hec-test-success.png](screenshots/B0-03-hec-test-success.png) |
| The server runs on the Enterprise trial license, which expires on 20 February 2027 | [B0-04-license-trial.png](screenshots/B0-04-license-trial.png) |
| The `lab_app` index exists, is active and holds the test events | [B0-05-index-lab-app.png](screenshots/B0-05-index-lab-app.png) |
| Receiving port 9997 is enabled for forwarders | [B0-06-receiving-9997.png](screenshots/B0-06-receiving-9997.png) |
| The HEC token is enabled and writes to `lab_app`; the token value is covered | [B0-07-hec-token-list.png](screenshots/B0-07-hec-token-list.png) |
| The security group allows SSH from my own IP only, with no rule for port 8000 | [B0-08-security-group.png](screenshots/B0-08-security-group.png) |

## What broke and how I found it

**The first HEC test failed with `Invalid authorization` (code 3).** That reply means the request carried no valid token. I printed the length of my token variable and it was 0, so the Authorization header was empty. There were two causes. First, I had put the token inside the prompt text of the `read` command instead of typing it at the prompt, so the variable stayed empty. Second, after I switched to reading the token from Splunk's own configuration, my lookup used the wrong token name (`lab-hec` instead of `Lab_HEC`). I listed the HEC stanzas with `btool`, found the real name, and the same test returned `Success`.

**The security group was open to the internet.** A review of my screenshots showed that the launch wizard's default group allowed SSH, HTTP and HTTPS from `0.0.0.0/0` ([before](screenshots/B0-08-security-group-before.png)). I removed the three open rules, which left one rule: SSH from my own IP address ([after](screenshots/B0-08-security-group.png)).

## What I would do differently

- Create the security group myself at launch, with SSH from my own IP only, instead of accepting the launch wizard's default group.
- Read the HEC token from Splunk's configuration from the beginning, instead of typing it into commands.
- Check which machine a command belongs to before running it: my first SSH tunnel command ran on the server instead of my laptop.

## Commands I want to remember

```bash
sudo systemctl status Splunkd --no-pager | head -9
ssh -i Splunk_Lab.pem -N -L 8000:localhost:8000 ubuntu@<server-public-ip>
HEC_TOKEN=$(sudo -iu splunk /opt/splunk/bin/splunk btool inputs list http://Lab_HEC | awk '$1=="token"{print $3}'); echo "length: ${#HEC_TOKEN}"
curl -sSk https://localhost:8088/services/collector/event -H "Authorization: Splunk $HEC_TOKEN" -d '{"event":{"msg":"hello from block 0","service":"frontend"},"sourcetype":"lab:hectest","index":"lab_app"}'; echo
```

- First: is Splunk running, and will it start at boot.
- Second: on my laptop, open the tunnel to Splunk Web, then browse to `http://localhost:8000`.
- Third: read the HEC token from Splunk's own configuration into a shell variable, so it is never typed or shown. `length: 36` means it worked.
- Fourth: send a test event. `{"text":"Success","code":0}` means Splunk accepted it.

## Not done

- This block is a single Splunk server: no second Splunk instance and no clustering.
- Splunk Web uses plain HTTP and is reachable only through the SSH tunnel; I did not set up TLS on port 8000.
- Only test events, no production data.
- Only the Enterprise trial license, which expires on 20 February 2027.
