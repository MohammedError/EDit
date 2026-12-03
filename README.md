# EVE'S ARTS Academy

Internal bilingual (Arabic RTL / English LTR) awareness academy for EVE'S ARTS employees. It has three parts:

- **Employee portal:** programs, lessons, quizzes and certificates (phase 2–3).
- **Administration:** roster import and roles.
- **Email Campaign Manager:** queued, per-language, individually addressed email with delivery and bounce tracking.

The architecture decision and its reasoning are in [docs/adr/0001-platform-architecture.md](docs/adr/0001-platform-architecture.md). Running and deploying the app is covered in [docs/operations.md](docs/operations.md).

## Stack

Django 5.2 LTS · PostgreSQL 17 · Celery + Redis · django-anymail (any SMTP/ESP) · django-axes · Mailpit (development sandbox) · Docker Compose.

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
| 3 | Quizzes, certificates (PDF, QR code, public verification, revocation), progress and badges, "not completed" reminders | Planned |
| 4 | Reports and exports, backups and restore drills, staging and production deployment | Planned |

## Security notes

- Secrets come only from environment variables or a secret manager. `.env` is git-ignored. Never commit real addresses or keys.
- Test data uses fictitious `example.com` addresses only.
- Production refuses to start with a weak or development `DJANGO_SECRET_KEY`. Production also enables HTTPS-only cookies, HSTS, a strict CSP and login lockout.
