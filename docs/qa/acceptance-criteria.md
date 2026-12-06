# Acceptance criteria and test report

Status as of 2026-12-06, branch `redesign/employee-awareness-experience`.

**Where each result comes from:**

- **Dev:** the local Docker stack (Django runserver, Mailpit).
- **Rehearsal:** the production stack on the production PC with fictitious data. It uses the production image, gunicorn, DEBUG off, and the API-only instance published through a **real Cloudflare (quick) tunnel**. The admin runs behind Caddy on 127.0.0.1, and the production site build is served locally (see [deployment.md](../deployment.md#rehearsal)).
- **Preview:** the public demo build at <https://mohammederror.github.io/EDit/preview/>.
- **Production:** the same PC with the named tunnel. This needs the owner's items in [deployment.md](../deployment.md#what-the-owner-provides).

## Final acceptance criteria

| # | Criterion | Dev | Rehearsal | Production |
|---|---|---|---|---|
| 1 | An employee opens the public URL, verifies their email with a code, completes the journey and receives a certificate | ✅ E2E | ✅ E2E through the tunnel | ⏳ needs the Cloudflare domain and tunnel token, Microsoft 365, test mailbox |
| 2 | The certificate verifies publicly and can be retrieved from another device | ✅ E2E | ✅ E2E | ⏳ |
| 3 | An admin manages employees and campaigns and reviews results | ✅ E2E | ✅ E2E | ⏳ |
| 4 | Arabic and English work on desktop and mobile | ✅ E2E (AR phone, EN desktop) + axe | ✅ | ⏳ (plus a real iPhone check) |
| 5 | Data persists and backups restore | ✅ backup/restore scripts | ✅ nightly restore test; drill through the wrapper: data deleted, restored, identical | ✅ first backup passed its restore test (2026-12-06); drill before go-live |
| 6 | Critical tests pass | ✅ 286 unit/integration on PostgreSQL, 20 browser | ✅ 20 browser | — |
| 7 | HTTPS and only the API is public | — | ✅ Cloudflare HTTPS + HSTS on the API; every other path 404; nothing listens beyond 127.0.0.1 | ⏳ named tunnel hostname; Pages already HTTPS |
| 8 | Real email delivered to an authorised test mailbox | — (test mode only) | — (test mode only) | ⏳ needs Microsoft 365 app registration |

## What the browser tests cover (e2e/, Playwright + installed Edge)

`test_acceptance_flow.py` runs these 15 steps in order:

- **Admin setup (5 steps)**
  1. The admin signs in. A wrong password is rejected first.
  2. The admin adds a department and a branch.
  3. The admin imports a CSV roster through the review screen.
  4. The admin edits an employee.
  5. The admin creates an invitation, sends a test to their own inbox, then launches it by confirming the count (3). All three employees receive it.
- **Employee in Arabic on a phone viewport (one step)**
  - Opens the emailed invitation link.
  - The page is RTL and never scrolls sideways.
  - Signs in. A wrong code is rejected first.
  - Goes through the five scenes.
  - Answers with no option selected and sees the error.
  - Scores 3/5, follows a review link, then retries and passes.
  - Sees the certificate preview and downloads the PDF in both languages.
- **Certificate and second device (3 steps)**
  1. The certificate email arrives once, in the employee's language, with the PDF attached.
  2. The public verify page shows "valid" for a lowercase ID and "not found" for an unknown ID.
  3. The holder signs in on another device and sees the same certificate. The resend cooldown message appears first, and the PDF downloads in English.
- **Employee in English on desktop (one step)**
  - Opens the invitation link, signs in, completes the journey and passes first time.
- **Sign-out (one step)**
  - Signing out ends the session. The token is cleared, the certificate screen can no longer be opened, and `/manage/` sends an employee to the admin login.
- **Admin review (4 steps)**
  1. The admin reviews results and exports them to CSV.
  2. The admin opens the participant detail.
  3. The admin reissues the certificate with a corrected name. The new certificate is emailed. The old ID shows "revoked" with a link to its replacement, and the new ID shows "valid".
  4. The admin sends a reminder campaign. The launch screen counts 1 recipient, and only the employee who hasn't finished receives it.
- **Audit log (one step)**
  - The audit log records the admin's actions.

`test_accessibility.py` runs axe-core with the WCAG 2.0/2.1/2.2 A and AA rules plus best practice. It covers:

- **Journey screens:** every screen, including the error states (empty name, invalid email, wrong code, no option chosen, wrong-answer feedback, retry result, certificate). English is tested on desktop and Arabic on a phone.
- **Verify page:** empty, error, valid and not found, in both languages.
- **Admin:** 12 admin pages.

**Result: zero findings of any severity.**

## Latest results

| Check | Result |
|---|---|
| Unit and integration tests (PostgreSQL 17, `docker compose exec web pytest`) | **286 passed** |
| Browser E2E and accessibility against the dev stack | **20 passed** (about 1.5 minutes) |
| Browser E2E and accessibility against the production rehearsal, API through a real Cloudflare tunnel | **20 passed** |
| `manage.py check --deploy` (`academy.cmd check`: the API and the admin, production settings) | No issues. Silenced on purpose: HSTS preload on the API (a domain-wide commitment for the company's IT), and HSTS on the localhost-only admin. |
| Lighthouse on the preview (mobile and desktop) | Performance 100, Accessibility 100, Best Practices 100. SEO is 60 only because the site is intentionally `noindex`. Cumulative Layout Shift is 0 after the fix. |
| Backups (rehearsal and production) | Every dump is restored into a scratch database and compared: tables 45/45, migrations 44/44. A catch-up backup runs at start when the last one is over 25 hours old. |
| Restore drill (rehearsal, `academy.cmd restore`) | Backup taken, audit rows deleted, restored: all counts identical to before the deletion; a certificate verifies through the tunnel. |
| Exposure (rehearsal and production) | Windows listens only on 127.0.0.1 (admin, local site, Mailpit). PostgreSQL, Redis and the app are internal. Through the tunnel, `/manage/`, `/accounts/login/`, `/admin/`, `/static/…`, webhooks and old portal pages all return 404; only `/healthz` and `/api/v1/…` answer. |
| Cloudflare caching | Every API response is `cf-cache-status: DYNAMIC` with `Cache-Control: no-store`, including the personal certificate PDF and `.png` preview on repeat requests. |
| Client IP through the tunnel | A client-supplied `CF-Connecting-IP` is rejected by Cloudflare (error 1000). A forged `X-Forwarded-For` is ignored: the rate-limit key used the real address. |
| Automatic restart | After the API and worker processes stopped, both came back (restart count 1); the tunnel kept serving `/healthz`. |
| Headers (API through the tunnel) | HSTS, CSP, `X-Frame-Options: DENY`, nosniff, COOP and Referrer-Policy are present. |
| CORS (through the tunnel) | The site's origin is allowed. Other origins get no CORS headers. |

## Still to do by hand

- A real iPhone (Safari) and a real Android phone. The E2E tests emulate a phone in Edge.
- A screen-reader pass with VoiceOver, TalkBack and NVDA, covering the journey and the verify page.
- On production, before inviting anyone:
  - the acceptance test in [deployment.md](../deployment.md#acceptance-test-on-production), with the pilot allowlist
  - a restore drill
  - an uptime monitor on `https://<API_PUBLIC_HOST>/healthz`

## Screenshots

Fictitious data only, taken from the E2E run: [screenshots/e2e/](screenshots/e2e/).
