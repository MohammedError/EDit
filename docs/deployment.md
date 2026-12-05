# Deployment (staging and production)

The stack runs on one Linux server with Docker. [`docker-compose.prod.yml`](../docker-compose.prod.yml) starts these services:

| Service | Role |
|---|---|
| `caddy` | HTTPS on ports 80 and 443. Gets and renews Let's Encrypt certificates automatically. |
| `web` | Gunicorn serving Django, with static files served by WhiteNoise. |
| `worker`, `beat` | Celery: the email queue and scheduled campaigns. |
| `migrate` | Applies database migrations on every deploy, then exits. |
| `db`, `redis` | PostgreSQL 17 and Redis. They are not exposed outside the server. |
| `backup` | A nightly `pg_dump`, checked after it is written, kept for 14 days by default, saved to `./backups`. |

Staging uses the same file and image, with fictitious data and its own env file.

## Free setup (zero cost)

Everything below runs on free plans. Limits are as of December 2026, so check each provider's page when signing up.

| Need | Free option | Limit to know |
|---|---|---|
| Server | Oracle Cloud **Always Free**: Ampere A1 (ARM), Ubuntu | Create the VM at **2 OCPU / 12 GB RAM or less**. Oracle halved the free allowance in 2026 and terminates instances above it. |
| Domain | A subdomain of the company's existing domain (a free DNS record), otherwise **DuckDNS** (`yourname.duckdns.org`) | DuckDNS cannot hold the DNS records needed to authenticate email, so use it for the website only. |
| HTTPS | Caddy + Let's Encrypt (built in) | None in practice |
| Email | **Brevo** free plan through django-anymail | 300 emails a day with a Brevo footer. Set `EMAIL_DAILY_LIMIT=280`: larger campaigns are spread over several days automatically. |
| Backups | The built-in nightly backup, plus a copy to Oracle Object Storage (Always Free includes storage) | Keep at least one copy off the VM |
| Code and CI | GitHub (private repository, Actions free minutes) | None in practice |

Steps:

1. **Create the Oracle VM.**
   1. Create a free Oracle Cloud account. The card is used only to verify identity.
   2. Create a VM: Ubuntu 24.04, shape `VM.Standard.A1.Flex` with 2 OCPU and 12 GB.
   3. Add your SSH key and give the VM a public IP.
   4. Under Networking → VCN → Security List, add ingress rules for **TCP 80** and **TCP 443** from `0.0.0.0/0`.
2. **Point the domain** at the VM's public IP.
   - **Company domain:** add an A record for the subdomain.
   - **DuckDNS:**
     1. Sign in at duckdns.org with GitHub or Google.
     2. Add a subdomain such as `evesarts-academy` and enter the VM's IP.
     3. Copy the token into `.env.production` (`DUCKDNS_SUBDOMAIN`, `DUCKDNS_TOKEN`).
     4. Set `ACADEMY_DOMAIN`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` and `SITE_URL` to `evesarts-academy.duckdns.org`.
     5. Start the stack with `--profile duckdns` added. The `duckdns` service then keeps the name pointed at the server even if Oracle changes its IP.

     The token controls your DuckDNS name: keep it only in `.env.production` on the server.
3. **Prepare the server.** SSH in and run the setup script, then log out and back in:
   ```sh
   git clone https://github.com/MohammedError/EDit.git academy && cd academy
   sh deploy/server-setup.sh
   ```
   If the repository is private, clone with a read-only GitHub deploy key or a fine-grained token.
4. **Follow [First deployment](#first-deployment)** from step 2, with `EMAIL_TEST_MODE=true`.
5. **Connect free email when authorised.**
   1. Create a Brevo account.
   2. Authenticate the company's sender domain. Brevo shows the DKIM/SPF/DMARC records to add.
   3. Create an API key.
   4. Set `EMAIL_BACKEND=anymail.backends.brevo.EmailBackend`, `ANYMAIL_BREVO_API_KEY=…` and `EMAIL_DAILY_LIMIT=280`.
   5. Restart, verify the provider in the admin, and send a test to an internal inbox.
   6. Only then turn off test mode.

Everything above runs on images built for both ARM and x86, so the ARM VM needs no changes.

With DuckDNS, add the profile to every compose command:

```sh
docker compose -f docker-compose.prod.yml --env-file .env.production --profile duckdns up -d --build
```

**Email and DuckDNS.** Emails still need a sender domain the company controls, for the SPF/DKIM records. The website can stay on DuckDNS while emails are sent from the company domain. Before inviting real employees, move to a company subdomain. Links to an unfamiliar `*.duckdns.org` address are exactly what the awareness lessons teach staff to distrust. To switch, change the four domain settings and restart: Caddy issues the new certificate automatically.

## Before the first deployment

You need:

1. A Linux server with Docker Engine and Compose v2. Size: 2 vCPU, 4 GB RAM and 40 GB disk.
2. A domain such as `academy.company.com`, with a DNS A record pointing to the server. Ports 80 and 443 must be open.
3. An email provider for real sending, such as SMTP or Amazon SES. The sender domain needs SPF, DKIM and DMARC records. Real sending stays off until step 6 of [First deployment](#first-deployment).
4. A security review of the server: firewall, SSH keys only, automatic security updates.

## First deployment

1. Get the code onto the server:
   ```sh
   git clone https://github.com/MohammedError/EDit.git academy && cd academy
   ```
2. Create the settings file. Fill in every empty value and keep `EMAIL_TEST_MODE=true` for now:
   ```sh
   cp .env.production.example .env.production
   chmod 600 .env.production
   python3 -c "import secrets; print(secrets.token_urlsafe(50))"   # run once for DJANGO_SECRET_KEY, once for POSTGRES_PASSWORD
   ```
3. Start the stack:
   ```sh
   docker compose -f docker-compose.prod.yml --env-file .env.production up -d --build
   docker compose -f docker-compose.prod.yml --env-file .env.production ps
   ```
4. Create the first system administrator and load the content:
   ```sh
   alias dc='docker compose -f docker-compose.prod.yml --env-file .env.production'
   dc exec web python manage.py createsuperuser
   dc exec web python manage.py assign_role you@company.com system_admin
   dc exec web python manage.py load_content --publish
   ```
5. Check the deployment:
   - Open `https://<domain>/healthz`. It should show `{"status": "ok"}`.
   - Sign in at `/accounts/login/`.
   - Import a **test** roster of fictitious `example.com` addresses.
   - Run a test campaign. In test mode it is only written to the `worker` log.
