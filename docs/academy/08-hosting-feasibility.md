# Hosting from the laptop at zero cost: network feasibility

Read-only assessment, 2026-12-22. Nothing was opened, installed or changed: no router settings, no ports, no new tunnel. The current quick tunnel stays in place.

## Measured results

| Check | Result |
|---|---|
| Public IPv4 seen from outside | One public STC address |
| Router WAN IPv4 (router status page) | `10.104.182.113`, a private address (RFC 1918), not the public one |
| CGNAT | **Confirmed.** The router's WAN address is private and differs from the public address seen outside. A traceroute to the public address also leaves the router and continues into the provider's private network. |
| IPv6 | The laptop has global IPv6 addresses (STC `2001:16a2::/32`) and uses IPv6 for outbound traffic |
| Inbound IPv6 | **Blocked.** Probes in Saudi Arabia, Germany, Finland and the US could not open TCP 7070 on the laptop. AnyDesk listens there and Windows Firewall allows it from anywhere, and a local connection succeeds. TCP 443 and ICMP failed too. The control target (Cloudflare) answered from every probe. So the router or provider drops unsolicited inbound IPv6. |
| Upload | 4.0 to 5.4 Mbit/s (three 25 MB uploads to Cloudflare) |
| Download | 57 to 65 Mbit/s |
| Latency to Cloudflare | 100 to 180 ms (this connection is routed to Cloudflare's Sofia location) |

## The router (read-only inspection, owner signed in, nothing changed)

| Item | Found |
|---|---|
| Device | STC 5G CPE, ZTE MC801A, software BD_SASTCMC801AV1.0.0B15, mode "Wireless Broadband" |
| Connection | Mobile network: 5G NR band N40 (signal -97 dBm, SINR 18 dB) with 4G B3 + B28 carrier aggregation. Automatic connection, roaming off. APN `jawalnet.com.sa`, PDP type IPv4v6 |
| WAN IPv6 | A global STC address. Mobile networks hand out a new prefix when the connection drops, so the address is not fixed. |
| IPv6 firewall | The interface has no IPv6 firewall or IPv6 pinhole setting, so inbound IPv6 cannot be opened from this router. Probes from abroad confirm it is blocked. |
| UPnP | Disabled |
| DMZ | Disabled |
| MAC/IP/port filtering | Disabled |
| Port forwarding | Enabled, with 2 old rules for port 8069 named odoo and odoo2 (one to `127.0.0.1`, one to `192.168.7.10`). Behind CGNAT they reach nothing from outside. |
| Scheduled reboot | Off |
| LAN | `192.168.7.0/24`, DHCP on, MTU 1358 |

## Capacity

| Test | Result |
|---|---|
| A lesson page cold (empty cache) | About 94 KB in all (HTML plus 9 compressed files) |
| App alone, inside Docker, 30 pages at once | Median 0.25 s, slowest 0.43 s, no errors |
| App alone, 30 readers for 90 s | p95 0.55 s, slowest 0.65 s, no errors |
| Public link, 30 cold visits at once (run twice) | All succeeded. Slowest 22 s in one run and 70 s in the other. |
| Public link, 30 readers for 3 minutes (run twice) | 0 errors. Median 0.55 s. p95 3.9 s in one run and 15.7 s in the other. |
| External probes on the public link | Sign-in page in 0.5 to 0.6 s from Riyadh, Jeddah and Thuwal. CSS in 0.33 s. |

The application and the laptop are not the limit. The weak part is the path out: the 4 to 5 Mbit/s uplink and the quick tunnel. The public-link tests ran from the laptop itself, so the test traffic used the same Wi-Fi and uplink in both directions, which makes them pessimistic. A true 30-client test from 30 outside networks was not possible. The evidence supports 30 employees reading lessons at normal pace. A moment when all 30 load pages at once can take several seconds, and longer on a bad run.

## Options

| Option | Cost | Persistent HTTPS | Works behind CGNAT | Verdict |
|---|---|---|---|---|
| Direct IPv4 + DuckDNS + Caddy + Let's Encrypt | 0 | Yes | **No** | Impossible: the router sits behind STC's mobile CGNAT. Port forwarding on the router cannot help. |
| Direct IPv6 + DuckDNS (AAAA) + Caddy | 0 | Yes | - | Impossible on this router: inbound IPv6 is blocked and it has no setting to open it. The mobile prefix also changes on reconnect. |
| **Cloudflare named tunnel + a free domain (eu.org)** | 0 | Yes, fixed name | Yes, outbound only | Recommended. Same `cloudflared` container as today, with a token instead of a quick tunnel. No interstitial page, no open ports. Cloudflare's free plan allows it. Needs a domain on Cloudflare, and eu.org is free but approved by hand, which can take days to weeks. |
| Tailscale Funnel (`*.ts.net`) | 0 | Yes | Yes | The free Personal plan is for non-commercial use only. A company academy needs a paid plan. Funnel bandwidth limits are unpublished. |
| zrok reserved public share | 0 | Yes | Yes | The free plan shows an interstitial page to every browser visitor once a week, which looks unprofessional. Daily bandwidth cap (about 10 GB reported). |
| Cloudflare quick tunnel (current) | 0 | No: the name changes on restart | Yes | Cloudflare says it is for testing, not production |

## Recommendation

**Cloudflare named tunnel with a free eu.org domain**, keeping everything else as it is: Docker, data, Caddy inside, and no published ports.

- It is the only option that meets all the requirements at once:
  - zero SAR;
  - a fixed HTTPS name;
  - works from any network behind CGNAT;
  - recovers by itself, because the tunnel container has a restart policy and reconnects after a reboot;
  - nothing is exposed but the website.
- Switching changes one container setting: the quick tunnel becomes `CLOUDFLARE_TUNNEL_TOKEN` plus `ACADEMY_HOSTNAME`. `deploy/academy` already supports this.
- Until eu.org approves the name, keep the quick tunnel as it is.

## What the owner needs to do (no purchase)

1. Register a free name at nic.eu.org in your own name. I don't create accounts.
2. When it is approved, add it to your free Cloudflare account and create the named tunnel. Then I set the token in `.env.academy` and recreate only the tunnel container.

## Later, only with separate approval (not done)

- Remove the two unused port 8069 forwarding rules (odoo and odoo2). Today CGNAT makes them harmless, but they would expose a device if STC ever gave this line a public address.
- Change the router's admin password, because it was shared in a chat.

## Security note found during the check

AnyDesk listens on every address, and Windows Firewall allows it from anywhere on every network profile. Today only the router keeps it unreachable from outside. If an IPv6 pinhole or port forward is ever opened on the router, it must cover the website ports only and never AnyDesk.

Sources: [Cloudflare Tunnel is free on every plan](https://blog.cloudflare.com/tunnel-for-everyone/), [quick tunnels are for testing](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/), [Tailscale plans](https://tailscale.com/pricing?plan=personal), [Tailscale Funnel](https://tailscale.com/docs/features/tailscale-funnel.md), [zrok limits](https://docs.zrok.io/docs/myzrok/limits), [zrok interstitial](https://blog.openziti.io/zrok-is-growing-up).
