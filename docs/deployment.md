# Deployment (staging and production)

## How it fits together

```
 Employees' browsers                                   Admins' browsers
        │                                                     │
        ▼                                                     ▼
 GitHub Pages  https://mohammederror.github.io/EDit/   https://<api-domain>/manage/
 (static site: journey + /verify/)                            │
        │  fetch() with a bearer token                        │
        ▼                                                     ▼
 ┌──────────────── one Linux server, Docker ───────────────────────────────┐
 │ caddy (HTTPS, Let's Encrypt) ──► web (gunicorn + Django: /api/v1, /manage)│
 │ worker + beat (Celery: emails, scheduled campaigns)                     │
 │ db (PostgreSQL 17)  redis   backup (nightly, verified)   migrate (once) │
 └──────────────────────────────────────────────────────────────────────────┘
        │
        ▼
 Microsoft 365 (Graph API) ──► OTP codes, invitations, reminders, certificate emails
```

[`docker-compose.prod.yml`](../docker-compose.prod.yml) starts these services:

| Service | Role |
|---|---|
| `caddy` | HTTPS on ports 80 and 443. Gets and renews Let's Encrypt certificates automatically. Optional admin network allowlist. |
| `web` | Gunicorn serving Django: the employee API (`/api/v1/`), the admin (`/manage/`) and its sign-in. Static files by WhiteNoise. |
| `worker`, `beat` | Celery: the email queue and scheduled campaigns. |
| `migrate` | On every deploy: applies migrations and loads the validated awareness content, then exits. Nothing else starts if it fails. |
| `db`, `redis` | PostgreSQL 17 and Redis. Never published outside the server. |
| `backup` | A nightly `pg_dump`, verified after it is written, kept 14 days by default, saved to `./backups`. |

The employee site has no server of its own: GitHub Pages serves it, and it talks to the API. The certificate QR
code points at the verify page (`CERTIFICATE_VERIFY_BASE_URL`), which asks the API for the record.

## What the owner provides

These are the only things that need the company's accounts or authorisation. Everything else is ready.

