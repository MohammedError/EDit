# Acceptance criteria and test report

Status as of 2026-12-06, branch `redesign/employee-awareness-experience`.

**Where each result comes from:**

- **Dev:** the local Docker stack (Django runserver, Mailpit).
- **Rehearsal:** the real production stack run on a workstation (production image, gunicorn, DEBUG off, Caddy TLS, production site build, see [deployment.md](../deployment.md#rehearse-the-production-stack-on-a-workstation)).
- **Preview:** the public demo build at <https://mohammederror.github.io/EDit/preview/>.
- **Production:** the real server. This needs the owner's items in [deployment.md](../deployment.md#what-the-owner-provides).

## Final acceptance criteria

| # | Criterion | Dev | Rehearsal | Production |
|---|---|---|---|---|
| 1 | An employee opens the public URL, verifies their email with a code, completes the journey and receives a certificate | ✅ E2E | ✅ E2E | ⏳ needs server, Microsoft 365, test mailbox |
| 2 | The certificate verifies publicly and can be retrieved from another device | ✅ E2E | ✅ E2E | ⏳ |
| 3 | An admin manages employees and campaigns and reviews results | ✅ E2E | ✅ E2E | ⏳ |
| 4 | Arabic and English work on desktop and mobile | ✅ E2E (AR phone, EN desktop) + axe | ✅ | ⏳ (plus a real iPhone check) |
| 5 | Data persists and backups restore | ✅ backup/restore scripts | ✅ drill: volume deleted, restored, identical | ⏳ first drill after go-live |
| 6 | Critical tests pass | ✅ 280 unit/integration on PostgreSQL, 20 browser | ✅ 20 browser | — |
| 7 | HTTPS and public access | — | ✅ Caddy TLS (local CA), HSTS | ⏳ Let's Encrypt on the API host; Pages already HTTPS |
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
| Unit and integration tests (PostgreSQL 17, `docker compose exec web pytest`) | **280 passed** |
| Browser E2E and accessibility against the dev stack | **20 passed** (about 1.5 minutes) |
| Browser E2E and accessibility against the production rehearsal | **20 passed** (about 2 minutes) |
| `manage.py check --deploy` (production settings, in the rehearsal container) | No issues. One check is silenced on purpose: HSTS preload stays off until the owner decides on a domain. |
| Lighthouse on the preview (mobile and desktop) | Performance 100, Accessibility 100, Best Practices 100. SEO is 60 only because the site is intentionally `noindex`. Cumulative Layout Shift is 0 after the fix. |
| Restore drill (rehearsal) | Backup taken, database volume deleted, restored into an empty database: counts identical, certificate verifies. |
| Exposure (rehearsal) | Only Caddy is published, on 127.0.0.1 in the rehearsal. PostgreSQL and Redis are internal only. |
| Headers (rehearsal) | HSTS, CSP, `X-Frame-Options: DENY`, nosniff, COOP and Referrer-Policy are present. The `Server` header is removed. |
| CORS (rehearsal) | The site's origin is allowed. Other origins get no CORS headers. |
| Admin allowlist (rehearsal) | `/manage/`, `/accounts/` and `/system-admin/` return 404 outside the allowed network. `/api/v1/` and `/healthz` still return 200. |

## Still to do by hand

- A real iPhone (Safari) and a real Android phone. The E2E tests emulate a phone in Edge.
- A screen-reader pass with VoiceOver, TalkBack and NVDA, covering the journey and the verify page.
- On production, before inviting anyone:
  - the acceptance test in [deployment.md](../deployment.md#acceptance-test-on-production), with the pilot allowlist
  - a restore drill
  - an uptime monitor on `/healthz`

## Screenshots

Fictitious data only, taken from the E2E run: [screenshots/e2e/](screenshots/e2e/).
