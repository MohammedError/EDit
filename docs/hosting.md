# Moving the academy to a real server

> **Outdated on 2026-12-23.** The academy no longer depends on a quick tunnel: its permanent address is https://academy.fanoun.workers.dev ([docs/academy/19-workers-dev-address.md](academy/19-workers-dev-address.md)). The server options below are still unbought and unapproved.

The academy runs today on the owner's computer, reached through a free Cloudflare quick tunnel. That is a working
environment, not hosting: it is available only while the computer is on and signed in, the address changes when Docker
restarts, and nothing guarantees it stays up. This page says what moves to a server, and what has to be decided first.
Nothing here has been bought or deployed; each cost needs the owner's approval.

## What moves as it is

| Part | On this computer | On a server |
|---|---|---|
| Application | `deploy/academy/compose.yml`, image built from the repository | The same file and image |
| Database | PostgreSQL 17 in the volume `academy_db` | The same, in a volume on the server's disk |
| Uploaded images and files | Stored inside the database (`courses.Asset`) | Nothing extra: they move with the database |
| Queue | Redis in `academy_redis` (append-only file) | The same |
| Background work | One worker with the scheduler inside | The same; more concurrency if needed |
| Email | Gmail relay (app password), only to the owner's addresses | See "Email" below |
| Secrets | `.env.academy`, git-ignored | The same file, readable only by the account that runs Docker |
| Backups | Daily `pg_dump` into `backups/academy`, kept 14 days | The same, plus a copy off the server |

## What changes on a server

- **The address and HTTPS.** A domain points at the server (an A record). In `deploy/academy/Caddyfile`, `:80` becomes the
  domain, and Caddy obtains and renews its certificate by itself; ports 80 and 443 open on the server's firewall. The
  `tunnel` service is removed, `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` name the domain only, `SITE_URL`
  becomes `https://<domain>`, and `DJANGO_HSTS_SECONDS` is raised once HTTPS is confirmed.
- **Sample data off.** `ACADEMY_PREVIEW` is removed, so `seed_preview` refuses to run, and the first administrator is
  created with `manage.py createsuperuser` or the existing roles.
- **Email.** A consumer Gmail account works for small volumes (Gmail allows about 500 recipients a day) and sends as that
  Gmail address. Sending as the company (`@company-domain`) needs the domain's SPF and DKIM records and, at volume, DMARC
  ([Google sender guidelines](https://support.google.com/a/answer/81126)). Until those records are published and checked,
  nothing should claim the company domain is set up. `EMAIL_PILOT_RECIPIENTS` stays in place until the owner authorises
  sending to employees; only then `EMAIL_ALLOW_ALL_RECIPIENTS=true`.
- **Backups off the server.** A copy of `backups/academy` goes somewhere else every day (another machine, or storage the
  owner chooses). A backup on the same disk does not survive the disk.
- **Updates.** `git pull`, `academy.ps1 up` (or the same `docker compose build` and `up -d` on Linux): the migrate step runs
  first and the web service starts only if it succeeds. Migrations are additive (docs/academy); a backup is taken before.
- **Monitoring.** Every service has a health check (`docker compose ps` shows it); logs are kept by Docker, 3 files of
  10 MB per service. An outside check of `https://<domain>/healthz` every few minutes tells the owner when it is down.
- **Permissions.** No database or Redis port is published; only Caddy faces the internet. The server account that runs
  Docker is the only one that can read `.env.academy` and the backups.

## Decisions only the owner can make

1. Which server (and its monthly cost), or keep this computer.
2. Which domain or subdomain, and who manages its DNS.
3. Whether email keeps coming from the Gmail account, or from the company domain (then SPF, DKIM and DMARC must be set).
4. Where the off-server backup copy lives.
5. When real employees are added and email may reach them.
