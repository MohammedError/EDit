# Email deliverability assessment (2026-12-23)

Scope: the Academy's transactional email (confirmation, welcome, password recovery, account notices, the Administrator's
invitation, the certificate notice with its PDF). No production setting was changed for this assessment: Gmail SMTP is
still the configured sender and the rollback baseline. Tests used only the owner's own Outlook test mailbox (an
`outlook.sa` address, Microsoft consumer mail) and the owner's own Gmail mailbox.

Four stages are kept apart throughout: **accepted** (the provider took the message), **delivered** (the recipient's
server took it), **placement** (inbox or junk) and **authentication** (SPF, DKIM, DMARC as the recipient judged them).

## 1. Evidence

### 1.1 Brevo (SMTP relay, Free plan) to Gmail, welcome message in English, 10:55 UTC

- Accepted: `250 2.0.0 OK: queued`. Delivered: Brevo log "Delivered". Placement: **Inbox**.
- `Authentication-Results: mx.google.com; dkim=pass header.i=@<account>.k1.brevosend.com; spf=pass smtp.mailfrom=…@hb.d.sender-sib.com; dmarc=pass (p=REJECT) header.from=brevosend.com`
- `From: "EVE'S ARTS Academy" <<name>@<account>.brevosend.com>`: Brevo **rewrote the From address** to its
  own authenticated domain; `Reply-To` carries the real address.
- Brevo added `List-Unsubscribe`, `List-Unsubscribe-Post` (one click) and `Feedback-ID`; Gmail shows an **Unsubscribe**
  button on the message.
- Every HTML link was **rewritten** to Brevo's click tracker (`*.sendibt2.com`) and an **open-tracking pixel** was added.
  The plain-text part kept the direct Academy link.
- MIME structure intact: `multipart/related` > `multipart/alternative` (text, HTML) + the logo as `image/png` with its
  Content-ID; the logo showed inline.

### 1.2 Brevo to Outlook, welcome message in Arabic, 10:55 UTC

- Accepted: `250`. Brevo log: "Sent", never "Delivered". Placement: **Junk Email**.
- `Authentication-Results: mx.microsoft.com; spf=pass smtp.mailfrom=ha.d.sender-sib.com; dkim=pass header.d=<account>.k1.brevosend.com; dmarc=fail action=none header.from=outlook.sa; compauth=fail reason=001`
- `X-MS-Exchange-Organization-SCL: 5`. Outlook shows the sender as "EVE'S ARTS Academy via <account>.k1.brevosend.com".
- Brevo **did not rewrite** the From address for this recipient, so the visible domain (`outlook.sa`) had no aligned
  SPF or DKIM: DMARC failed and Microsoft's composite authentication failed.
- Arabic rendered right to left with the logo.

### 1.3 Gmail SMTP (current configuration) to Outlook, password message in Arabic, sent earlier the same day

- Placement: **Junk Email**.
- `Authentication-Results: mx.microsoft.com; spf=pass smtp.mailfrom=gmail.com; dkim=pass header.d=gmail.com; dmarc=pass header.from=gmail.com; compauth=pass reason=100`
- `X-MS-Exchange-Organization-SCL: 5`, `X-Microsoft-Antispam-Mailbox-Delivery: … auth:1; dest:J; OFR:SpamFilterAuthJ; RF:JunkEmail`
- **Authentication was perfect and Microsoft still filed it as junk**: the verdict is content or reputation, not
  authentication. Its links pointed at a `trycloudflare.com` quick tunnel (the address in use at the time).

### 1.4 Brevo to Gmail, certificate notice in Arabic with a sample PDF, 11:04 UTC

- Placement: **Inbox**. Gmail: "One attachment · Scanned by Gmail" (the PDF); the logo and course artwork showed inline.
- Right-to-left layout, the facts table, the button and the fallback link rendered correctly; the PDF preview shows the
  Arabic name.

### 1.5 Brevo account (read through the Brevo connector and its web interface)

- Free plan, 300 emails a day, no card. Sender `EVE'S ARTS Academy <the owner's outlook.sa address>` verified by code
  (Brevo warned that free addresses tend to land in spam). No authenticated domain.
- Transactional tracking settings offer only "Anonymous email tracking": **click and open tracking cannot be switched
  off** on this plan (matches developer reports; Brevo publishes no per-message switch).
- Brevo's own guidance: free domains such as gmail.com "cannot be authenticated"; a free sender is "highly likely to be
  rejected by Gmail, Yahoo, and Microsoft"; an unauthenticated sender domain "will be replaced with the brevosend.com
  domain".
