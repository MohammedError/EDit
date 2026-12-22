# Company resources: second investigation

Read only, 2026-12-22. Nothing was changed on any device or account. Router sign-ins were typed by the owner. Status of each finding: **verified**, **inference**, or **not checked**.

## The company network (MikroTik, owner signed in, read only)

| Item | Found | Status |
|---|---|---|
| Device | MikroTik RB750GL "EVESARTS", RouterOS 6.49.7, 400 MHz single core, 64 MB RAM, up 37 days | Verified |
| Networks | Office LAN `192.168.8.0/24` (DHCP, about 60 devices: PCs, IP phones, printers, switches). Cameras `192.168.1.0/24` (NVR and cameras). Uplink `192.168.7.0/24`. An unused `192.168.6.0/24` (SAS4). | Verified |
| Internet | The only working default route is via `192.168.7.1`, the STC 5G router. A second default route via `192.168.7.149` (routing mark goGW1) is **unreachable**. | Verified |
| Public address | IP Cloud reports `77.31.198.251` and says "Router is behind a NAT". This is a different address from the one the laptop saw, which is normal for a mobile CGNAT pool. | Verified |
| Free DDNS name | `2c5e011caf58.sn.mynetname.net` (MikroTik IP Cloud) | Verified. Useless for inbound traffic behind CGNAT. |
| NAT | Masquerade for the office and camera networks. Hotspot rules. Disabled old forwards: 8069 (Odoo), 8081 (BioTime), 1433 (SQL Server), "server from outside redirect". | Verified |
| Conclusion | **There is no second internet line.** The whole office goes out through the one 5G connection behind CGNAT. The router itself is too small to host anything. | Verified |

## MServer: the company server (it is both `192.168.8.226` and `192.168.7.179`)

The DHCP leases name `192.168.8.226` as **MServer**. The same machine has `192.168.1.90` (cameras), with the next network card's MAC address, and `192.168.7.179`, which reports the NetBIOS name MSERVER. It is reachable from the laptop at `192.168.7.179`. It is not reachable at `192.168.8.226`, because the laptop's gateway is the 5G router, which has no route to the office network.

| Item | Found | Status |
|---|---|---|
| Operating system | Windows (TTL 128, NetBIOS name MSERVER, workgroup) | Verified (network evidence). Edition not checked. |
| **Odoo 15 Enterprise** | Port 8069, version 15.0+e-20211016, with PostgreSQL on 5432 | Verified |
| **BioTime 8.5** (ZKTeco attendance) | Port 8081 | Verified |
| SQL Server | Port 1433 open (likely the accounting or attendance database) | Port verified. Use is an inference. |
| TSplus Web Access and Remote Desktop | Ports 80, 443 and 3389. Remote applications for staff. | Verified |
| File sharing | Port 445 | Verified |
| Hyper-V | Port 2179 (VM connection) open, so Hyper-V is likely enabled | Inference |
| CPU, RAM, disk, uptime, load, UPS | Unknown | **Not checked**: needs a sign-in on the server |
| Conclusion | A **production server**: the company's on-site ERP, attendance and remote work run on it. It is behind the same CGNAT, so it would still need a tunnel. | Verified |

## Other devices

| Device | Found | Status |
|---|---|---|
| `192.168.8.20` | VMware virtual network card (`00:0C:29`), active in the ARP table, so a VMware host exists somewhere on the office LAN | Inference. Host **not found**. |
| `192.168.7.176` | No open service, no ping reply | Not identified |
| `192.168.7.149` | The second gateway in the routes, unreachable | Not identified |

## Domain (public DNS, read from GoDaddy's own name servers)

| Name | Record | Supports |
|---|---|---|
| `evesarts.com` | NS `ns33/ns34.domaincontrol.com` (GoDaddy), no A record | DNS |
| `evesarts.com` | MX `aspmx.l.google.com` (1), `alt1`/`alt2.aspmx.l.google.com` (5), `aspmx2`/`aspmx3.googlemail.com` (10) | **Company email (Google Workspace)** |
| `evesarts.com` | TXT `v=spf1 include:_spf.google.com include:spf.brevo.com ~all` | Email sending (Google and Brevo) |
| `evesarts.com` | TXT google-site-verification, facebook-domain-verification | Google and Facebook verification |
| `google._domainkey` | TXT DKIM key | Google Workspace signing |
| `brevo1/brevo2._domainkey` | CNAME to `b1/b2.evesarts-com.dkim.brevo.com` | Brevo signing |
| `_dmarc` | TXT `v=DMARC1; p=quarantine; rua=mailto:rua@dmarc.brevo.com` | DMARC |
| `www` | CNAME `u53jf8t5.up.railway.app` | **Website** (Railway) |
| `erp` | CNAME `upuh78ip.up.railway.app` | **Contracts system "نظام العقود"** (Next.js, Railway) |
| `cpanel` | CNAME `evesarts.com` (leads nowhere) | Leftover |

GoDaddy refuses a full zone transfer, so records under names that were not guessed may exist. **The complete zone, renewal date and auto-renew status need the GoDaddy panel** (not read yet: the sign-in tab closed).

## Railway

Not read yet: the sign-in tab closed. Public facts: Free $0, Hobby $5 a month including $5 of usage, Pro $20, with usage-based charges above the included amount.

## Cost comparison (additional spending only)

| Option | Extra cost | Effect on company systems | Public access |
|---|---|---|---|
| Laptop + Docker (today) | 0 | None | Needs a tunnel (CGNAT) |
| MServer (Hyper-V VM or Docker) | 0 if it has spare capacity | **Risk to Odoo, BioTime, SQL and TSplus** unless capacity is proven and IT agrees | Needs a tunnel (same CGNAT) |
| Railway (existing account) | Unknown until the plan and usage are read. Any usage above the plan is charged. | Would share the account with the website and ERP | Built in |
| Domain `academy.evesarts.com` | 0 (renewal is an existing cost) | Moving DNS to Cloudflare means copying email, Brevo, www and erp records exactly | Needed for a stable name |

Not final until the GoDaddy, Railway and MServer capacity checks are done.
