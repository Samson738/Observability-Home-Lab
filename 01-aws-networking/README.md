# Block 1: VPC peering, troubleshooting and Flow Logs

[← Block 0](../00-splunk-server/README.md) · [All blocks](../README.md) · [Block 2 →](../02-cloudwatch-eventbridge/README.md)

Home lab, 22 December 2026. Region: ap-south-1 (Mumbai). Status: Done. I deleted the lab resources the same day.

## What I built

Two VPCs with separate address ranges, joined by a VPC peering connection:

- `lab-a` in `VPC_1` (10.10.0.0/16), in a public subnet, with SSH from my own IP only.
- `lab-b` in `VPC_2` (10.20.0.0/16), in a private subnet with no route to the internet, serving a test page on port 8080 as a systemd service.

Each route table has a route to the other VPC. `lab-b` accepts traffic from 10.10.0.0/16 only. I reach `lab-b` by SSH through `lab-a` (`ProxyJump`). VPC Flow Logs on `lab-b`'s network interface go to CloudWatch Logs through an IAM role that I created.

```mermaid
flowchart LR
  me["My laptop"]
  subgraph v1["VPC_1 10.10.0.0/16"]
    a["lab-a, public subnet"]
  end
  subgraph v2["VPC_2 10.20.0.0/16"]
    b["lab-b, private subnet, port 8080"]
  end
  cw["CloudWatch Logs"]
  me -->|"SSH, my IP only"| a
  a <-->|"VPC peering"| b
  b -.->|"Flow Logs"| cw
```

## Evidence

![curl and ping from lab-a reach lab-b's private address](screenshots/B1-04-curl-success.png)
*From `lab-a`, `curl` and `ping` reach `lab-b` through the peering (home lab, 22 December 2026).*

| What it proves | File |
| --- | --- |
| Before the path was complete, `curl` from `lab-a` to `lab-b` timed out | [B1-01](screenshots/B1-01-before-timeout.png) |
| The peering connection between the two VPCs is Active | [B1-02](screenshots/B1-02-peering-active.png) |
| `lab-b`'s route table sends 10.10.0.0/16 to the peering connection | [B1-03](screenshots/B1-03-route-table-lab-b.png) |
| `lab-a` gets `hello from lab-b` and ping replies through the peering | [B1-04](screenshots/B1-04-curl-success.png) |
| Flow Logs recorded an ACCEPT on port 8080 and a REJECT on port 9999 | [B1-06](screenshots/B1-06-flowlogs-reject.png) |
| `lab-b` allows SSH, ping and port 8080 from 10.10.0.0/16 only | [B1-07](screenshots/B1-07-security-group-lab-b.png) |

The account ID is covered and my home IP is cropped out.

## Faults I made on purpose

**Drills A and B, missing routes.** I removed the route to the other VPC on each side in turn. `curl` timed out until I added it back. I did not keep screenshots of these two.

| Drill | What I broke | What `lab-a` saw | What the tools showed | Proof |
| --- | --- | --- | --- | --- |
| C | Removed the port 8080 rule on `lab-b`'s security group | `curl` timed out | Reachability Analyzer: Not reachable | [curl](screenshots/B1-05-drill-c-curl-timeout.png), [analyzer](screenshots/B1-05-drill-c-analyzer.png) |
| D | Stopped the web service (`systemctl stop labweb`) | `curl` was refused at once | `ss -ltn` showed nothing on 8080; the analyzer still said Reachable | [ss](screenshots/B1-05-drill-d-service-stopped.png), [curl](screenshots/B1-05-drill-d-curl-refused.png), [analyzer](screenshots/B1-05-drill-d-analyzer.png) |

What I took from C and D: a timeout means something dropped the packets on the way. "Refused" means the packet arrived and nothing was listening. Reachability Analyzer reads the configuration and sends no packets, so it cannot tell that a service is stopped.

## What broke by accident and how I found it

1. **I added the 8080 rule to `lab-a`'s security group instead of `lab-b`'s.** An inbound rule has to be on the side that receives the connection. Security groups are stateful, so `lab-a` needs no rule for the reply. I moved the rule to `lab-b`'s group.
2. **I tested from `lab-b` itself and it answered.** A server calling its own address never passes its security group, so that only proves the service is up. I now check the prompt first: `ip-10-10-...` is `lab-a`, `ip-10-20-...` is `lab-b`.
3. **The analyzer said Reachable while `curl` was timing out.** I had left the destination port empty, so another open port (SSH) counted. With port 8080 it said Not reachable.
4. **The Flow Logs screen offered no suitable IAM role.** I created the permissions policy and a role that trusts `vpc-flow-logs.amazonaws.com`.

The checks in order are in the [runbook](../runbooks/vpc-peering-no-connectivity.md).

## What I would do differently

- Turn Flow Logs on before the drills, so a REJECT on port 8080 gets recorded. I turned them on afterwards and used port 9999 to produce a REJECT.
- Name security groups after their instances. Mine were `launch-wizard-2` and `EC2_2`.
- Always give Reachability Analyzer a destination port.

## Commands I want to remember

```bash
curl -m 3 http://10.20.1.166:8080   # timeout: dropped on the way. refused: nothing listening
ping -c 3 10.20.1.166               # works only with an ICMP rule on lab-b
ssh lab-b                           # from my laptop, jumps through lab-a
ss -ltn                             # on lab-b: is anything listening on 8080?
sudo systemctl stop labweb          # drill D
sudo systemctl start labweb         # fix for drill D
```

## Not done

- No network ACL drill, and no test of overlapping ranges or transitive peering.
- The REJECT in Flow Logs is from a test on port 9999, not on port 8080.
- I built this in the AWS console. The commands in [`configs/peering-cli.sh`](configs/peering-cli.sh) are the CLI equivalent, which I did not run.
- One account and one Region.

## Files

- [`configs/`](configs/): user data, SSH config, flow log IAM policies, query and CLI commands
- [Runbook: VPC peering, no connectivity](../runbooks/vpc-peering-no-connectivity.md)
