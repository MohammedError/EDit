# Zero cost hosting: company infrastructure discovery

Read-only investigation, 2026-12-22. Nothing was changed, installed, opened or connected. Every line says whether it was **verified**, is an **inference**, or is **not checked** (and what is missing).

## 1. Resources found

| Resource | What was found | Status |
|---|---|---|
| This laptop | ASUS Vivobook 16, Intel Core Ultra 7 255H (16 cores), **7.4 GB RAM (0.8 GB free with the academy running)**, 475 GB disk (334 GB free), Windows 11 Home (no Hyper-V; Docker runs on WSL 2), not domain joined, up for 10.5 days | Verified |
| Power | **Running on battery at the moment of the check** (Windows reports the power line offline, battery 82 percent). Sleep on AC is set to never, and closing the lid on AC does nothing. | Verified. The cause (unplugged or a faulty charger) is not known. |
| Recovery after a reboot | **Automatic Windows sign-in is off.** Docker Desktop starts only after a user signs in, so after a power cut the academy stays down until someone signs in. | Verified |
| Remote access on the laptop | AnyDesk is installed and listens on all addresses. No SSH servers in its history, no Remote Desktop history, no mapped drives, no saved server credentials. | Verified |
| MikroTik router `192.168.7.10` | RouterOS v6.49.7 (WebFig on HTTP, SSH open), on the same LAN behind the 5G router. It is the target of the old "odoo2" port forward. Its own WAN, purpose and rules are unknown. | Found and identified. Contents **not checked** (needs the owner to sign in). |
| Device `192.168.7.179` | A web page titled "Web Access", type unknown | Found, **not identified** |
| Device `192.168.7.176` | Seen on the LAN, no web page | Found, **not identified** |
| Other Wi-Fi networks this laptop has used | `TP-Link_0286` (and a phone hotspot). Could be another site with a different internet line. | Inference only. **Not checked.** |
| Company servers, NAS, virtual machines, branches | Nothing in the repository, the laptop or this LAN points to one | **Not checked**: no access beyond this LAN. Only the owner knows whether they exist. |

## 2. Networks and connections checked

| Connection | Result | Status |
|---|---|---|
| STC 5G router (ZTE MC801A) at this site | WAN `10.104.182.113` (private), public `93.168.54.108`: **CGNAT** | Verified (router page, read only) |
| Inbound IPv4 | Impossible behind CGNAT | Verified |
| Inbound IPv6 | Blocked (probes from 4 countries), no setting to open it, prefix changes on reconnect | Verified |
| Upload / download | 4.0 to 5.4 Mbit/s / 57 to 65 Mbit/s | Verified (measured) |
| The MikroTik's upstream | Unknown: it may only sit behind the 5G router, or have its own line | **Not checked** |
| Office, branch or fibre lines elsewhere | Unknown | **Not checked** |

## 3. Domains, hosting and accounts

| Item | Evidence | Status |
|---|---|---|
| **evesarts.com** | Registered 2017-01-04 at **GoDaddy**, DNS at GoDaddy (`ns33/ns34.domaincontrol.com`), **expires 2027-01-04**, transfer and update locks on. `www.evesarts.com` serves "فنون حواء - إدارة فرق التركيب" (field installation team management) with the EVE'S ARTS name, so it belongs to the company. | Ownership is an inference from the public site. Account access **not checked**. |
| Subdomains in use | `www` and `erp` point to **Railway** apps (`*.up.railway.app`). The apex has no address. **Correction (second pass):** the domain does carry company email. Its MX records point to Google Workspace, and SPF, DKIM and DMARC also cover Brevo. See the second investigation. `academy`, `learn` and `learning` are free. | Verified (public DNS) |
| Railway account | The company already hosts two apps there | Exists (inferred from DNS). Plan and payer **not checked**. |
| Cloudflare account | No cloudflared login on this laptop | **Not checked**: only the owner knows |
| Other domains | `evesarts.sa`, `evesarts.com.sa`, `eves-arts.com` and similar names do not exist | Verified (public DNS) |

## 4. Free options with verified terms

| Service | Cost and terms (official pages) | Fit |
|---|---|---|
| Cloudflare free plan, full DNS setup + named tunnel | Tunnel is free on every plan and needs the domain's DNS on Cloudflare. A subdomain-only zone needs Enterprise. A CNAME (partial) setup needs Business or Enterprise. | Good, but only by moving the **whole** evesarts.com DNS to Cloudflare, or with a separate free domain |
| EU.org | Free. Mostly for non-profits, and accepts small commercial sites only as a last resort. Each request is reviewed by hand. | Possible, slow, not guaranteed |
| Cloudflare quick tunnel | Free, for testing only, address changes on restart | Interim only |
| Railway | Free plan $0, Hobby $5 a month including $5 of usage, beyond that charged | Moving the academy there would move the backend and risk charges |