- The local router's DNS does not resolve `smtp-relay.brevo.com`; Brevo's alternative name
  `smtp-relay.sendinblue.com` resolves and presents a valid certificate (TLS verified).

### 1.6 Gmail SMTP account

- On 2026-12-23 Gmail answered `550 5.4.5 Daily user sending limit exceeded` after only 59 messages in 24 hours, nine of
  them bouncing (`5.7.1`) to plus-aliases of the sending account during test journeys. Google lifts this within 24 hours.
- Messages show the owner's personal Gmail address as the sender.

## 2. Answers

1. **Alignment without buying a domain.** Only with someone else's domain. Gmail SMTP aligns for `gmail.com` (proven:
   `dmarc=pass`, `compauth=pass` at Microsoft). Brevo aligns only when it rewrites the sender to `brevosend.com`, which
   it did for Gmail and did not do for the Microsoft recipient. For the Academy's own identity, a domain the Academy
   controls is required; a free one (nic.eu.org) exists but approval takes weeks to months and is not guaranteed.
2. **Brevo for Gmail and Outlook.** Not on the Free plan without a domain. Gmail: inbox, aligned. Outlook: DMARC fail,
   junk. With an authenticated domain DMARC would align for both, but forced click tracking, the open pixel and the
   one-click unsubscribe header would remain.
3. **Gmail as production sender.** Technically the most correct of the free options (aligned everywhere, no tracking,
   no unsubscribe header, links untouched), with three limits: the personal address is visible to employees, the 24-hour
   restriction after bursts, and the same Microsoft junk verdict as Brevo.
4. **Other free providers.** None is better without a domain: Elastic Email needs a card; SMTP2GO, Resend, Postmark,
   MailerSend, Mailgun and Mailtrap need a domain; Amazon SES and Azure need a card; Microsoft Graph and Outlook SMTP
   are closed to personal accounts (see 21-free-email-routes.md). With a domain, Resend's free plan (no tracking by
   default) or Cloudflare Email Service would beat Brevo for transactional mail.
5. **Headers.** Correct: one recipient per message, `Auto-Submitted: auto-generated`, UTF-8 subjects and names, a
   unique Message-ID, a plain-text part, inline images by Content-ID, HTTPS links, tokens single use and short lived,
   confirmation by POST (safe against link scanners). Wrong or weak: Brevo's From/visible-domain mismatch for Microsoft
   recipients, its forced `List-Unsubscribe` on account mail, link rewriting through `sendibt2.com`, the open pixel, and
   site links on shared hostnames (`trycloudflare.com` earlier, `workers.dev` now) that spam filters treat warily.
6. **Rendering.** Arabic right to left, branding, logo, course artwork and the PDF work in Gmail; Arabic right to left
   and the logo work in Outlook. The certificate notice was not sent to Outlook (one message per inbox per test).

## 3. What can be fixed, and how

| Issue | Free fix | Needs a domain or payment |
| --- | --- | --- |
| Gmail restriction | Already fixed at the source: no tests to aliases, 30 an hour cap, admin links during outages | |
| Personal address visible | A dedicated free Gmail account for the Academy (owner creates it) | Own domain |
| Brevo DMARC fail at Microsoft | None on Brevo Free without a domain | Own domain authenticated in Brevo |
| Brevo click tracking, pixel, unsubscribe header | None on Free | Brevo Enterprise, or another provider with a domain |
| Microsoft junk placement (both providers) | Recipients mark "Not junk" once; steady low volume builds reputation | Own domain for the site links and the sender gives the strongest signal |
| `workers.dev` link reputation | None | Own domain for the site |

## 4. Recommended architecture

- **Primary: Gmail SMTP** (current configuration, kept as is), because it is the only free route with correct
  authentication for every recipient and no third-party tracking of account links. Paced at 30 an hour.
- **Standby: Brevo SMTP**, used automatically only when Gmail refuses a message (the failover in `email_service.send`,
  which never retries after an ambiguous failure). Accepts its tracking for those rare messages in exchange for
  availability.
- **Last resort: the Administrator's links without email** (Accounts, Issue a confirmation link / password link).
- **Lasting fix: a domain of the Academy's own.** Request a free `eu.org` name now; when approved, put it on Cloudflare
  DNS, serve the site from it and authenticate it with a transactional provider that does not track (Resend Free or
  Cloudflare Email Service). This is the only path to aligned mail from the Academy's own name into Outlook inboxes.