| # | Item | Why | Notes |
|---|---|---|---|
| 1 | **A server** (or approval of its cost) | Runs the API, admin, database and email queue | See [Choosing a server](#choosing-a-server). 2 vCPU, 4 GB RAM, 40 GB disk is plenty. |
| 2 | **A hostname for the API** | HTTPS needs a name | Best: a company subdomain such as `awareness-api.company.com` (one DNS A record). Free alternatives below. |
| 3 | **Microsoft 365 app registration** for the sending mailbox | Sends codes and certificates without a mailbox password | [Steps](#email-microsoft-365-through-graph). Needs a tenant admin. |
| 4 | **An authorised test mailbox** | Acceptance test on production before anyone else receives email | Goes into `EMAIL_PILOT_RECIPIENTS`. |
| 5 | **Go-live approval** | Switches the public site from the old edition to the new one | One command, reversible in a minute ([Go-live](#go-live-and-rollback)). |

Decide one more thing before real certificates are issued: **the long-term verify address**. Every certificate's QR
code contains it, so it must keep working for years. The default is the GitHub Pages address. If the company prefers
its own domain for the site, set that up first.

## Choosing a server

| Option | Cost | Good for | Watch out for |
|---|---|---|---|
| **Oracle Cloud Always Free** (Ampere A1, Ubuntu) | $0 | Lowest cost; regions include Jeddah | Card needed to sign up. Create the VM at **2 OCPU / 12 GB or less** (the 2026 free allowance). Free capacity can be scarce in some regions. |
| **Hetzner Cloud** (e.g. 2 vCPU / 4 GB) | About €4–5 a month at the time of writing; confirm on hetzner.com/cloud | Simple, reliable, quick | Data centres in Europe and the US. |
| **A company VM** (Azure, on-premises…) | Existing budget | Fits company IT and data policies | Needs ports 80/443 from the internet to the VM, or a reverse proxy in front. |

If company policy or data-protection guidance requires employee data (names and work emails) to stay in Saudi
Arabia, choose a server in a Saudi region. Ask the company's data-protection contact; the app does not decide this.

Free hostname options if a company subdomain is not available yet: **DuckDNS** (`name.duckdns.org`, sign-in with
GitHub, `--profile duckdns` keeps it pointed at the server), or **sslip.io** (`203-0-113-7.sslip.io` resolves to that
IP, no sign-up). Both work with Let's Encrypt. Employees never see this name; only admins and the browser do.

## First deployment

1. **Prepare the server** (Ubuntu 22.04/24.04). SSH in and run the setup script, then log out and back in. It
   installs Docker, opens 80/443 in the OS firewall, enables automatic security updates and adds swap. On Oracle,
   also add ingress rules for TCP 80 and 443 in the VCN security list.
   ```sh
   git clone https://github.com/MohammedError/EDit.git academy && cd academy
   git checkout <release branch or tag>
   sh deploy/server-setup.sh
   ```
2. **Point the API hostname** at the server's public IP (DNS A record), and wait until it resolves.
3. **Create the settings file.** Fill in every empty value. Keep `EMAIL_TEST_MODE=true` for now.
   ```sh
   cp .env.production.example .env.production && chmod 600 .env.production
   python3 -c "import secrets; print(secrets.token_urlsafe(50))"   # once for DJANGO_SECRET_KEY, once for POSTGRES_PASSWORD
   ```
   The awareness settings are already set for GitHub Pages (`AWARENESS_FRONTEND_URL`, `CERTIFICATE_VERIFY_BASE_URL`,
   `API_ALLOWED_ORIGINS`). Set `AWARENESS_REPORT_CONTACT_*` to the company's real reporting contact.
4. **Start the stack**, then check it:
   ```sh
   alias dc='docker compose -f docker-compose.prod.yml --env-file .env.production'
   dc up -d --build
   dc ps                                   # web healthy, migrate exited 0
   dc logs migrate | tail -3               # "Synced experience ..."
   curl -s https://<api-domain>/healthz    # {"status": "ok"}
   ```
5. **Create the first administrator** (the password is typed on the server, never stored anywhere else):
   ```sh
   dc exec web python manage.py createsuperuser
   dc exec web python manage.py assign_role you@company.com system_admin
   ```
   Admins sign in at `https://<api-domain>/accounts/login/`. Other roles: `campaign_admin`, `content_editor`,
   `reporting_viewer` (assign the same way, or add the person and role from the admin).
6. **Connect email** ([Microsoft 365 through Graph](#email-microsoft-365-through-graph)) and run the
   [acceptance test on production](#acceptance-test-on-production).
7. **Go live** ([below](#go-live-and-rollback)) once the acceptance test passes and the owner approves.

## Email: Microsoft 365 through Graph

Exchange Online is retiring Basic authentication for SMTP AUTH, so the platform sends through the Graph API with an
app registration (OAuth client credentials). No mailbox password is stored anywhere.

1. **Sending mailbox:** use a shared mailbox such as `awareness@company.com` (no licence needed for a shared mailbox).
2. **Register the app** (Microsoft Entra admin center → App registrations → New registration). Name it, for example,
   "EVE'S ARTS Awareness". Note the **Application (client) ID** and the **Directory (tenant) ID**.
3. **Create a client secret** (Certificates & secrets). Copy the **value** straight into `.env.production` on the
   server. Note its expiry date: secrets last at most 24 months, so put a renewal reminder in the calendar.
4. **Allow it to send as that one mailbox only.** Recommended: Exchange Online *RBAC for Applications*, scoped to
   the mailbox, and **no** tenant-wide Mail.Send consent in Entra (an Entra consent would apply to every mailbox).
   In Exchange Online PowerShell (`Connect-ExchangeOnline`):
   ```powershell
   New-ServicePrincipal -AppId <client-id> -ObjectId <enterprise-app-object-id> -DisplayName "EVE'S ARTS Awareness"
   New-ManagementScope -Name "Awareness sender" -RecipientRestrictionFilter "PrimarySmtpAddress -eq 'awareness@company.com'"
   New-ManagementRoleAssignment -App <client-id> -Role "Application Mail.Send" -CustomResourceScope "Awareness sender"
   Test-ServicePrincipalAuthorization -Identity <client-id> -Resource awareness@company.com   # InScope: True
   ```
   The object ID is the *Enterprise application's* object ID, not the app registration's. Microsoft documents this
   under "Role Based Access Control for Applications in Exchange Online". Older tenants may use an application access
   policy instead, which is the same idea.
5. **Settings** in `.env.production`:
   ```
   EMAIL_BACKEND=apps.core.mail_graph.GraphEmailBackend
   GRAPH_TENANT_ID=<tenant id>
   GRAPH_CLIENT_ID=<client id>
   GRAPH_CLIENT_SECRET=<secret value>
   GRAPH_SENDER=awareness@company.com
   DEFAULT_FROM_EMAIL=EVE'S ARTS <awareness@company.com>
   EMAIL_PILOT_RECIPIENTS=<authorised test mailbox>,<your own admin address>
   EMAIL_TEST_MODE=false
   ```
   Then `dc up -d`. With `EMAIL_PILOT_RECIPIENTS` set, real email can reach **only** those addresses. Every other
   recipient is refused before Microsoft is contacted, and shows as `pilot_blocked` in the message log.
6. **Verify the provider** in the admin (Email provider → Send me a code). The code goes to your own inbox, which
   must be on the pilot list. Real sending stays blocked until this succeeds.

SPF/DKIM/DMARC are already in place for a domain that uses Microsoft 365 mail; nothing extra is needed for Graph.

## Acceptance test on production

With the pilot list in place, nobody but the test mailbox can receive anything.

1. In the admin, add one employee whose email is the **authorised test mailbox** (Employees → Add).
2. Open the new site at its production build (before go-live: serve the production build anywhere, or publish it
   at `/preview/` temporarily). Sign in with the test mailbox, enter the emailed code, complete the five scenes and
   the assessment.
3. Check that the **certificate email** arrives with the PDF, that the certificate verifies on the public verify page
   and from a phone (scan the QR code), and that signing in again on another device shows the same certificate.
4. In the admin: the result shows under Awareness results; the audit log shows the actions.
5. Run a backup and a restore drill ([Backups and restore](#backups-and-restore)).

Only after this passes: empty `EMAIL_PILOT_RECIPIENTS` **with the owner's authorisation**, import the real roster
(Employees → Import, review, apply) and send the invitation campaign.

## Go-live and rollback

The public address `https://mohammederror.github.io/EDit/` serves the `gh-pages` branch. Before the redesign, the
site was tagged `pages-live-before-redesign`; the review build lives at `/EDit/preview/`.

**Go-live** (after the acceptance test and the owner's approval):

```sh
python scripts/build_web.py --env production --api-base https://<api-domain>/api/v1
python scripts/publish_pages.py --source build/web/production --target root           # dry run: shows the change
python scripts/publish_pages.py --source build/web/production --target root --push    # publish
```

The script refuses demo builds and builds whose API is not https or is a local address. It keeps `preview/`. It
prints the commit it pushed and the exact rollback command.

**Rollback** of the site (about a minute, no history rewritten):

```sh
python scripts/publish_pages.py --rollback <commit printed at go-live> --push
```

The old edition does not depend on the new server, so rolling back the site is enough. Stop the server afterwards
with `dc stop` if wanted. The database and backups stay. For a full return to the pre-redesign files, the tag
`pages-live-before-redesign` has them.

## Rehearse the production stack on a workstation

Before deploying (and after significant changes), run the real production stack locally with
[`deploy/rehearsal/compose.override.yml`](../deploy/rehearsal/compose.override.yml). It uses the same image, settings,
Caddy, migrate step and backup service, bound to `127.0.0.1` only. Emails stay in test mode in a local Mailpit.

1. Create a rehearsal env file outside the repository (copy `.env.production.example`), with `ACADEMY_DOMAIN=localhost`,
   `DJANGO_ALLOWED_HOSTS=localhost`, `DJANGO_CSRF_TRUSTED_ORIGINS=https://localhost:8443`, `SITE_URL=https://localhost:8443`,
   `AWARENESS_FRONTEND_URL=https://localhost:9443/`, `CERTIFICATE_VERIFY_BASE_URL=https://localhost:9443/verify/`,
   `API_ALLOWED_ORIGINS=https://localhost:9443`, `EMAIL_TEST_BACKEND=django.core.mail.backends.smtp.EmailBackend`,
   `EMAIL_TEST_HOST=mailpit`, `EMAIL_TEST_PORT=1025`, fresh random secrets, and `APP_ENV_FILE=<its own path>`.
2. Build the site against it and start the stack:
   ```sh
   python scripts/build_web.py --env production --api-base https://localhost:8443/api/v1 --out build/web/rehearsal
   export APP_ENV_FILE=<rehearsal env file>
   docker compose -p academy-rehearsal -f docker-compose.prod.yml -f deploy/rehearsal/compose.override.yml \
     --env-file "$APP_ENV_FILE" up -d --build
   ```
3. Run the browser acceptance tests against it (see [e2e/conftest.py](../e2e/conftest.py)):
   ```sh
   E2E_FRONTEND=https://localhost:9443/ E2E_SERVER=https://localhost:8443 E2E_MAILPIT=http://127.0.0.1:8026 \
   E2E_INSECURE_TLS=1 E2E_COMPOSE="docker compose -p academy-rehearsal -f docker-compose.prod.yml \
     -f deploy/rehearsal/compose.override.yml --env-file $APP_ENV_FILE" \
   python -m pytest -c e2e/pytest.ini e2e
   ```
4. Remove it afterwards: `docker compose -p academy-rehearsal ... down -v` (this deletes only the rehearsal's volumes).

## Updating

```sh
dc exec backup sh /usr/local/bin/backup.sh      # before releases with migrations
git pull
dc up -d --build
```

Migrations and the awareness content load run before the new web workers start. For content changes, edit
`content/awareness/*.json`, check with `python manage.py load_awareness --check`, rebuild and republish the site
(`build_web.py` + `publish_pages.py`) and update the server, so both sides carry the same content version.

## Monitoring and logs

- **Health:** `https://<api-domain>/healthz` returns `{"status": "ok"}` when the app and database answer. Point an
  external uptime monitor at it (any free uptime service works).
- **Logs:** `dc logs -f web worker caddy`. Errors are logged without personal data: email failures log the error
  class only, never the address or a code.
- **Email delivery:** Admin → Campaigns → messages (status per recipient), and the Email provider page.
- **Audit log:** Admin → Audit log records sign-ins, imports, campaign launches, revocations and reissues.

## Backups and restore

- **Automatic backups:** every day at `BACKUP_HOUR_UTC` (23:00 UTC by default, 02:00 in Riyadh) to `./backups/academy-<timestamp>.dump`.
  - Each dump is checked with `pg_restore --list` before older dumps are pruned. A failed dump therefore never deletes a good one.
  - Retention is `BACKUP_RETENTION_DAYS`.
- **Manual backup:** `dc exec backup sh /usr/local/bin/backup.sh`
- **Off-server copy:** copy `./backups` to separate storage every day, such as object storage or another machine. A backup on the same disk does not protect against losing the server.
- **Restore:** this replaces the database. The script takes a safety backup first, so a restore can itself be undone.
  ```sh
  dc stop web worker beat
  dc run --rm -v ./deploy/restore.sh:/restore.sh:ro --entrypoint sh backup /restore.sh /backups/academy-<timestamp>.dump --yes
  dc up -d
  ```
- **Restore drill:** do one every quarter, and before go-live. Rehearsed on 2026-12-06 on the production stack: backup, database volume deleted, restore into an empty database, identical counts, certificates verify.

## Security notes

- The real client IP is taken from the `X-Forwarded-For` header, trusting exactly one proxy (`TRUSTED_PROXY_COUNT=1`, set in the compose file).
  - Caddy replaces any header the client sends, so the IP cannot be spoofed.
  - Audit logs, rate limits and login lockout all use this IP.
  - Do not publish the `web` port directly. If you do, set `TRUSTED_PROXY_COUNT=0`.
- Per-IP ceilings on the public API are generous (an office can share one address): `AWARENESS_CODE_REQUESTS_PER_IP_HOUR`,
  `AWARENESS_CODE_CHECKS_PER_IP_10MIN`, `AWARENESS_CERTIFICATE_LOOKUPS_PER_IP_10MIN`. The strict limits are per address.
- Optional: `ADMIN_ALLOWED_IPS` limits `/manage/`, `/accounts/` and `/system-admin/` to the company's networks (Caddy
  answers 404 elsewhere). The employee API and verification are never restricted.
- Production refuses weak secret keys and SQLite. It sets HSTS, secure cookies, a strict CSP and an SSL redirect. `manage.py check --deploy` passes.
- Secrets live only in `.env.production` on the server, or in a secret manager. That file is git-ignored and is not copied into the image.

## Official logo

Copy the official logo, as PNG or JPG with a transparent background, to `static/brand/logo.png`. Then set:

```
BRAND_LOGO_PATH=/app/static/brand/logo.png
```

Rebuild the image. Certificates then use the logo. Without it they show the typographic EVE'S ARTS wordmark. The app never generates or guesses a logo.
