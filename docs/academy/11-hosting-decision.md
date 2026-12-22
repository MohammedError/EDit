# Hosting the academy at zero additional cost: inventory, options, recommendation

2026-12-22. Builds on [08](08-hosting-feasibility.md), [09](09-infrastructure-discovery.md) and [10](10-company-resources-second-pass.md). Everything was read only. Nothing was changed on any device, account or DNS.

## The one fact that shapes everything

Every company device goes to the internet through **one** STC 5G connection behind **CGNAT**. This is verified on the ZTE router (private WAN `10.104.182.113`) and on the MikroTik (IP Cloud: "Router is behind a NAT"; the only working default route is the 5G router; the second gateway is unreachable). Inbound IPv6 is blocked, and the router has no setting to open it.

So **no company machine can receive a connection from the internet directly**. Writing code cannot change that, because the block is at the provider. A public academy needs a receiving point on the internet that the academy connects *out* to. The question is which free receiving point is allowed and stable.

## Inventory

| Resource | Checked | Result | Usable for free | Needs |
|---|---|---|---|---|
| Laptop (ASUS, Core Ultra 7, 7.4 GB RAM, 334 GB free) | Hardware, power, sign-in, Docker | Runs the academy now. Was on battery at the first check (the owner now says it stays on power). Automatic Windows sign-in is off. | Yes | Automatic sign-in or a startup task (approval) |
| ZTE 5G router | Status, WAN, firewall, forwards, UPnP, DMZ, APN | CGNAT. Two stale port 8069 forwards. | No inbound | Nothing |
| MikroTik RB750GL "EVESARTS" | Addresses, routes, interfaces, NAT, DHCP, ARP, Cloud, resources | Office and camera router. 64 MB RAM. No second internet line. | No (too small, no inbound) | Nothing |
| MServer (`192.168.8.226` = `192.168.7.179` = `192.168.1.90`) | Services by port, version endpoints, NetBIOS | Windows production server: Odoo 15 Enterprise, PostgreSQL, BioTime 8.5, SQL Server, TSplus, RDP, file sharing, probably Hyper-V | Unknown | **Specs not checked.** The owner runs [mserver-readonly-check.ps1](mserver-readonly-check.ps1) on it. |
| `192.168.8.20` (VMware virtual card) | Seen in the MikroTik ARP table | A VMware virtual machine on the office LAN. Not reachable from the laptop's network. | Unknown | The MServer script tests it from inside the office LAN |
| `192.168.7.176`, `192.168.7.149` | Ping and a few ports | Not identified | Unknown | The owner's knowledge |
| evesarts.com | Public DNS from GoDaddy's servers, RDAP | GoDaddy. Expires 2027-01-04. Serves the website, the contracts system and Google Workspace email (with Brevo). | The name is owned already. Renewal is an existing company cost. | **GoDaddy panel not read** (sign-in tab closed twice) |
| Railway | Public docs and policy | Hosts `www` and `erp`. Its fair use policy forbids proxies and tunneling services. Free plan: 3 services, 0.5 GB each, no custom domain for containers. | **No** for the academy (see below) | Account plan and usage not read |
| Google Workspace | MX and DKIM records | The company email | Not a hosting platform | Nothing |
| Brevo | SPF, DKIM, DMARC records | Company marketing or transactional email | Not needed now | Nothing |
| Cloudflare account | Laptop has no cloudflared login | Unknown | The free plan is free | Owner: is there one? |

## Options checked against the zero-cost rules

| Option | Free | Company use allowed | Stable address | No interstitial | Works behind CGNAT | Verdict |
|---|---|---|---|---|---|---|
| Direct IPv4 / IPv6 on any company machine | Yes | Yes | Yes | Yes | **No** | Impossible today |
| **Cloudflare named tunnel** + evesarts.com DNS moved to Cloudflare free | Yes | Yes | Yes | Yes | Yes | **Best** |
| Cloudflare named tunnel + free EU.org domain | Yes | "Last resort" for commercial sites, reviewed by hand | Yes | Yes | Yes | Fallback |
| `academy.evesarts.com` on Cloudflare while DNS stays at GoDaddy | No: partial (CNAME) setup needs Business, a subdomain zone needs Enterprise | | | | | Excluded |
| Relay server on Railway (laptop tunnels out to it) | Maybe within plan usage | **No**: the fair use policy forbids tunneling and proxy services | | | | Excluded |
| Whole academy on Railway | Free plan too small (3 services at 0.5 GB, no container custom domain). Paid usage above the plan is charged. | Yes | Yes | Yes | n/a | Excluded (extra cost, moves the backend) |
| Tailscale Funnel | Yes | Personal plan non-commercial | `*.ts.net` | Yes | Yes | Excluded |
| zrok free / ngrok free / Microsoft dev tunnels | Yes | Development use | Partly | **No** (interstitial pages) | Yes | Excluded |
| Quick tunnel (today) | Yes | "Testing and development" | **No** | Yes | Yes | Interim only |
| Fixed link on GitHub Pages that redirects to the current quick tunnel | Yes | Pages is not for business services | The entry link only. The address bar still changes, and sign-ins are lost when it does. | Yes | Yes | Interim at most. Not recommended. |

