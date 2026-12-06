# EVE'S ARTS Employee Awareness

A short, bilingual (Arabic RTL / English LTR) awareness experience for EVE'S ARTS employees, and the platform that
runs it:

- **Employee experience** (static site, GitHub Pages): sign in with a 6-digit code sent to the work email, five
  short scenes from a working day, five questions with immediate feedback (pass mark 4 of 5, unlimited retries), and
  a PDF certificate in the employee's name with a unique ID and a QR code. Anyone can verify a certificate at
  `/verify/`. The employee can retrieve it again from any device by signing in.
- **Administration** (server): employees, roster import with review, departments and branches, invitation and
  reminder campaigns, results and participants, certificates (revoke, reissue), audit log, roles.
- **Email**: queued, individually addressed, per-language emails (codes, invitations, reminders, certificates) with
  delivery tracking. Microsoft 365 through the Graph API, or any SMTP/ESP. Test mode and a pilot allowlist keep real
  employees from receiving anything until the owner authorises it.

| Document | What it covers |
|---|---|
| [docs/product/product-brief.md](docs/product/product-brief.md), [employee-journey.md](docs/product/employee-journey.md) | What the experience is, screen by screen |
| [docs/deployment.md](docs/deployment.md) | Production on the PC with Cloudflare Tunnel, Microsoft 365, acceptance test, go-live and rollback, backups |
| [docs/security-model.md](docs/security-model.md) | Sign-in, sessions, authorisation, rate limits, data handling |
| [docs/qa/acceptance-criteria.md](docs/qa/acceptance-criteria.md) | Acceptance criteria and the latest test results |
| [docs/operations.md](docs/operations.md) | Email guarantees and webhooks |
| [docs/adr/](docs/adr) | Architecture decisions |

**Live site:** <https://mohammederror.github.io/EDit/> still serves the previous static edition (`site/`, see
[docs/static-site.md](docs/static-site.md)) until the new version goes live. **Review preview** of the new
experience (demo mode, runs in the browser, sends nothing): <https://mohammederror.github.io/EDit/preview/>.

## Stack

Django 5.2 LTS · PostgreSQL 17 · Celery + Redis · django-anymail / Microsoft Graph · django-axes · ReportLab + segno
(PDF certificates with QR) · vanilla JS static frontend (no build tools beyond `scripts/build_web.py`) · Docker Compose
on Docker Desktop · Cloudflare Tunnel (public API) · Caddy (local admin HTTPS) · Mailpit (development) · Playwright +
axe-core (browser and accessibility tests).

## Development

```powershell
Copy-Item .env.example .env
docker compose up -d --build
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py assign_role you@example.com system_admin
python scripts/build_web.py --env dev        # the employee site, served at http://localhost:8090/EDit/
```

| Service | URL |
|---|---|
| Employee site (dev build) | http://localhost:8090/EDit/ |
| API and admin | http://localhost:8000/api/v1/ · http://localhost:8000/manage/ |
| Test mailbox (every email in test mode) | http://localhost:8025 |

Roles: `system_admin`, `campaign_admin`, `content_editor`, `reporting_viewer`.

The awareness content (scenes, questions, sources) lives in `content/awareness/*.json`. It is validated and loaded
by `python manage.py load_awareness` (the production migrate step runs it). `build_web.py` validates the same content
and refuses to publish answers in a live build.

| Build | Command | Where |
|---|---|---|
| Development | `python scripts/build_web.py --env dev` | `build/web/dev`, served by the dev stack |
| Review preview (demo) | `python scripts/build_web.py --env preview` | `/EDit/preview/` via `scripts/publish_pages.py --target preview` |
| Production | `python scripts/build_web.py --env production --api-base https://<api-domain>/api/v1` | `/EDit/` via `scripts/publish_pages.py --target root` |

## Routes

| Path | Who | What |
|---|---|---|
| `/EDit/` (GitHub Pages) | Employees | The experience: `#/name`, `#/email`, `#/code`, `#/scene/1-5`, `#/question/1-5`, `#/result`, `#/done` |
| `/EDit/verify/?id=EA-…` | Public | Certificate verification (name, title, date, issuer only) |
| `/api/v1/` | The site | Sign-in, progress, answers, certificate, verification (bearer token, CORS-restricted) |
| `/accounts/login/` | Admins | Password sign-in with lockout |
| `/manage/` | Admins | Dashboard; employees, import, organisation; campaigns; awareness results, participants, certificates; email provider; audit log |
| `/healthz` | Monitoring | App and database health |

The previous server-rendered employee portal (`/sign-in/`, `/my-progress/`, …) is retired: those addresses redirect
to the static site (`LEGACY_EMPLOYEE_PORTAL=false`).

## Tests

```powershell
docker compose exec web pytest                                   # 280 tests, on PostgreSQL
.venv\Scripts\python -m pip install -r requirements-e2e.txt
.venv\Scripts\python -m pytest -c e2e/pytest.ini e2e             # browser E2E + accessibility, against the running stack
```

The E2E suite drives the installed Edge through the full admin and employee journeys (Arabic on a phone viewport,
English on desktop) and scans every screen with axe-core. It can also target the production rehearsal, which runs
through a real Cloudflare tunnel ([docs/deployment.md](docs/deployment.md#rehearsal)).

## Security

- Secrets live only in `.env.production` on the production PC. `.env*` files are git-ignored. Never commit real
  addresses, rosters, keys, tunnel tokens, backups or certificates.
- Tests and examples use fictitious addresses only (`example.com`, `example.test`).
- Details: [docs/security-model.md](docs/security-model.md).

## Production

Production runs on the owner's Windows PC: GitHub Pages serves the site, Docker Desktop runs the API, database, queue
and backups, and a Cloudflare Tunnel publishes **only the API** over HTTPS without opening any port. The admin
console is reachable only on that PC (`https://localhost:8443/manage/`). Everything is driven by one wrapper:

```powershell
deploy\pc\academy.cmd up        # build, migrate, start (plus the tunnel once its token is set)
deploy\pc\academy.cmd status    # health, exposure, tunnel, email mode, last verified backup
```

Runbook: [docs/deployment.md](docs/deployment.md).

## Before go-live (needs the business owner)

The code, tests, rehearsal through a real tunnel, and runbook are complete, and `.env.production` exists on the PC.
These items need company accounts or decisions ([details](docs/deployment.md#what-the-owner-provides)):

1. A Cloudflare account and a domain on Cloudflare (a new domain costs about US$10–11 a year; needs approval), then the
   tunnel token and API hostname.
2. A Microsoft 365 app registration for the sending mailbox (tenant admin).
3. An authorised test mailbox for the production acceptance test.
4. The company's real reporting contact (`AWARENESS_REPORT_CONTACT_AR/EN`) and, optionally, the official logo.
5. Docker Desktop set to start at sign-in, and the first administrator account.
6. Approval to switch the public site to the new version (reversible), then, separately, to email real employees.
