# EVE'S ARTS Academy

Internal bilingual (Arabic RTL / English LTR) awareness academy for EVE'S ARTS employees. It has three parts:

- **Employee portal:** programs, lessons, quizzes and certificates.
- **Administration:** roster import and roles.
- **Email Campaign Manager:** queued, per-language, individually addressed email with delivery and bounce tracking.

The architecture decision and its reasoning are in [docs/adr/0001-platform-architecture.md](docs/adr/0001-platform-architecture.md). Operations (email guarantees, webhooks) are in [docs/operations.md](docs/operations.md). Staging and production deployment, HTTPS, backups and restore are in [docs/deployment.md](docs/deployment.md). Quizzes, certificates and reports are explained in [ADR 0003](docs/adr/0003-quizzes-certificates-reports.md).

**Static edition (free, GitHub Pages), live at <https://mohammederror.github.io/EDit/>:** [`site/`](site) is a server-free version of the academy for staff. It has 15 lessons in 5 topics, including device care. A 20-question multiple-choice exam leads to a bilingual certificate with a QR code and a verification page. See [docs/static-site.md](docs/static-site.md) for how to publish it and what its verification proves.

## Stack

Django 5.2 LTS · PostgreSQL 17 · Celery + Redis · django-anymail (any SMTP/ESP) · django-axes · ReportLab + segno (PDF certificates with QR) · Caddy (HTTPS) · Mailpit (development sandbox) · Docker Compose.

## Quick start (development)

```powershell
Copy-Item .env.example .env
docker compose up --build
docker compose exec web python manage.py createsuperuser
```

| Service | URL |
|---|---|
| App | http://localhost:8000 |
| Test mailbox (all emails in test mode) | http://localhost:8025 |

To give an existing account a management role:

```powershell
docker compose exec web python manage.py assign_role someone@example.com academy_admin
```

Roles: `system_admin`, `academy_admin`, `content_editor`, `viewer`.

Load (or update) the program content from `content/`, and publish it to employees:

```powershell
docker compose exec web python manage.py load_content --check
docker compose exec web python manage.py load_content --publish
```

Employees sign in with a single-use email link at `/sign-in/`; management accounts sign in with a password at `/accounts/login/`.

## Routes

| Path | Who | What |
|---|---|---|
| `/` | Employees | Home: next step, programs, progress |
| `/programs/<slug>/quiz/` | Employees | Final quiz |
| `/certificates/` | Employees | My certificates (PDF download) |
| `/verify/<code>/` | Public | Certificate verification (minimal data) |
| `/manage/people/` | Admins | Roster and Excel/CSV import with review |
| `/manage/campaigns/` | Admins | Email campaigns: invitations and reminders |
| `/manage/learning/` | Admins and viewers | Program settings, reports, exports, learner detail |
| `/manage/certificates/` | Admins and viewers | Certificates, revoke, reissue |

## Tests

```powershell
docker compose run --rm web pytest
```

CI (GitHub Actions) runs the tests against PostgreSQL, checks that migrations are up to date, compiles translations, and runs `manage.py check --deploy` with production settings.

## Delivery status

| Phase | Scope | Status |
|---|---|---|
| 1 | Foundation, roles, audit log, bilingual UI, roster plus CSV/Excel import with review, Email Campaign Manager (queue, retries, idempotency, test mode, provider verification, delivery and bounce webhooks, statistics) | Implemented on branch `phase-1/foundation` |
| 2 | Employee sign-in by magic link, programs and lessons, the General Employee Awareness Program content (4 modules, 12 lessons, AR/EN, sourced) | Implemented on branch `phase-2/learning` |
| 3 | Final quiz (4 question types, configurable pass mark and attempts, extra-attempt grants), PDF certificates (bilingual, QR, unique ID), public verification, revocation and reissue with history, private badges, "not completed" reminder campaigns | Implemented |
| 4 | Program reports with department/branch breakdowns, CSV/Excel export, production stack (Caddy HTTPS, Gunicorn, Celery), nightly verified backups and restore script, trusted-proxy client IP | Implemented. Going live needs the items in "Before go-live" below |

## Security notes

- Secrets come only from environment variables or a secret manager. `.env` is git-ignored. Never commit real addresses or keys.
- Test data uses fictitious `example.com` addresses only.
- Production refuses to start with a weak or development `DJANGO_SECRET_KEY`. Production also enables HTTPS-only cookies, HSTS, a strict CSP and login lockout.

## Before go-live (needs the business owner)

The code is complete. These items need company accounts or decisions, so they are deliberately not in the repository:

1. **Server and domain:** a Linux server with Docker and a DNS record for the academy domain. See [docs/deployment.md](docs/deployment.md).
2. **Email provider:** SMTP or SES credentials and a sender domain with SPF/DKIM/DMARC, verified in **Email provider**. Then authorise turning test mode off.
3. **Official logo:** a PNG with a transparent background, set through `BRAND_LOGO_PATH`.
4. **Report contact:** where employees report suspicious emails (`ACADEMY_REPORT_CONTACT_AR/EN`).
5. **Real roster:** the employee Excel file. Import it on the server through the review screen and never commit it.