## 5. Implementation and rollback (each step needs the owner's approval)

1. After the Gmail restriction lifts: one controlled message through Gmail to the owner's Outlook mailbox to confirm
   sending works again. Rollback: none needed (no change).
2. Standby route: `EMAIL_FALLBACK_BACKEND` with Brevo's SMTP settings in `.env.academy` (a small change so the
   standby can carry its own host and key), `EMAIL_DAILY_LIMIT=280`, restart web and worker, one forced-failover test.
   Rollback: remove the two lines and restart; Gmail is untouched.
3. Domain: the owner requests the eu.org name (nameservers from Cloudflare). Nothing changes until it is approved.
4. Every step is verified by headers and placement in both test mailboxes, never by acceptance alone.

## 6. Activation (owner's decision, 2026-12-23 11:10 UTC)

The owner chose Brevo as the primary sender and accepted its link tracking and open pixel.

**The fix that made Outlook work.** With the verified free address as `From`, Brevo rewrote the sender for Gmail but not
for Microsoft, so Outlook saw `dmarc=fail` and filed it as junk. Sending from the account's own Brevo identity
(`<name>@<account>.brevosend.com`, the address Brevo itself uses for its rewrite) with `Reply-To` set to the
Academy's Outlook mailbox gives at Microsoft: `dmarc=pass header.from=<account>.brevosend.com; compauth=pass reason=100`,
`SCL: 1`, `dest:I`, which means **Inbox**. Every message now carries `Reply-To` (`email_service.build_message`).

**Production configuration** (`.env.academy`, values not shown): `EMAIL_HOST=smtp-relay.sendinblue.com` (the router's DNS
does not resolve `smtp-relay.brevo.com`), port 587 with STARTTLS, the Brevo SMTP login and key,
`DEFAULT_FROM_EMAIL=<name>@<account>.brevosend.com`, `EMAIL_SENDER_NAME="EVE'S ARTS Academy"`,
`EMAIL_REPLY_TO=<the Academy's Outlook mailbox>`, `EMAIL_DAILY_LIMIT=280` (Brevo Free: 300), `EMAIL_HOURLY_LIMIT=30`.
A `ProviderVerification` row records the proof (inbox placement and headers).

**Live results** (real Academy flows on the public site; accepted = Brevo `250`, delivered = Brevo log "Delivered"):

| Message | Mailbox | Placement | SPF / DKIM / DMARC | Link through `sendibt2.com` |
| --- | --- | --- | --- | --- |
| Address confirmation (ar) | Gmail | Inbox | pass / pass / pass | opened twice like a scanner: still valid; confirmed with a POST through it |
| Welcome (ar) | Gmail | Inbox | pass / pass / pass | |
| Password link (ar) | Gmail | Inbox | pass / pass / pass | opened twice: still valid; new password set through it; opened again: 400 (used) |
| Password changed (ar) | Gmail | Inbox | pass / pass / pass | |
| Certificate with PDF (ar, through the outbox) | Gmail | Inbox | pass / pass / pass | PDF 98 KB, logo and course artwork inline |
| Password link (en), first sender | Outlook | Junk | pass / pass / **fail** | opened: the new password form, nothing submitted |
| Account exists (en), first sender | Outlook | Junk | pass / pass / **fail** | |
| Welcome (en), aligned sender | Outlook | **Inbox** | pass / pass / pass, SCL 1 | |
| Password link and Account exists (en), aligned sender, production flow | Outlook | **Inbox** | aligned | |
| Password link (ar), aligned sender, production flow | Gmail | Inbox | pass / pass / pass | |

Not covered: the confirmation and certificate messages to Outlook (no second Outlook account to test with; the owner's
account there is real) and the Administrator's invitation (its address is still pending the owner's choice). They use
the same sending path as the messages above.

The test account made on the owner's Gmail address was removed with its enrolment, certificate and outbox row.

**Known limits that stay:** Brevo rewrites links and adds an open pixel and a one-click `List-Unsubscribe` (Free plan);
an employee who presses Unsubscribe may stop receiving account mail from Brevo (unblock under Transactional, Blocked or
unsubscribed contacts). The visible sender address is Brevo's, with the Academy's name and the Academy's Reply-To.

**Rollback to Gmail:** `Copy-Item .env.academy.gmail-rollback .env.academy -Force`, then
`docker compose --env-file .env.academy -f deploy/academy/compose.yml up -d --no-deps web worker`. Gmail's own
verification row still exists, so sending resumes at once.
