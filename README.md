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
| [docs/design/art-direction.md](docs/design/art-direction.md) | The art direction ("Margin notes"): why the old look was generic, typography, colour, composition, motion |
| [docs/qa/visual-critique.md](docs/qa/visual-critique.md) | Three screenshot critique passes of the redesign, 34 screens × 3 sizes × 2 languages |
| [docs/adr/](docs/adr) | Architecture decisions |
| [docs/academy/](docs/academy) | EVE'S ARTS Academy (course studio at `/studio/`): product study, architecture, change log |
| [docs/design-rationale/](docs/design-rationale) | The Academy's design decisions, generated from its real tokens |

**Public preview:** <https://mohammederror.github.io/EDit/preview/>. The live backend runs on the owner's PC through a
Cloudflare Quick Tunnel. Emails currently land only in a local sandbox (see [docs/email.md](docs/email.md)), so the
preview is not yet ready to share. **Root site:** <https://mohammederror.github.io/EDit/> still serves the previous
edition, protected, with its rollback point.

## Design

The art direction is **"Margin notes"** ([docs/design/art-direction.md](docs/design/art-direction.md)): the product is
set like a printed long-read that the reader marks up with an editor's red pen.

- **The rush is dark, the pause is light:** each situation arrives on a full-bleed ink band with a vermilion fuse
  burning across its top. Pressing Pause turns it to paper. Warning signs get circled in pen, wrong answers are struck
  through, and notes appear in the margin. Each pause ends with its habit set as a pull quote.
- **Type:** Newsreader (Latin) and Markazi Text (Arabic) for display and reading, IBM Plex Sans Arabic for the
  interface in both scripts, and IBM Plex Mono for evidence (addresses, codes, certificate numbers). Arabic is designed
  on its own terms: larger, with more leading and Arabic-Indic chapter numerals, not a mirrored English page. All
  fonts are OFL and self-hosted; the PDF certificate uses the same faces.
- **Colour:** paper `#F3EFE7` and ink `#17150F` do almost all the work. The pen `#C2321A` marks signs, errors and the
  fuse; green `#1F5F3E` appears only for a correct answer and a valid certificate.
- **What it avoids:** gradients, glows, shadows, rounded cards, icon rows, badges, padlocks and shields. Radius is 0
  everywhere except the SMS bubble.
- **Motion:** screens rise in once; a paper wipe when time stops; pen marks drawn in. Under reduced motion all of it
  is instant and a static note says time has stopped.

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
| `/studio/` | Course authors, admin instance only | Write, preview, publish and open courses |
| `/learn/` | Employees, admin instance only | Their courses, lessons, progress and results; sign-in by email link at `/sign-in/` |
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
- **Academy suites without Docker:** `e2e/test_studio.py` and `e2e/test_learner.py` start their own server and database.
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
- **`tunnel-sync -Public -Watch`:** does the same automatically, every minute. **`autostart -Public`** runs it, after
  starting Docker Desktop, at each Windows sign-in.
- **`email-relay -Public`:** switches on real email through an authenticated relay (for example a Gmail account with
  an app password) and proves delivery with a round-trip. **`email-verify -Public`** repeats the proof.

Checking the deployed site end to end:

```powershell
.venv\Scripts\python scripts\public_check.py --mailbox mailpit
```

This runs from this PC through GitHub Pages and the tunnel. With real email on, use `--mailbox imap`. It covers
registration with the emailed code, the pauses, server-side scoring, both PDFs and their QR codes, public
verification, the certificate email, a second-device sign-in and the retrieval link.

Runbook: [docs/deployment.md](docs/deployment.md).

## Readiness

Everything runs end to end for free, and the public journey passes from outside this PC.

- **Email is live** (2026-12-06). This PC has no reverse DNS and no domain, so Gmail and Outlook refuse mail sent from
  it directly (measured, see [docs/email.md](docs/email.md#why-this-pc-cannot-send-to-gmail-or-outlook-by-itself-measured-2026-12-06)).
  Codes and certificates therefore go through an authenticated relay: the owner's dedicated Gmail account with an app
  password, kept only in the git-ignored `.env.public`. `deploy\pc\academy.cmd email-verify -Public` proves it with a
  round-trip at any time.
- **It starts at Windows sign-in.** The "Pause public instance" task does this (`autostart -Public`): it starts
  Docker Desktop, the containers come back on their own, and the watcher republishes the tunnel's new address.
- **Limits:**
  - the site is up only while this PC is on and signed in;
  - the Quick Tunnel has no uptime guarantee;
  - Gmail allows about 500 recipients a day, and the outbox stops at 400.
