# Pause (تمهّل): a public digital-safety awareness experience

**Pause** (تمهّل) is a short, bilingual digital-safety experience, *Five Pauses* (خمس وقفات), in Arabic RTL and
English LTR, open to anyone. It is independent: it doesn't depend on any company account or infrastructure.

- **The journey (3–5 minutes).**
  - Anyone registers with their own email (Gmail, Outlook, …) and confirms it with a 6-digit code. There's no
    password.
  - Five everyday situations each try to rush the person: an urgent text, a "helpful" caller, a leaked password, a
    look-alike link, and the minute after a mistake. In each one the person presses the pause button and time stops.
    They look closely (spot the signs, choose a response, or order the steps) and leave with one habit.
  - Five questions follow, with immediate feedback checked on the server. The pass mark is 4 of 5 and retries are
    unlimited.
- **Certificates.**
  - The server issues a PDF certificate in Arabic or English, with a unique number (`PA-XXXX-XXXX-XXXX`) and a QR code
    that opens public verification at `/verify/`.
  - It can be retrieved securely from another device by signing in, or through a signed, expiring email link.
- **Email.** Transactional only, in the reader's language, through a self-hosted **Postal** server. Statuses are
  honest: queued, accepted and delivered are never confused, and sandbox mail is labelled as such. See
  [docs/email.md](docs/email.md).
- **Administration** (this PC only): results and participants, certificates (revoke, reissue), the email log
  (addresses masked, never any codes), audit log, roles. The earlier company features (roster import, campaigns)
  remain available.

| Document | What it covers |
|---|---|
| [docs/deployment.md](docs/deployment.md) | The public instance (Quick Tunnel + Postal, `tunnel-sync`), and the company variant: backups, rollback |
| [docs/email.md](docs/email.md) | The outbox, statuses and what each proves, Postal, the sandbox, and what real delivery needs (SPF, DKIM, DMARC, PTR) |
| [docs/security-model.md](docs/security-model.md) | Sign-in, sessions, authorisation, rate limits, data handling |
| [docs/qa/acceptance-criteria.md](docs/qa/acceptance-criteria.md) | Acceptance criteria and the latest test results |
| [docs/qa/visual-critique.md](docs/qa/visual-critique.md) | Two screenshot critique passes, 34 screens × 3 sizes × 2 languages |
| [docs/design/design-direction.md](docs/design/design-direction.md) | The visual direction |
| [docs/adr/](docs/adr) | Architecture decisions |

**Public preview:** <https://mohammederror.github.io/EDit/preview/>. The live backend runs on the owner's PC through a
Cloudflare Quick Tunnel. Emails currently land only in a local sandbox (see [docs/email.md](docs/email.md)), so the
preview is not yet ready to share. **Root site:** <https://mohammederror.github.io/EDit/> still serves the previous
edition, protected, with its rollback point.

## Design

- **Palette:** fog `#EEF1F0`, ink `#0F2F2E`, one accent: saffron `#F5B700` for the pause. Risk `#B42318` and safe
  `#12715B` are used only for verdicts, always with an icon and text.
- **Fonts:** Reem Kufi for display lines and Readex Pro for text, both OFL and self-hosted. The PDF uses IBM Plex.
- **Motion:** one orchestrated moment, a saffron sweep when time stops. Under reduced motion it becomes a static
  banner.
- **What it avoids:** gradients, neon, hackers, padlocks, shields and glass effects.

## Stack

Django 5.2 LTS · PostgreSQL 17 · Celery + Redis · Postal 3.5 (self-hosted mail) · django-axes · ReportLab + segno (PDF
certificates with QR) · vanilla JS static frontend (no build tools beyond `scripts/build_web.py`) · Docker Compose on
Docker Desktop · Cloudflare Quick Tunnel (public API) · Caddy (local admin HTTPS) · Mailpit (development and sandbox) ·
Playwright + axe-core (browser and accessibility tests).

## Development

```powershell
Copy-Item .env.example .env
```

```powershell
docker compose up -d --build
```

```powershell
docker compose exec web python manage.py createsuperuser
```

