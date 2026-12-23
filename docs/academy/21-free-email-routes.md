# Free email routes: what was tested and what the Academy uses (2026-12-23)

The Academy needs individual transactional messages to any employee address, at zero cost, without a purchased domain.

## Checked and ruled out

| Route | Result | Source |
| --- | --- | --- |
| Microsoft Graph from a personal Outlook mailbox | Entra refuses app registration: "The ability to create applications outside of a directory has been deprecated"; a directory needs Azure (bank card) or the M365 Developer Program | tried in the Entra admin center; learn.microsoft.com/graph/auth-register-app-v2 |
| Outlook.com SMTP | advertises `AUTH LOGIN XOAUTH2`; password sign-in is off for personal accounts since 2024-09-16; XOAUTH2 needs the same app registration | probed from the worker; support.microsoft.com sending limits |
| Elastic Email free | sending unlocks only after "Verify with a card" (Stripe authorization); free webmail domains cannot be verified | tried in the owner's account; docs.elasticemail.com verify-your-domain |
| Mailjet | the owner's account was closed in its risk review | owner |
| Brevo, SMTP2GO, Resend, Postmark, MailerSend, Mailgun, Mailtrap | need a domain the sender owns (SPF, DKIM, DMARC); free webmail senders are refused or rewritten | each provider's help centre |
| Amazon SES, Azure Communication Services | need a bank card | provider sign-up |
| Cloudflare Email Service | needs a domain on Cloudflare DNS; without one only verified destination addresses | developers.cloudflare.com/email-service |
| Self-hosted mail server | the PC sits behind STC CGNAT with no inbound port 25, no reverse DNS and no domain | docs/academy/08-hosting-feasibility.md |

## What the Academy uses

1. **Main route: Gmail SMTP** (the Academy's Google account, app password), capped at `EMAIL_HOURLY_LIMIT` (30) messages
   an hour. Gmail restricted the account for up to 24 hours on 2026-12-23 after test bursts.
2. **Second route: Google Apps Script MailApp** (`apps/core/mail_relay.py`, `deploy/academy/mail-relay/Code.gs`). Free,
   sent and signed by Google for the Google account that owns the script (100 recipients a day for a consumer account).
   Used only when the main route refuses in a way that proves nothing was accepted (an SMTP reply code, a refused
   connection, a configuration error). Each request is signed with HMAC-SHA256 and a timestamp; the script drops a
   repeat of the same Message-ID for six hours, so retries never send twice.
3. **No email at all: the Administrator's links.** In the administration pages, Accounts, select one person and choose
   *Issue a confirmation link without email* or *Issue a password link without email*. The page shows the same
   single-use link the email would carry (30 minutes), once, never cached or stored, and the audit log records who
   issued it. Hand it only to that person through a channel you already trust.

## Connecting the second route (once)

1. `powershell -ExecutionPolicy Bypass -File deploy/academy/mail-relay/prepare.ps1` writes `build/mail-relay/Code.gs`
   with the shared key (kept in `.env.academy` as `RELAY_KEY`, never committed).
2. Signed in to the chosen Google account, create a project at script.google.com and paste that file over `Code.gs`.
3. Deploy, New deployment, Web app, Execute as Me, Who has access Anyone, then authorize (the account owner's step).
4. In `.env.academy`: `RELAY_URL=<the web app URL>` and `EMAIL_FALLBACK_BACKEND=apps.core.mail_relay.AppsScriptBackend`,
   restart web and worker, `manage.py relay_status` must print `READY <quota>`.
5. The configuration fingerprint changes, so record a new provider verification after one controlled test message.

## The lasting fix

Every reputable free relay works once the Academy has a domain of its own. A free domain (for example from nic.eu.org,
approval can take weeks) on Cloudflare DNS with SPF, DKIM and DMARC would let a free plan such as Brevo (300 a day) send
from the Academy's own address with full alignment.
