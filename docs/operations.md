# Operations

## Environments

| Environment | Purpose | Email |
|---|---|---|
| Development | `docker compose up` on a laptop | Test mode: everything goes to Mailpit (http://localhost:8025) |
| Staging | Same image as production, fictitious data only | Test mode, or a real provider restricted to internal test inboxes |
| Production | Real employees | Real provider, only after verification in **Email provider** |

GitHub Pages cannot run the Django app, because the app needs Python, PostgreSQL, Redis and background workers. The separate static edition in `site/` does run on GitHub Pages; see [static-site.md](static-site.md).

Production runs the same image as development with:

- `gunicorn` as the web server (the image default),
- `celery -A config worker`,
- `celery -A config beat`,
- a managed PostgreSQL and Redis,
- a TLS-terminating reverse proxy.

## Required production environment variables

| Variable | Notes |
|---|---|
| `DJANGO_DEBUG=false` | Never `true` in production |
| `DJANGO_SECRET_KEY` | 50+ random characters, from the secret manager |
| `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `SITE_URL` | The public HTTPS hostname |
| `DATABASE_URL`, `REDIS_URL` | |
| `EMAIL_TEST_MODE=false` | Only when you are ready for real sending |
| `EMAIL_BACKEND` + credentials | SMTP (`EMAIL_HOST`, …) or an Anymail ESP (`ANYMAIL_*`) |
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

Configure the provider to post to:

```
https://<host>/webhooks/email/<esp>/tracking/
```

Use basic-auth credentials from `ANYMAIL_WEBHOOK_SECRET`. `<esp>` is, for example, `amazon_ses`, `mailgun`, `postmark`, `sendgrid` or `brevo` (see the django-anymail documentation for each provider). Plain SMTP has no delivery webhooks, so its messages stay at **Sent**.

## Backups

Nightly verified `pg_dump` backups with retention, and the restore procedure, are described in [deployment.md](deployment.md#backups-and-restore). Run a restore drill on staging before importing real employee data.
