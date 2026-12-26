# EVES ARTS Academy

An internal academy for non-technical employees, built in Django. Course authors write courses in the Studio
(`/studio/`) and employees take them at `/learn/`, in Arabic or English. A course is drafted, reviewed, and published
as a version that never changes.

The live academy is served from the owner's PC through a Cloudflare Worker and tunnel:
<https://academy.fanoun.workers.dev>. How that works, what it depends on and how to operate it:
[docs/academy/19-workers-dev-address.md](docs/academy/19-workers-dev-address.md).

## What it does

- **Welcome before sign-in** (`/`): what the academy is, how to join, and the library. It shows only public facts:
  no employee information before sign-in.
- **Accounts:** anyone signs up at `/sign-up/` with an address they own and confirms it with a 6-digit code. A new
  account is an ordinary employee account. There is exactly one Administrator.
- **Courses:** modules, lessons and blocks, with questions that explain each answer. A learner who ends one question
  short of the pass mark gets a second try after three days ([retakes](docs/academy/production/retakes.md)).
  Certificates come as a PDF with a public check page.
- **Personal journey** (`/learn/journey/`): dated milestones from the learner's own records only.
- **Presence:** how many colleagues are learning, never who, and nothing below 3.
- **Portraits:** only from an export the Administrator provides, with a consent manifest, an exact email match and an
  approval before anything is shown (`manage.py prepare_portraits`). The original is kept unchanged.
- **Email:** transactional only (account codes, welcome, certificate).

## Rules that do not bend

The full list is in [CLAUDE.md](CLAUDE.md). In short: text that employees see has no punctuation, symbols, emoji or
tashkeel; no invented content; no AI features inside the product; no video block; the live site, its database and
Docker change only with the owner's approval; no secret is ever committed.

## Courses

- Source of truth: `docs/academy/programs/<name>.py`, written with the helpers in `docs/academy/programs/build.py`.
- Check a course: `python docs/academy/programs/lint.py <name>` (exit 1 means an error to fix).
- Build it as a draft into the local database, then review and publish it in the Studio. How courses are produced,
  reviewed and accepted: [docs/academy/production/](docs/academy/production/README.md).

## Running and testing

Local server (SQLite, console email, placeholder secret key):

```powershell
.\scripts\dev-local.ps1
```

Tests:

```powershell
$env:DJANGO_SECRET_KEY = "dev-local-test-key"; $env:DATABASE_URL = "sqlite:///:memory:"; $env:DJANGO_DEBUG = "true"; .venv\Scripts\python -m pytest tests -q
```

GitHub Actions (`.github/workflows/ci.yml`) runs the same suite against PostgreSQL 17 on every push to
phase-1/foundation and every pull request, with the migrations check, the course lint and the production deployment
check.

Browser suites (Playwright driving the installed Microsoft Edge; they start their own server and database, so the
live stack is never touched): the Studio, the learner's journey, the refinements and compatibility (keyboard alone, an
emulated touch phone, 320 pixel reflow, Windows high contrast), in Arabic and English, with accessibility scans at
four sizes. `$env:E2E_CHANNEL = "chrome"` runs them in the installed Google Chrome instead. Each run ends with a
`browser:` line naming the browser and its exact version.

```powershell
.venv\Scripts\python -m pytest -c e2e/pytest.ini e2e/test_studio.py e2e/test_learner.py e2e/test_refinement.py e2e/test_compatibility.py
```

## Operating the live academy

- **Status, backup, restore, watcher:** `deploy\academy\academy.ps1` (`status`, `backup`, `restore`, `watch`).
- **Deploy:** back up, tag the running image for rollback, build `migrate`, run it, then recreate `web` and `worker`
  only (`deploy/academy/compose.yml`).
- **Encrypted copies of the backups, fallback tunnels and the entry page:**
  [docs/academy/18-post-launch-review.md](docs/academy/18-post-launch-review.md).

## Documents

| Document | What it covers |
|---|---|
| [docs/academy/19-workers-dev-address.md](docs/academy/19-workers-dev-address.md) | The live setup and how to operate it |
| [docs/academy/production/](docs/academy/production/README.md) | How courses are produced, reviewed, accepted and published |
| [docs/academy/experience/decisions.md](docs/academy/experience/decisions.md) | The welcome, journey, presence and portrait decisions |
| [docs/academy/visual/](docs/academy/visual/README.md) | The motion system and its validation |
| [docs/academy/CHANGELOG.md](docs/academy/CHANGELOG.md) | Changes over time |
| [docs/academy/cleanup-2026-12-24.md](docs/academy/cleanup-2026-12-24.md) | What the final cleanup removed and what it kept |

## The earlier product

This repository began as **Pause** (تمهّل), a public digital-safety experience, followed by an earlier employee portal
with its own certificates. Their pages, API, static editions (`site/`, `web/`) and content were removed on 26 December
2026. What stays is their database schema: `apps/awareness`, `apps/learning` and `apps/certificates` keep only their
models and migrations, so their tables (empty in production) and the outbox's links to the awareness tables stay. Old
`/verify/` certificate links lead to the certificate check at `/check/`. The Pause deploy files (`deploy/pc`,
`deploy/postal`, `deploy/preview`, `deploy/public`, `deploy/rehearsal`, `docker-compose.prod.yml`) and its documents
([deployment](docs/deployment.md), [email](docs/email.md), [operations](docs/operations.md),
[static site](docs/static-site.md), [hosting](docs/hosting.md)) are kept for reference only and describe code that is
no longer here.
