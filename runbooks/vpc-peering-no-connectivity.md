# Runbook: VPC peering, two instances cannot reach each other

From my home lab, December 2026.

## Symptom

Test from the client, not the server, and read the error:

| `curl` says | It means | Start at |
| --- | --- | --- |
| `(28) Connection timed out` | Packets are dropped on the way | Check 1 |
| `(7) ... Could not connect to server`, at once | The packet arrived and was turned away | Check 6 |

## Checks, in order

| # | Cause to rule out | Where to look | Fix | Practised in my lab |
| --- | --- | --- | --- | --- |
| 1 | Peering is not **Active** | VPC, Peering connections | Accept the request | Saw it Active |
| 2 | A route is missing on either side, or is in a table the subnet does not use | Route tables, Routes and Subnet associations | Add the route to the peering connection | Yes (drills A, B) |
| 3 | The VPC ranges overlap | Your VPCs, CIDR | Overlapping VPCs cannot be peered: change one range | No |
| 4 | The server's security group does not allow the port from the client's range | Security groups, Inbound rules | Add the rule on the server's group | Yes (drill C) |
| 5 | A network ACL blocks the request or the reply, on either subnet | VPC, Network ACLs | ACLs are stateless: allow the reply ports (1024-65535) too | No |
| 6 | The service is not listening | `ss -ltn`, `systemctl status <service>` | Start it | Yes (drill D) |
| 7 | The OS firewall blocks the port | `sudo iptables -L -n` or `sudo nft list ruleset` | Allow the port | No |
| 8 | Connecting by name and it resolves to a public IP | Peering connection, Actions, Edit DNS settings | Turn on DNS resolution | No |

## Tools

- **Reachability Analyzer** reads the configuration and sends no packets. Set the destination port. "Reachable" does not prove the service is running. Each analysis is billed.
- **VPC Flow Logs** show what happened. `ACCEPT` means security groups and network ACLs let it through, not that the application answered. `REJECT` means one of them blocked it. A missing route does not show up as `REJECT`. `NODATA` means no traffic in that window. Only traffic after the flow log was created is recorded.

## After the fix

Run the same `curl` from the client again, and write down the cause.
