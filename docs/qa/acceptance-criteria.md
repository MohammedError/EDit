# Acceptance criteria and test report

Status as of 2026-12-06, branch `redesign/employee-awareness-experience`.

**Where each result comes from:**

- **Dev:** the local Docker stack (Django runserver, Mailpit).
- **Public:** the public Pause instance on this PC.
  - It uses the production image, gunicorn, DEBUG off, and the API-only instance behind a real Cloudflare **Quick
    Tunnel**.
  - Mail goes through the self-hosted **Postal** server, which relays to a local sandbox.
  - The site is the published build at <https://mohammederror.github.io/EDit/preview/>, reached over the internet
    (see [deployment.md](../deployment.md#the-public-pause-instance-quick-tunnel--postal)).

## Final acceptance criteria

| # | Criterion | Dev | Public |
|---|---|---|---|
| 1 | Anyone registers with their own email, confirms it with a code, completes the journey and receives a certificate | ✅ E2E | ✅ Full journey on the public URL. The code arrived through Postal **in the sandbox** |
| 2 | The certificate is issued by the server, unique, with a QR code to public verification | ✅ E2E | ✅ Verify page "valid" through the tunnel |
| 3 | Retrieval from another device, and the emailed link (signed, expiring, tamper-proof) | ✅ E2E (second device, link, tampered link) | ✅ Link email through Postal (sandbox) |
| 4 | Arabic RTL and English LTR, at 1440×900, 768×1024 and 390×844 | ✅ Two critique passes ([visual-critique.md](visual-critique.md)) + axe | ✅ 34 screens × 3 sizes captured on the public URL |
| 5 | Feedback checked on the server; pass mark 4 of 5; unlimited retries | ✅ E2E + unit | ✅ |
| 6 | Email statuses are honest (queued / accepted / delivered / bounced; sandbox labelled) | ✅ `tests/test_outbox.py` | ✅ Every message `delivered` with `sandbox=True` after a signed Postal `MessageSent` webhook |
| 7 | Only the API is public, over HTTPS | — | ✅ Through the tunnel: `/manage/`, `/admin/` and `/webhooks/postal/` return 404. CORS allows only the Pages origin. Nothing listens beyond 127.0.0.1 |
| 8 | **Real email reaches an outside inbox (Gmail/Outlook)** | — | ❌ **Not possible yet.** There is no domain (SPF, DKIM, DMARC) and no PTR. Postal relays only to the local sandbox. See [email.md](../email.md) |
| 9 | Backups restore | ✅ | ✅ The public instance's backup is restore-tested (`./backups/public`) |

## What the browser tests cover (e2e/, Playwright + installed Edge)

`test_acceptance_flow.py` has 18 tests:

- **Reem, Arabic, phone viewport**
  - Registers. A wrong code is rejected first.
  - Names the certificate and goes through the five pauses.
  - Fails the questions (3/5), reviews, retries and passes.
  - Downloads both PDFs.
- **Certificate email:** arrives once, in Reem's language, with the PDF attached.
- **Verification**
  - Forgiving input: lowercase, no dashes, O/0 and I/1 mixups.
  - An invalid format is rejected; an unknown number shows "not found".
- **Sam, English, reduced motion:** the static paused banner appears instead of the sweep.
- **Second device:** Reem is welcomed back, and only once. The retrieval link works; a tampered link is refused. The
  answer to an unknown address is the same as for a known one, so accounts can't be discovered.
- **Failure states and sign-out**
  - An expired session sends the person back to sign in.
  - An unreachable API shows "can't be reached right now", with a countdown and a retry.
  - Signing out ends the session.
- **Admin**
  - Signs in. Sets up the organisation. Imports a roster (fictitious). Sends an invitation, which one invitee
    completes.
  - Exports results.
  - The email log masks addresses and shows no codes.
  - Reissuing a certificate invalidates the old number and validates the new one.
  - A reminder goes only to the invitee who hasn't finished.
  - The audit log records these actions.

`test_accessibility.py` has 5 tests. They run axe-core with the WCAG 2.0, 2.1 and 2.2 A and AA rules, plus best
practice, on:

- every screen and state of the journey: landing, errors, every pause both rushing and done, questions, results,
  certificate, retrieve, invalid link, not found, session expired;
- the verify states;
- the admin pages, including the email log.

**Result: zero findings.**

## Latest results (2026-12-06)

| Check | Result |
|---|---|
| Unit and integration tests (PostgreSQL 17), including 14 for the relay mode | **338 passed** |
| Browser E2E (18) and accessibility (5) against the dev stack | **23 passed** |
| Visual critique of the redesign ("Margin notes") | Three passes, 204 captures each (34 screens, 3 sizes, Arabic and English). Pass 1 found 11 issues and pass 2 another 11; all fixed. Pass 3 confirmed them ([visual-critique.md](visual-critique.md)) |
| Public journey on <https://mohammederror.github.io/EDit/preview/> (Pages → Quick Tunnel → this PC) | The redesign, the copy pass (content `2026.12.4`) and the EVE'S ARTS credit are published: gh-pages `ddb2d24`, with `73c3bf5` before it. The public API was rebuilt with the same tunnel address. `public_check.py --mailbox imap` passed end to end with real email, and every delivered message carries the credit band (see [visual-critique.md](visual-critique.md#creator-credit-2026-12-06)) |
| Docker persistence and restart (public instance) | After the rebuild, `docker restart` of the database, Redis, API, admin, worker, beat and Caddy: the API was healthy again within seconds, the worker reconnected to Redis and answered `celery inspect ping`, and every record count was identical before and after (participations, attempts, certificates, events). Every service runs with `restart: unless-stopped`. The tunnel container was left running, so the public address did not change |
| Public outbox after that run | `verify_code`, `welcome`, `certificate`, `signin_code`, `certificate_link`: each `delivered` with `sandbox=True`, 1 attempt, Postal reference stored |
| Exposure through the tunnel | `/healthz` 200. `/api/v1/`, `/manage/`, `/admin/` and `/webhooks/postal/` return 404. CORS answers `https://mohammederror.github.io` only; another origin gets no CORS header |
| `scripts/public_check.py` against the deployed site (Pages, then the tunnel, then this PC; real browser) | **Passed.** Registration with the emailed code, a wrong code refused first; the five pauses; the server scored 3/5 and then 5/5; both PDFs downloaded and their QR codes decoded to the verify address; that address showed `valid` with the holder's name in a fresh browser; an unknown number was reported not found; the certificate email carried the PDF; a second device signed in with a new code; a third device used the retrieval link. Console clean. Email was read from the sandbox, so this is not proof of external delivery |
| Reachability from outside this PC | check-host.net, 8 locations in 7 countries: HTTP 200 from `/healthz` and from the public certificate endpoint. Cloudflare refuses AI-crawler user agents on `trycloudflare.com` (403); browsers and HTTP clients are served |
| Honest email status (before the relay) | `/api/v1/config` reported `email_delivery: sandbox`; the live start and retrieve screens said that codes don't reach real inboxes yet |
| Real email through the relay (2026-12-06, after the owner ran `email-relay -Public`) | `/api/v1/config` reports `email_delivery: live`, and the public start screen no longer shows the sandbox notice. The owner reports that `public_check.py --mailbox imap` passed. The public outbox records the matching sequence: `verify_code`, `welcome`, `certificate`, `signin_code`, `certificate_link`, then a code to a second external address. All six are `accepted` by `smtp.gmail.com` with `sandbox=False`; none failed or bounced. `email-verify -Public`, run afterwards, sent a code through the relay and read it back over IMAP in 5.3 s |
| Start at sign-in (autostart task) | `academy.cmd autostart -Public` registered the per-user task "Pause public instance": a logon trigger for this user, interactive, limited rights, no time limit, 3 retries 5 minutes apart, and a second start ignored. It was run once by hand. Docker engine ready, Postal's four services running, the tunnel watcher started (one watcher only), and the log was clean. `status -Public` then showed every service healthy, no port beyond 127.0.0.1, `/healthz` 200 through the unchanged tunnel address, and email live. A real reboot wasn't done: it would change the tunnel address, which the watcher republishes |
| Root site | <https://mohammederror.github.io/EDit/> unchanged (previous edition); the rollback commit is recorded by `publish_pages.py` |
| Earlier rehearsal results that still hold | `check --deploy` clean (re-run on the public instance after the rebuild); Cloudflare never caches API responses (`no-store`); a forged client IP is ignored; restore drill identical; automatic restart |

## Still to do

- **Manual checks:**
  - a real iPhone (Safari) and Android phone;
  - a screen-reader pass (VoiceOver, TalkBack, NVDA).
- **A stable API address.** The Quick Tunnel address changes when the tunnel restarts; the `tunnel-sync -Watch`
  watcher republishes it within a minute. A stable address needs a named tunnel on a domain.
