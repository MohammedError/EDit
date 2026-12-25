# Operations

> **Earlier product.** This page describes Pause's environments, kept for reference. The live academy: [docs/academy/19-workers-dev-address.md](academy/19-workers-dev-address.md).

## Environments

| Environment | Purpose | Email |
|---|---|---|
| Development | `docker compose up` on a laptop | Test mode: everything goes to Mailpit (http://localhost:8025) |
| Rehearsal | The production stack on the production PC with fictitious data, API through a temporary Cloudflare quick tunnel | Test mode: everything goes to a local Mailpit |
| Production | The owner's Windows PC (Docker Desktop), API published through a named Cloudflare Tunnel | Microsoft 365 (Graph), only after verification in **Email provider**, and only to the pilot list until the owner authorises everyone |

GitHub Pages cannot run the Django app, because the app needs Python, PostgreSQL, Redis and background workers. The separate static edition in `site/` does run on GitHub Pages; see [static-site.md](static-site.md).

Production runs the same image as development with:

- `gunicorn` for the internet-facing API-only instance and for the local admin console,
- `celery -A config worker` and `celery -A config beat`,
- PostgreSQL 17 and Redis in Docker volumes,
- Cloudflare (via the tunnel) terminating TLS for the API, and Caddy for the local admin.

See [deployment.md](deployment.md).

## Required production environment variables

| Variable | Notes |
|---|---|
| `DJANGO_DEBUG=false` | Never `true` in production |
| `DJANGO_SECRET_KEY` | 50+ random characters, from the secret manager |
| `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `SITE_URL` | The admin console (`localhost`, `https://localhost:8443`) |
| `API_PUBLIC_HOST`, `CLOUDFLARE_TUNNEL_TOKEN` | The tunnel's public hostname for the API, and its token |
| `EMAIL_PILOT_RECIPIENTS`, `EMAIL_ALLOW_ALL_RECIPIENTS` | Pilot allowlist; with an empty list nobody receives real email unless the switch is `true` |
| `DATABASE_URL`, `REDIS_URL` | |
| `EMAIL_TEST_MODE=false` | Only when you are ready for real sending |
| `EMAIL_BACKEND` + credentials | Microsoft 365 Graph (`GRAPH_*`), or SMTP / an Anymail ESP |
| `DEFAULT_FROM_EMAIL` | Sender domain must have SPF/DKIM/DMARC configured |
| `ANYMAIL_WEBHOOK_SECRET` | `user:password` for the delivery/bounce webhook |
| `EMAIL_RATE_LIMIT` | Keep below the provider's per-second quota divided by the number of workers |

## Email sending guarantees

1. **One message per recipient.** Each email has a single `To` address, so recipients never see each other.
2. **No duplicate queueing.** A database constraint allows one message per campaign per employee.
3. **At most once.** A worker *claims* a message before sending. If the worker dies after claiming, the outcome is unknown. After 15 minutes the message is marked **Failed / outcome_unknown** and is **not** resent automatically. An administrator can retry it explicitly after checking.
4. **Temporary errors** (network failures, SMTP 4xx, provider 429/5xx) retry with exponential back-off, up to `EMAIL_MAX_ATTEMPTS`. **Permanent errors** fail immediately and mark the address as rejected.
5. **Daily limit:** `EMAIL_DAILY_LIMIT` caps campaign emails per day, for free provider plans. Messages over the cap stay queued, don't use up an attempt, and go out automatically after midnight (server time zone).
6. **Bounce and complaint webhooks** mark the employee's address as undeliverable, which excludes it from future campaigns. Editing the address clears that status.
7. **Statuses are honest:**
   - **Sent** means the server accepted the message.
   - **Delivered** appears only when the provider reports delivery.
   - Opens are not tracked.

## Delivery webhooks

Not used in the PC deployment: only the API is published through the tunnel, and Microsoft 365 (Graph) has no
delivery webhooks, so messages stay at **Sent** unless they fail. With another provider and a public admin host,
configure the provider to post to:

```
https://<host>/webhooks/email/<esp>/tracking/
```

Use basic-auth credentials from `ANYMAIL_WEBHOOK_SECRET`. `<esp>` is, for example, `amazon_ses`, `mailgun`, `postmark`, `sendgrid` or `brevo` (see the django-anymail documentation for each provider). Plain SMTP has no delivery webhooks, so its messages stay at **Sent**.

## Backups

Nightly verified `pg_dump` backups with retention, and the restore procedure, are described in [deployment.md](deployment.md#backups-and-restore). Run a restore drill on staging before importing real employee data.