```powershell
docker compose exec -T web python scripts/build_web.py --env dev
```

The last command builds the site, served at http://localhost:8090/EDit/.

| Service | URL |
|---|---|
| Site (dev build) | http://localhost:8090/EDit/ |
| API and admin | http://localhost:8000/api/v1/ · http://localhost:8000/manage/ |
| Test mailbox | http://localhost:8025 |

The content (scenes, questions, sources) lives in `content/awareness/*.json`. `python manage.py load_awareness`
validates and loads it, and the production migrate step runs that command. `build_web.py` validates the same content.

| Build | Command | Where |
|---|---|---|
| Development | `build_web.py --env dev` | `build/web/dev`, served by the dev stack |
| Public preview | `build_web.py --env preview` (API address read at runtime from `api.json`) | `/EDit/preview/` via `scripts/publish_pages.py --target preview` |

## Routes

| Path | Who | What |
|---|---|---|
| `/EDit/preview/` (GitHub Pages) | Anyone | `#/start`, `#/code`, `#/welcome`, `#/intro`, `#/pause/1-5`, `#/questions`, `#/question/1-5`, `#/result`, `#/certificate`, `#/retrieve`, `#/download/<token>` |
| `/EDit/preview/verify/?id=PA-…` | Anyone | Certificate verification (name, experience, date, issuer only) |
| `/api/v1/` | The site | Registration and sign-in codes, progress, answers, certificate, verification (bearer token, CORS-restricted) |
| `/manage/` | Admins, this PC only | Results, participants, certificates, email log, audit log |
| `/healthz` | Monitoring | App and database health |

## Tests

```powershell
docker compose exec -T web python -m pytest -q -p no:cacheprovider tests
```

```powershell
.venv\Scripts\python -m pytest -c e2e/pytest.ini e2e
```

```powershell
.venv\Scripts\python scripts\capture_screens.py --out build/critique/pass2
```

- **Backend:** the first command runs it on PostgreSQL.
- **Browser E2E and accessibility:** the second command, against the running stack. It drives the installed Edge
  through:
  - the public journey: Arabic on a phone with mistakes and a retry; English with reduced motion; a second device;
  - retrieval links, including tampered and expired ones;
  - an expired session and an unreachable API;
  - the admin journey.

  It scans every screen and state with axe-core.
- **Screenshots:** the third command captures every screen at 3 sizes in both languages.

## Security

- Secrets live only in git-ignored env files on the PC (`.env`, `.env.public`, `deploy/postal/.env`,
  `deploy/postal/config/`). Never commit real addresses, keys, tunnel tokens, backups or certificates.
- Tests and examples use fictitious addresses only (`example.com`, `example.test`).
- Codes are never logged, stored in plain text, returned by the API or shown to administrators.
- Only the API-only instance is reachable through the tunnel. The admin, PostgreSQL, Redis, Postal and Mailpit are
  bound to 127.0.0.1 or internal Docker networks.
- Details: [docs/security-model.md](docs/security-model.md).

## Running the public instance

```powershell
deploy\pc\academy.cmd up -Public
```

```powershell
deploy\pc\academy.cmd tunnel-sync -Public
```

```powershell
deploy\pc\academy.cmd status -Public
```

- **`up -Public`:** builds, migrates and starts the instance, including the Quick Tunnel.
- **`tunnel-sync -Public`:** run after each tunnel restart. It publishes the new address as `preview/api.json`.
- **`status -Public`:** shows health, exposure, the tunnel, the email mode and the last verified backup.

Runbook: [docs/deployment.md](docs/deployment.md).

## Before it is ready to share

Everything runs end to end for free. One thing needs the owner's decision: **a real, authenticated sending path for
email.** Today Postal relays to a local sandbox, so a stranger who signs up would never receive their code. Real
delivery to Gmail and Outlook needs a domain with SPF, DKIM and DMARC, plus a sending IP with matching reverse DNS, or
an authenticated relay the owner chooses. [docs/email.md](docs/email.md#what-real-delivery-needs-one-owner-decision)
lists the exact records and settings.
