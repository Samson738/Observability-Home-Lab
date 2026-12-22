#!/bin/bash
# The commands I used in AWS CloudShell for Block 2 (home lab), tidied,
# with the IDs replaced by variables. Set these two first.
ID="<instance-id>"
TOPIC="<sns-topic-arn>"
REGION=ap-south-1

# Memory alarm: 60-second period, 3 of 3, email on ALARM and on OK
aws cloudwatch put-metric-alarm --region "$REGION" --alarm-name Lab-a-memory-high \
  --namespace CWAgent --metric-name mem_used_percent --dimensions Name=InstanceId,Value="$ID" \
  --statistic Average --period 60 --evaluation-periods 3 --datapoints-to-alarm 3 \
  --threshold 60 --comparison-operator GreaterThanThreshold --treat-missing-data missing \
  --alarm-actions "$TOPIC" --ok-actions "$TOPIC"

# EventBridge rule on the default bus: tell me when an instance stops or terminates
aws events put-rule --region "$REGION" --name lab-ec2-state-change \
  --event-pattern '{"source":["aws.ec2"],"detail-type":["EC2 Instance State-change Notification"],"detail":{"state":["stopped","terminated"]}}'
aws events put-targets --region "$REGION" --rule lab-ec2-state-change --targets "Id=sns,Arn=$TOPIC"

# Let EventBridge publish to the topic: add one statement to the topic policy
POLICY=$(aws sns get-topic-attributes --region "$REGION" --topic-arn "$TOPIC" --query Attributes.Policy --output text)
NEW=$(echo "$POLICY" | jq -c --arg t "$TOPIC" '.Statement += [{"Sid":"AllowEventBridge","Effect":"Allow","Principal":{"Service":"events.amazonaws.com"},"Action":"sns:Publish","Resource":$t}]')
aws sns set-topic-attributes --region "$REGION" --topic-arn "$TOPIC" --attribute-name Policy --attribute-value "$NEW"

# Drill B: one disk alarm with all the metric's dimensions, one with InstanceId only
DIMS=$(aws cloudwatch list-metrics --region "$REGION" --namespace CWAgent --metric-name disk_used_percent \
  --dimensions Name=InstanceId,Value="$ID" --query 'Metrics[0].Dimensions' --output json)
for NAME in right wrong; do
  if [ "$NAME" = right ]; then D="$DIMS"; else D="Name=InstanceId,Value=$ID"; fi
  aws cloudwatch put-metric-alarm --region "$REGION" --alarm-name "lab-a-disk-$NAME-dims" \
    --namespace CWAgent --metric-name disk_used_percent --dimensions "$D" \
    --statistic Average --period 60 --evaluation-periods 3 \
    --threshold 80 --comparison-operator GreaterThanThreshold
done
sleep 180
aws cloudwatch describe-alarms --region "$REGION" --alarm-name-prefix lab-a-disk \
  --query 'MetricAlarms[].[AlarmName,StateValue]' --output table