6. Turn on real sending. This needs the business owner's authorisation.
   1. Set the provider credentials and `EMAIL_TEST_MODE=false` in `.env.production`.
   2. Run `dc up -d`.
   3. Verify the provider under **Email provider** in the admin.
   4. Send a test to an internal inbox.
   5. Only then import the real roster and launch.

## Updating

```sh
git pull
docker compose -f docker-compose.prod.yml --env-file .env.production up -d --build
```

Migrations run automatically before the new web workers start. Take a manual backup before releases that include migrations:

```sh
dc exec backup sh /usr/local/bin/backup.sh
```

## Backups and restore

- **Automatic backups:** every day at `BACKUP_HOUR_UTC` (23:00 UTC by default, 02:00 in Riyadh) to `./backups/academy-<timestamp>.dump`.
  - Each dump is checked with `pg_restore --list` before older dumps are pruned. A failed dump therefore never deletes a good one.
  - Retention is `BACKUP_RETENTION_DAYS`.
- **Off-server copy:** copy `./backups` to separate storage every day, such as object storage or another machine. A backup on the same disk does not protect against losing the server.
- **Restore:** this replaces the database. The script takes a safety backup first, so a restore can itself be undone.
  ```sh
  dc stop web worker beat
  dc run --rm -v ./deploy/restore.sh:/restore.sh:ro --entrypoint sh backup /restore.sh /backups/academy-<timestamp>.dump --yes
  dc up -d
  ```
- **Restore drill:** do one every quarter, and before go-live. Restore the latest dump into **staging**, sign in, and check the counts on the report page.

## Security notes

- The real client IP is taken from the `X-Forwarded-For` header, trusting exactly one proxy (`TRUSTED_PROXY_COUNT=1`, set in the compose file).
  - Caddy replaces any header the client sends, so the IP cannot be spoofed.
  - Audit logs, rate limits and login lockout all use this IP.
  - Do not publish the `web` port directly. If you do, set `TRUSTED_PROXY_COUNT=0`.
- Production refuses weak secret keys and SQLite. It sets HSTS, secure cookies, a strict CSP and an SSL redirect. CI runs `manage.py check --deploy`.
- Secrets live only in `.env.production` on the server, or in a secret manager. That file is git-ignored and is not copied into the image.

## Official logo

Copy the official logo, as PNG or JPG with a transparent background, to `static/brand/logo.png`. Then set:

```
BRAND_LOGO_PATH=/app/static/brand/logo.png
```

Rebuild the image. Certificates then use the logo. Without it they show the typographic EVE'S ARTS wordmark. The app never generates or guesses a logo.
