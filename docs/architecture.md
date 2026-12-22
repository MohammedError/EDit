# How the academy runs (decided 2026-12-21)

Zero cost, on the computer the company already has. This page records the choice, why, what it depends on, and how to
operate it. Each claim about a service was checked on its official page on 2026-12-21 (links below).

## The decision

**One application in Docker on this computer, reached through a Cloudflare Tunnel.**

- Django serves the pages and the data from one origin: the Studio, the employee pages, the management pages, sign-up,
  email links. No separate frontend, no cross-origin calls, first-party session cookies.
- Docker runs PostgreSQL, Redis, the background worker (email, reminders, scheduled messages), Caddy, a daily backup and
  the tunnel. Restart policies bring everything back when Docker starts.
- The tunnel is an outbound connection from this computer to Cloudflare: no port is opened on the computer or the router.
- Email leaves through the company's existing Gmail account (SMTP with an app password), from the worker only.

## What was compared

| Option | Cost | Stable address | Works behind this router | Terms for a company | Verdict |
|---|---|---|---|---|---|
| Cloudflare named tunnel + a domain on Cloudflare | Free plan; the domain is the only possible cost | Yes | Yes (outbound) | Free plan, $0 | **Chosen**, with a free domain (below) |
| Cloudflare quick tunnel | Free, no account | No: new address when it restarts | Yes | "for testing and development" only; 200 requests in flight; no uptime guarantee | **Interim only**, until the domain exists |
| Router port forward + Duck DNS + Let's Encrypt | Free | Yes | Very unlikely: the router is a ZTE CPE on a carrier network (a private 10.x hop), which usually means carrier-grade NAT, and UPnP is off | Duck DNS has no commercial restriction | Not possible to confirm without the router's admin page; kept as a fallback |
| Tailscale Funnel | Free Personal plan | Yes (`*.ts.net`) | Yes | Personal plan "only suitable for non-commercial use" | Rejected (company use) |
| ngrok free | Free | One development domain | Yes | 1 GB a month of transfer, 20k requests | Rejected (too small) |
| Frontend on GitHub Pages + backend here | Free | Pages address is stable | Backend still needs the tunnel | Pages forbids running a business service and "sensitive transactions (passwords)" | Rejected: sign-in forms cannot live there, and the pages are rendered by Django |

## The free domain (the one step that needs the owner)

A stable address needs a domain on Cloudflare. The zero-cost way is a subdomain from **EU.org**: free; it accepts small
commercial sites "as a very last resort", which describes a zero-budget company academy; each request is approved by a
person and "can take a few days" ([nic.eu.org](https://nic.eu.org/), [policy](https://nic.eu.org/policy.html)).

1. Create a free Cloudflare account and add the domain name you will request (it shows the two Cloudflare nameservers).
2. Request the subdomain at nic.eu.org with those nameservers, and wait for the approval email.
3. In Cloudflare: Zero Trust, Networks, Tunnels, create a tunnel (type cloudflared), copy its token, and add a public
   hostname, for example `academy.<your-subdomain>.eu.org`, pointing to `http://caddy:80`.
4. Put the token and the hostname in `.env.academy`: `CLOUDFLARE_TUNNEL_TOKEN=...` and `ACADEMY_HOSTNAME=academy.<...>`,
   set `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` to that hostname only, and `DJANGO_HSTS_SECONDS=31536000`.
5. `academy.ps1 up -SkipBuild`: the script switches to the named tunnel by itself. The address never changes again.

Until then the academy runs on a quick tunnel; its address is in `build\preview-access.txt` and changes only when Docker
or the computer restarts.

## Operating it

All commands: `powershell -ExecutionPolicy Bypass -File deploy\academy\academy.ps1 <command>` (details in
docs/deployment.md, "The academy").

| Task | Command or place |
|---|---|
| Start, or update after code changes | `up` (builds) or `up -SkipBuild` |
| See health and memory | `status` |
| The current address | `address` (also run at every sign-in by the scheduled task) |
| Back up now / put a backup back | `backup` / `restore backups\academy\<file>.dump` (a daily backup is automatic, kept 14 days) |
| Create the Administrator (once) | `admin`; the sign-in details go to `build\admin-access.txt` only |
| Add employees who may sign up | Management, Employees (one by one or the import file); then they create their account at `/sign-up/` |
| Logs | `logs`, or `logs worker` for email |

## Accounts and security

- **Employees create their own account** at `/sign-up/` only if their work email is on the employee list, active. The
  account starts switched off; a link (256-bit random, stored only as a SHA-256 hash, valid 30 minutes, usable once, a new
  one cancels the old) switches it on. Resending waits a minute; at most 5 emails an hour per address and 20 per network
  address; guessing links is stopped after 20 failures in 10 minutes. The page says the same thing for every address, so it
  never reveals who is on the list. Opening the link changes nothing; pressing its button does (mail scanners open links).
- **One Administrator**, created once by `admin`. The database refuses a second superuser, the full role cannot be given to
  anyone else, and the low-level admin site opens only for the Administrator (and is closed from outside entirely).
- Passwords: Django's PBKDF2 hashing, at least 12 characters, not common, not like the email; sign-in attempts are locked
  after 5 failures for 15 minutes.
- Sessions: secure, HTTP-only, same-site cookies, 8 hours. CSRF on every form. A strict content security policy. No CORS:
  other sites cannot read the academy's responses.
- Only Caddy faces the tunnel; the database, Redis and the app have no route to the internet; only the worker reaches Gmail.
- Secrets live in `.env.academy` (git-ignored), never in images, the repository or logs.

## Email

- Gmail allows about 500 recipients a day for a consumer account; the academy's own cap is set in `OUTBOX_DAILY_LIMIT`.
- Until the owner allows employees to receive email, real sending reaches only the Gmail inbox and its "+" aliases
  (`EMAIL_PILOT_RECIPIENTS` in `.env.academy`). When real employees are added and email to them is approved, empty that list
  and set `EMAIL_ALLOW_ALL_RECIPIENTS=true`.
- Messages are sent as the Gmail address. Sending as a company domain would need its SPF and DKIM records.

## Limits to know

- The academy is up while this computer is on, signed in to Windows, and online. Docker Desktop starts with the Windows
  session; after a power cut or a reboot it comes back once someone signs in (or Windows signs in automatically, if you
  choose to enable that). The scheduled task then refreshes the address.
- Until the domain is ready: the quick-tunnel address changes after a restart, and Cloudflare offers quick tunnels for
  testing (200 requests in flight, no uptime guarantee). People signed in must sign in again after the address changes.
- One computer is one point of failure: keep a copy of `backups\academy` somewhere else.

## Sources (read 2026-12-21)

- Cloudflare quick tunnels: https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/
- Cloudflare tunnel prerequisites: https://developers.cloudflare.com/tunnel/get-started/
- Cloudflare plans: https://www.cloudflare.com/plans/
- Tailscale pricing (non-commercial Personal plan): https://tailscale.com/pricing ; Funnel: https://tailscale.com/kb/1223/funnel
- Duck DNS terms: https://www.duckdns.org/tac.jsp
- GitHub Pages limits: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
- ngrok pricing: https://ngrok.com/pricing
- EU.org: https://nic.eu.org/ , https://nic.eu.org/policy.html , https://nic.eu.org/register.html
