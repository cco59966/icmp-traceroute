# icmp-traceroute
Python implementation of the traceroute networking tool using raw ICMP sockets, TTL manipulation, and round-trip time measurement — built from scratch without system commands.
# ICMP Traceroute

A Python implementation of the traceroute network diagnostic tool built 
from scratch using raw ICMP sockets. Traces the network path to a 
destination host by sending ICMP Echo Request packets with increasing 
TTL values and measuring round-trip times at each hop.

## How it works

1. Sends an ICMP Echo Request packet to the target host with TTL = 1
2. Each router along the path decrements the TTL by 1
3. When TTL hits 0, the router sends back an ICMP Time Exceeded (type 11)
   message revealing its IP address and round-trip time
4. TTL is incremented each iteration until the destination is reached
   with an ICMP Echo Reply (type 0)

## ICMP Response Types Handled

| Type | Meaning |
|------|---------|
| 0 | Echo Reply — destination reached |
| 11 | Time Exceeded — intermediate router |
| 3 | Destination Unreachable |
| * | Request timed out — router blocking ICMP |

## Tech Stack

- Language: Python 3
- Networking: Raw ICMP sockets (SOCK_RAW)
- Packet construction: struct, checksum calculation
- Timing: select, time modules

## Getting Started

**Requirements:** Python 3.x and administrator/root privileges 
(required for raw socket access).

**Run on Linux/Mac:**
```bash
sudo python3 traceroute_lab.py
```

**Run on Windows (as Administrator):**
```bash
python traceroute_lab.py
```

**Note:** Some routers and websites block ICMP traffic, which will 
show as * * * Request timed out. Disable your firewall temporarily 
if you see all timeouts.

## Sample Output
==================================================
Traceroute to: 8.8.8.8
Traceroute to 8.8.8.8, max hops: 30
1   rtt=3 ms    100.110.92.1
2   rtt=10 ms   208.93.34.93
3   rtt=5 ms    208.71.234.163
4   rtt=7 ms    66.216.8.1
5   rtt=6 ms    206.71.12.25
6   rtt=11 ms   74.125.243.55
7   rtt=6 ms    142.251.70.151
8   rtt=8 ms    8.8.8.8

## Targets Tested

- 1.1.1.1 (Cloudflare DNS)
- 8.8.8.8 (Google DNS)
- mit.edu
- cs.stanford.edu

