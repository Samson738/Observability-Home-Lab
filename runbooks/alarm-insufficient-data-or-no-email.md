# Runbook: CloudWatch alarm shows INSUFFICIENT_DATA or sends no email

Practised in my home lab, Block 2.

## Symptom

An alarm on a CloudWatch agent metric stays `INSUFFICIENT_DATA`, or it changes state and no email arrives.

## Checks

Go in order. Replace the `<...>` parts. Run `aws` commands in CloudShell, in the same Region as the instance.

1. **Is the agent running?** On the instance:
   `sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl -m ec2 -a status`
2. **Can it send?** Look for `E!` lines such as `no EC2 IMDS role found`:
   `sudo tail -n 20 /opt/aws/amazon-cloudwatch-agent/logs/amazon-cloudwatch-agent.log`
3. **Is the metric there, and with which dimensions?**
   `aws cloudwatch list-metrics --namespace CWAgent --metric-name <metric> --dimensions Name=InstanceId,Value=<instance-id>`
4. **Does the alarm name exactly those dimensions, with a sensible period?**
   `aws cloudwatch describe-alarms --alarm-names <alarm> --query 'MetricAlarms[0].[StateValue,Period,EvaluationPeriods,Dimensions]'`
   The period should not be shorter than the agent's 60 seconds. A long one delays the alarm: 300 seconds with 3 of 3 needs 15 minutes.
5. **Is there an action for this state, and are actions on?**
   `aws cloudwatch describe-alarms --alarm-names <alarm> --query 'MetricAlarms[0].[ActionsEnabled,AlarmActions,OKActions]'`
6. **Did CloudWatch try to send?**
   `aws cloudwatch describe-alarm-history --alarm-name <alarm> --history-item-type Action`
7. **Is the email subscription confirmed?** It must not say `PendingConfirmation`:
   `aws sns list-subscriptions-by-topic --topic-arn <topic-arn>`
8. **May the sender publish to the topic?** For EventBridge rules, the topic policy needs `events.amazonaws.com` with `sns:Publish`:
   `aws sns get-topic-attributes --topic-arn <topic-arn> --query Attributes.Policy --output text`
9. Look in the spam folder.

## Cause

What I met in my lab:

- No ALARM email: the alarm had no action for ALARM and a 300-second period.
- Agent could not send: no IAM role on the instance (drill).
- `INSUFFICIENT_DATA`: the alarm named only `InstanceId` for a metric with four dimensions (drill).

## Fix

- Set the period to 60 seconds and add the SNS topic to both ALARM and OK ([commands](../02-cloudwatch-eventbridge/configs/alarm-and-rule.sh)).
- Attach a role with `CloudWatchAgentServerPolicy`, then `sudo systemctl restart amazon-cloudwatch-agent`.
- Copy the dimensions from `list-metrics` into the alarm.