## The three real architectures

| | 1. evesarts.com on Cloudflare free + named tunnel | 2. EU.org + named tunnel | 3. Quick tunnel (today) |
|---|---|---|---|
| Address | `academy.evesarts.com` | `academy.<name>.eu.org` | Random, changes on restart |
| Additional cost | 0 | 0 | 0 |
| Waiting | None after GoDaddy access | Days to weeks, may be refused | None |
| Risk to the website, ERP and email | Medium during the switch: every record must be copied exactly (5 MX, SPF, 3 DKIM, DMARC, two verifications, `www` and `erp`). Low afterwards. | None | None |
| Fits 30 employees | Yes (see performance) | Yes | Cloudflare says testing only |
| Recovers by itself | Yes (tunnel container restarts, fixed token) | Yes | Yes, but with a new address |

**Where the academy runs:** the laptop, unless MServer's specs show clear spare capacity *and* whoever manages it agrees. MServer would gain server-grade uptime. But it carries the ERP, attendance and remote work, and it is behind the same CGNAT, so it changes nothing about public access.

## Recommendation

**Architecture 1**: Docker on the laptop as today, plus a Cloudflare named tunnel at `academy.evesarts.com`, after moving the evesarts.com DNS to Cloudflare's free plan with an exact copy of every record.

- It is the only option that meets every requirement:
  - zero additional cost;
  - a professional fixed HTTPS address;
  - no open ports;
  - works behind CGNAT;
  - recovers by itself;
  - keeps Gmail and every academy function.
- It reuses a domain the company already pays for.

The switch only needs care: export the zone, compare, and switch when traffic is low.

**Architecture 2** if the GoDaddy account cannot be reached or the owner prefers not to touch the company domain.

## Performance evidence for 30 employees

- The application alone answered 30 users at once in under 0.65 seconds.
- 17 probes in 10 outside networks (Saudi Arabia, the Middle East, Europe) requested at the same moment, on the current quick tunnel:
  - the sign-in page: median 638 ms, slowest 704 ms;
  - a stylesheet: median 304 ms;
  - an image: median 291 ms;
  - all 17 succeeded.
- A cold lesson page is about 94 KB. The courses currently have no uploaded media.
- Uplink: 4 to 5 Mbit/s. It is enough for 30 readers. Moments when everyone loads at once are slower.
- Planned improvement: longer browser caching of static files (see the morning report).
- These are simulations and probes, not 30 real people.

## Decisions waiting for the owner

1. GoDaddy: sign in so the zone, renewal date and auto-renew can be read. The domain must be renewed before 2027-01-04 whatever is chosen.
2. Railway: sign in so the plan and usage can be read, to confirm what the website and ERP cost today (for the record, not for the academy).
3. MServer: run the read-only script and send the output.
4. Approval of architecture 1 (or 2), then of the switch plan below.
5. Laptop: automatic sign-in or a startup task, so the academy returns after a power cut without a person.

## Switch plan after approval (not done)

1. Back up the academy database. Export the GoDaddy zone.
2. Create or open the free Cloudflare account, add evesarts.com, and compare the imported records line by line with the export. Set `www` and `erp` to DNS only.
3. Lower TTLs first if GoDaddy allows. Change the nameservers at GoDaddy at a quiet hour (the owner does it, signed in).
4. Check email delivery (send and receive in Workspace), `www`, `erp`, Brevo DKIM and DMARC.
5. Create the named tunnel `academy.evesarts.com` to `http://caddy:80`. Put the token and hostname in `.env.academy`. Recreate only the tunnel and web services.
6. Run the full journey from a phone on mobile data: sign up, verify, sign in, enrol, a lesson, a certificate, the check page.
7. Rollback: set the nameservers back to `ns33/ns34.domaincontrol.com`. The GoDaddy zone stays untouched during the switch, so rollback is one change.