## 5. Excluded, and why

| Option | Reason |
|---|---|
| Direct IPv4 at this site (DuckDNS, Caddy, port forward) | CGNAT, verified |
| Direct IPv6 at this site | Inbound blocked with no setting to open it. Prefix changes. Not every visitor has IPv6. |
| Tailscale Funnel | Free plan is non-commercial. No custom domain. |
| zrok free | Interstitial page shown to visitors. Daily bandwidth cap. |
| ngrok free | Too small (1 GB a month). Custom domains are paid. |
| Cloudflare for `academy.evesarts.com` only, DNS staying at GoDaddy | Needs a Business plan (partial) or Enterprise (subdomain zone). Not free. |
| Oracle Cloud and Google Cloud free tiers | Need a bank card. Moving the backend is out of scope. |
| Railway for the academy | Usage-based charges beyond the included amount, and it moves the backend |

## 6. The three best architectures

| | A. Company domain on Cloudflare + named tunnel | B. EU.org + named tunnel | C. A site with a public IP (if one exists) |
|---|---|---|---|
| Address | `academy.evesarts.com` | `academy.<name>.eu.org` | `academy.evesarts.com` (A record at GoDaddy) |
| Cost | 0, as long as the domain is renewed as it is today | 0 | 0 |
| Waiting | None once GoDaddy access is available | Days to weeks, maybe refused | Depends on finding the site |
| Touches production | Yes: evesarts.com nameservers move to Cloudflare, and `www` and `erp` must be copied exactly first | No | Only one new record |
| Works behind CGNAT | Yes | Yes | Not needed |
| Professional | Most | Least | Most |
| Verified | Domain and DNS: yes. Access: no. | Terms: yes | **Not checked** |

## 7. Recommendation

**A: move evesarts.com DNS to Cloudflare's free plan and publish `academy.evesarts.com` through a named tunnel.**

- It uses a domain the company already owns.
- The URL is the most professional, and there is no approval wait or third-party policy risk.
- It keeps the current Docker app and data, opens no ports, and works behind CGNAT.
- The tunnel reconnects by itself after a restart.

It is not final until three things are confirmed:
- **Who controls the GoDaddy account**, and whether the domain will renew before **2027-01-04**. If it is not renewed, the company loses `www` and `erp` too, so this is urgent whatever the academy choice.
- That copying the `www` and `erp` records to Cloudflare keeps the Railway apps working. Railway custom domains work with external DNS; check this on the day before switching.
- Whether a better site exists (option C), which only the owner can say.

If GoDaddy access is not available, B is the fallback.

**Independent of the route**, the laptop itself needs:
- mains power: it is on battery now;
- automatic sign-in, or another way for Docker to start without a person;
- more memory headroom: 0.8 GB free out of 7.4 GB.

## 8. Still needed from the owner

1. GoDaddy: who owns the account, read-only access (you sign in yourself), the auto-renew status.
2. Railway: who pays and which plan. Read only.
3. MikroTik `192.168.7.10`: sign in on WebFig yourself so its WAN and rules can be read (no changes).
4. Any office, branch, server, NAS or fibre line, and where `TP-Link_0286` is.
5. Whether the company already has a Cloudflare account.
6. What the `192.168.7.179` "Web Access" device is.
7. Why the laptop is running on battery.

## 9. Plan after approval (nothing done yet)

1. Back up the database and record the current GoDaddy DNS records.
2. In a free Cloudflare account, add evesarts.com and check that the imported records match (`www` and `erp` to Railway, set to DNS only).
3. Change the nameservers at GoDaddy (the owner, or with the owner signed in). Wait for propagation and check that `www` and `erp` still work.
4. Create a named tunnel with the public hostname `academy.evesarts.com` pointing to `http://caddy:80`.
5. Put the token and hostname in `.env.academy` and recreate only the tunnel and web services. Update `SITE_URL`, allowed hosts and the email links.
6. Test sign-up, verification, sign-in, a course, a certificate and its check page from a phone on mobile data.
7. Laptop: mains power, automatic sign-in or a startup task, and the existing restart policies.
