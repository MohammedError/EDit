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
