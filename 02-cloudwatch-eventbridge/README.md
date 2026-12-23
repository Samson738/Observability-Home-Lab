# Block 2: CloudWatch agent, alarms and EventBridge

[← Block 1](../01-aws-networking/README.md) · [All blocks](../README.md) · [Block 3 →](../03-opentelemetry-grafana/README.md)

Home lab, 22 December 2026. Region: ap-south-1 (Mumbai). Status: Done. I deleted the alarms, rule, topic and instance the same day.

## What I built

- One EC2 instance (`lab-a`, Amazon Linux 2023) with the CloudWatch agent, using the IAM role `lab-cwagent-role` (`CloudWatchAgentServerPolicy`).
- Memory and disk metrics in the `CWAgent` namespace, every 60 seconds.
- An alarm on `mem_used_percent`: above 60% for 3 of 3 one-minute periods. It emails through an SNS topic on ALARM and again on OK.
- An EventBridge rule on the default bus that emails through the same topic when an instance stops or terminates.

```mermaid
flowchart LR
  a["lab-a with CloudWatch agent"] -->|"memory and disk metrics"| al["CloudWatch alarm"]
  al -->|"ALARM and OK"| sns["SNS topic"]
  a -.->|"EC2 state change"| eb["EventBridge rule"]
  eb -->|"stopped or terminated"| sns
  sns --> mail["Email"]
```

## Evidence

![Alarm history: OK, In alarm, then OK again](screenshots/B2-02-alarm-history.png)
*`stress-ng` pushed memory above 60% and the alarm went OK, In alarm, OK (home lab, 22 December 2026, times in UTC).*

| What it proves | File |
| --- | --- |
| The agent sends memory metrics, and `stress-ng` shows as a jump from about 23% to 76% | [B2-01](screenshots/B2-01-cwagent-memory-metric.png) |
| The alarm changed state from OK to In alarm and back | [B2-02](screenshots/B2-02-alarm-history.png) |
| The ALARM email: 3 of the last 3 one-minute datapoints were above 60% | [B2-03](screenshots/B2-03-alarm-email.png) |
| The EventBridge rule matches `stopped` and `terminated` and is enabled | [B2-04](screenshots/B2-04-eventbridge-rule.png) |
| Stopping the instance emailed me the event, with state `stopped` | [B2-07](screenshots/B2-07-event-email.png) |
| After clean-up: no instances, volumes, alarms, topics, rules or Elastic IPs in the Region | [B2-08](screenshots/B2-08-cleanup-check.png) |

The account ID, email address and unsubscribe link are covered, and my home IP is cropped out.

## Faults I made on purpose

| Drill | What I broke | What I saw | Fix | Proof |
| --- | --- | --- | --- | --- |
| A | Removed the IAM role from `lab-a` and restarted the agent | The agent log said `no EC2 IMDS role found` (HTTP 404) | Attached the role again; metrics arrived and the alarm returned to OK | [agent log](screenshots/B2-05-agent-log-error.png), [recovery email](screenshots/B2-11-recovery-ok-email.png) |
| B | Made a disk alarm that names only `InstanceId` | It stayed `INSUFFICIENT_DATA`, while the same alarm with all four dimensions went `OK` | Use the metric's exact dimensions | [two alarms](screenshots/B2-06-wrong-dimensions.png) |

What I took from B: CloudWatch treats every set of dimensions as a separate metric. The names have to match exactly.

## What broke by accident and how I found it

1. **No ALARM email.** `describe-alarms` showed a 300-second period and no action for the ALARM state, only for OK. With 3 of 3, that period needed 15 minutes of high memory, and my load test ran for 6. I set 60 seconds and added the action. [The alarm before the fix](screenshots/B2-09-alarm-before-fix.png).
2. **I launched `lab-a` without the instance profile.** I attached it with *Modify IAM role*, with no reboot.
3. **EC2 Instance Connect could not reach the server.** SSH is open to my IP only, and Instance Connect comes from AWS address ranges. I used SSH from my laptop.
4. **I made a new custom event bus instead of a rule.** It had no rule, and EC2 state changes go to the default bus anyway. I created the rule there with the CLI.
5. **My topic lookup returned nothing.** I searched for `lab-alerts`, which was only the display name; the topic itself was named differently.
6. **Admin commands failed on the instance with `AccessDenied`.** I had typed them in the SSH window, where the CLI uses the instance's role. That role allows only what the agent needs. I ran them in CloudShell. [The denial](screenshots/B2-10-denied-on-instance.png).

The checks in order are in the [runbook](../runbooks/alarm-insufficient-data-or-no-email.md).

## What I would do differently

- Choose the instance profile at launch and confirm it before installing the agent.
- Create the alarm from a script, then read back the period and both actions before testing.
- Give the SNS topic its planned name, not only a display name.

## Commands I want to remember

```bash
# on the instance
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl -m ec2 -a status
sudo tail -n 20 /opt/aws/amazon-cloudwatch-agent/logs/amazon-cloudwatch-agent.log
stress-ng --vm 1 --vm-bytes 500M --vm-keep --timeout 360s

# in CloudShell
aws cloudwatch list-metrics --namespace CWAgent --metric-name disk_used_percent
aws cloudwatch describe-alarms --alarm-names Lab-a-memory-high
aws events describe-rule --name lab-ec2-state-change
```

## Not done

- The agent collected metrics only, no log files.
- No dashboard, composite alarm or Terraform/CloudFormation.
- The disk alarms were only for drill B; I did not keep a permanent disk alarm.

## Files

- [`configs/`](configs/): agent configuration, event pattern, topic policy statement and the CLI commands
- [Runbook: alarm shows INSUFFICIENT_DATA or sends no email](../runbooks/alarm-insufficient-data-or-no-email.md)
