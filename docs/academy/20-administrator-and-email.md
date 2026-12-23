# 20. The Administrator's own sign-in, and the email review

Date: 2026-12-23.

## 1. The Administrator

| Item | How it works now |
|---|---|
| One Administrator | Unchanged. `User.save` refuses a second superuser, and only the superuser may hold an administrator username. |
| Address | The Administrator's own Outlook mailbox (kept out of this repository), set on the existing Administrator. A pending, never-activated public sign-up with the same address (created 22 December 16:41 UTC, no employee record, never signed in) was removed first. Public registration never grants any role. |
| Invitation | `manage.py invite_administrator --email <address>` (run it in the `worker` container, the one with internet access). It sends one link: a 256-bit random token, only its SHA-256 hash stored, valid 24 hours, single use. A newer link revokes the older ones. Opening it changes nothing (mail scanners open links); submitting the form uses it. The page sends `Referrer-Policy: no-referrer` and `Cache-Control: no-store`. |
| Username and password | Chosen by the Administrator on the link's page. The username is 3 to 32 lowercase letters, digits, dots or hyphens, and unique. The password passes Django's validators. No password is generated or emailed. |
| Sign-in page | **https://academy.fanoun.workers.dev/administrator/sign-in/** (username and password). It leads to `/manage/`. |
| Separation | `apps/accounts/backends.py`. On the employee page (`/accounts/login/`) only email sign-in works, and the Administrator is refused there. On the administrator page only the administrator username works. django-axes locks after 5 failures for 15 minutes on both. |
| Recovery | "Forgot your sign in details" on the administrator page: enter the username or the address. The page answers the same either way and is limited to 5 requests an hour per network address. The link lasts 30 minutes, works once, and changes only the password. The employee recovery never serves the Administrator. |
| Security notices | After activation and after any password change, a short notice goes to the Administrator's address. |
| Audit | `admin.invitation_sent`, `admin.activated`, `admin.recovery_sent`, `admin.recovery_unknown`, `admin.password_reset`. Never the token or the password. |

Tests: `tests/test_administrator.py` (13 tests). The full backend suite is 527 tests and passes.

## 2. Why Gmail rejected messages (established from the bounces and the mailbox)

| Evidence | Finding |
|---|---|
| Bounce notices (`mailer-daemon`, read over IMAP) | 9 since 22 December, all from two journey test runs at 08:25 and 08:49 UTC on 23 December. Every one is `Action: failed`, `Status: 5.7.1`, `Diagnostic-Code: smtp; Message rejected`, pointing to support.google.com/mail/answer/69585, which covers messages Gmail blocks as suspicious. They covered activation, welcome, certificate, password reset and password changed. |
| Earlier runs | No bounces: the journeys that linked to the quick tunnel or GitHub Pages addresses, and the first run on the new address. |
| Labels on the "arrived" copies | `\Sent` and `\Inbox`. Gmail files the sender's own copy in Inbox when writing to one of its own `+` aliases. So for self-sent aliases the earlier "arrived in Inbox" checks proved sending, not delivery. The bounces are the reliable signal. |
| The invitation to Outlook, 09:17 UTC | Refused at SMTP submission: `550 5.4.5 Daily user sending limit exceeded`. |
| Volume | Only 59 messages in the previous 24 hours (16, 5 and 17 in the three busiest hours), far under Gmail's published 500 a day |
| Safe Browsing | `academy.fanoun.workers.dev` is not listed |
| Identity | Submitted to `smtp.gmail.com:587` with STARTTLS, authenticated as the Gmail account. The From address is that same account, the envelope sender is the same, and no Reply-To is set. Gmail signs it with DKIM for gmail.com, so SPF, DKIM and DMARC are aligned by construction. They are not the cause. |

**Conclusion.** The test journeys sent bursts of near-identical automated account emails to synthetic `+` aliases of
the sending mailbox, all linking to a subdomain created minutes earlier on `workers.dev`, a platform phishers use
widely. Gmail's filter blocked those as suspicious (5.7.1). Within the hour the account was under a sending
restriction that Gmail reports as the daily limit (5.4.5), although the volume was a tenth of the published limit.
The order of events and the numbers support this. Google does not publish the exact rule, so the link between the
blocks and the restriction is an inference.

**Consequences and what was done.**
- No more test sends to `+` aliases.
- The invitation link that could not be delivered was revoked.
- Until Google lifts the restriction (usually within 24 hours), the Academy cannot send any email: activation,
  recovery, welcome or certificate. Pages keep working.
- An unattended retry task was **not** created: automatic sending was blocked by the session's safety controls. The
  invitation is sent once the restriction lifts, with the same command.
- A personal Gmail account is a fragile sender for an organisation's transactional mail. If restrictions recur, a sender on a
  domain the owner controls (with SPF, DKIM and DMARC) is the durable fix. This was not changed now.

## 3. The email review

All retained emails were rewritten in Arabic and English (each written on its own, not translated), rendered, and
checked at desktop and phone widths (375 px, nothing overflows):
- account confirmation and its resend;
- account already exists;
- password reset and password changed;
- welcome;
- certificate;
- administrator invitation, recovery, activated notice and password changed notice.

The sign-in link email remains only for the earlier portal, which is off.

Changes:
- Each subject and heading states the message's single purpose.
- Plain sentences, no repeated "you asked", and no marketing tone.
- A calmer safety note.
- The welcome names no course and no training subject.
- The fallback link shows the actual address instead of "click here", and wraps on narrow screens.
- Headings are 26 px (23 px on phones).
- The footer says the email was sent automatically.
- No punctuation or diacritics, per the identity rules.
- The preview line is one clean line.

Removed from the interface: the small "أكاديمية فنون حواء" line above the title on every sign-in and account page, and
the "sign in with a link sent to your email" option. While the earlier portal is off, the link pages lead to the
sign-in page.

Not added, by decision: campaigns, broadcasts, announcements, reminders, recipient lists.

## 4. Moving off Gmail to Outlook: what Microsoft allows (2026-12-23)

- **Microsoft Graph with a personal account:** the Entra admin center refuses to register an application for a
  personal account: *"The ability to create applications outside of a directory has been deprecated"*. It offers the
  Microsoft 365 Developer Program or an Azure sign-up, and Azure needs a bank card. Without an app registration there
  is no delegated OAuth for Graph, so this route is closed without payment. The delegated transport was built and
  tested anyway (`apps/core/mail_graph.py` `GraphDelegatedBackend`, `manage.py graph_connect` and `graph_status`,
  token cache encrypted in `outbox.GraphTokenCache`). It works with any account that can register an app.
- **Outlook.com SMTP:** `smtp-mail.outlook.com` advertises `AUTH LOGIN XOAUTH2`, but personal accounts lost password
  and app-password sign-in on 16 September 2024. XOAUTH2 again needs an app registration.
- **Other free relays (Brevo, Mailjet and similar):** they could send as an `outlook.sa` or `outlook.com` address
  (DMARC `p=none`), but the messages would fail alignment and tend to land in spam. Proper authentication needs a
  domain the owner controls.
- **Decision:** keep Gmail. It is free, already verified, and signed for its own domain, so it has the best
  authentication available. Its restriction lifts by itself within 24 hours of 09:17 UTC. To stop the burst that
  caused it, `EMAIL_HOURLY_LIMIT` (12 by default) now caps sending in any clock hour; anything over is retried later.
- **Administrator activation without email:** `manage.py administrator_link` issues the same single-use, 24-hour
  link and writes only the link to standard output. On 23 December it was written to `build/admin-activation-link.txt`
  on the hosting computer (git-ignored, never shown in any conversation or log).
