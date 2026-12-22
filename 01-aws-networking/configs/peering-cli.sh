#!/usr/bin/env bash
# CLI equivalent of the peering and routes. I did these steps in the console, not with these commands.
# Replace vpc-AAAA, vpc-BBBB, rtb-AAAA, rtb-BBBB and pcx-XXXX with your own IDs.
aws ec2 create-vpc-peering-connection --region ap-south-1 --vpc-id vpc-AAAA --peer-vpc-id vpc-BBBB
aws ec2 accept-vpc-peering-connection --region ap-south-1 --vpc-peering-connection-id pcx-XXXX
aws ec2 create-route --region ap-south-1 --route-table-id rtb-AAAA --destination-cidr-block 10.20.0.0/16 --vpc-peering-connection-id pcx-XXXX
aws ec2 create-route --region ap-south-1 --route-table-id rtb-BBBB --destination-cidr-block 10.10.0.0/16 --vpc-peering-connection-id pcx-XXXX
