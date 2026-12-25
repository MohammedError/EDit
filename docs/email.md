# Email: Pause transactional mail

> **Earlier product.** This page describes Pause's email, kept for reference. The live academy sends transactional mail only, through Brevo, with 6-digit codes for accounts ([docs/academy/23-codes-instead-of-links.md](academy/23-codes-instead-of-links.md)).

Pause sends a handful of transactional emails, each in the reader's language (Arabic RTL or English LTR), as
plain text plus HTML:

- **Confirm your email (code):** first sign-up. The 6-digit code expires after 5 minutes.
- **Sign-in code:** a returning person, for example on another device.
- **Welcome:** sent once, after the address is confirmed.
- **Certificate issued:** only after the backend has really issued it. The PDF is attached and the email carries
  the verification link.
- **Certificate reissued:** after an administrator corrects the name. The old number stops verifying.
- **Certificate download link:** "get my certificate again". The link is single-purpose, signed and expires
  (24 h by default).

Nothing is sent in bulk. There are no newsletters and no tracking pixels.

## How a message travels

```
API request ──> outbox row (queued) ──commit──> Celery worker ──SMTP──> Postal ──> recipient's mail server
                                                                          │
                       Django  <──signed webhook (MessageSent / Delayed / Held / Bounced / DeliveryFailed)──┘
```

- **The outbox** (`apps/outbox`) holds one row per email: kind, language, recipient, status, attempts, and
  timestamps for queued, accepted and delivered.
  - It never stores the body. Content is rendered at send time from the database, and a sign-in code is
    re-derived from its nonce, so no code, token or certificate sits in the table, in Redis or in a log.
  - The administrators' email log (`/manage/email-log/`) masks addresses and never shows codes.
- **Idempotency:** each row has a unique key, such as `certificate:<id>`, `code:<id>` or `welcome:<person>`, so a retry or a
  double click never sends twice. The worker is queued only after the database transaction commits.
- **Retries:** a temporary failure (connection refused, 4xx) goes back to `queued` with exponential backoff, up to
  `OUTBOX_MAX_ATTEMPTS` (6). A permanent failure is `failed`. `release_stale` re-queues a row stuck in `sending`
  after a worker crash.
- **Limits:**
  - Per address: 5 codes an hour, at least 60 s apart, 5 wrong tries per code.
  - Per IP: generous ceilings, because a whole office can share one IP.
  - New registrations per IP per day: over the limit the API answers exactly as usual but sends nothing, so the
    limit cannot be used to discover accounts.
  - A global daily cap, `OUTBOX_DAILY_LIMIT` (2000).
- **Suppression:** a bounce (`MessageBounced`) or a permanent delivery failure (`MessageDeliveryFailed`) reported by Postal suppresses the address. Later emails to it are
  `blocked` with the reason recorded.
- **Retention:**
  - Delivery records are deleted after `OUTBOX_RETENTION_DAYS` (90).
  - Sign-ups that were never confirmed are deleted after 7 days.

## Statuses: what each one proves

| Status | Meaning | What it does **not** prove |
|---|---|---|
| `queued` | Waiting for a worker (also between retries). | Anything was sent. |
| `sending` | A worker is handing it to the mail server. | |
| `accepted` | The mail server (Postal) accepted it over SMTP. | That it left this PC, or reached anyone. |
| `delivered` | Postal reports that the **recipient's** server accepted it (signed `MessageSent` webhook). | That it reached the inbox rather than spam. |
| `delayed` | Postal is retrying delivery to the recipient's server. | |
| `bounced` / `failed` | Rejected after acceptance, or failed permanently before or during hand-over. | |
| `blocked` | Deliberately not sent: test mode, pilot allowlist, daily cap or suppressed address. | |
| `cancelled` | No longer needed, for example a code replaced by a newer one. | |

**Sandbox flag.** While Postal relays to the local sandbox (below), a `delivered` event is stored with
`sandbox=True` and shown as **"Delivered to test mailbox"**. It is never shown as delivered to a person.

## The self-hosted Postal server

Postal 3.5 runs on this PC as its own compose project (`deploy/postal`, project `pause-postal`). Its parts:

- the Postal web UI (127.0.0.1:5000 only)
- the SMTP server, reachable only on the private Docker network `pause-mail`
- a worker
- MariaDB

The public Pause instance joins `pause-mail`: its worker sends over SMTP, and Postal's webhooks reach the admin
instance as `http://django-web:8000/webhooks/postal/`. That route is not served by the API-only instance behind
the tunnel, and it is exempt from the HTTPS redirect only on the internal network. Webhooks are verified with
Postal's RSA-SHA256 signature (`POSTAL_WEBHOOK_PUBLIC_KEY`). Unsigned or tampered requests get a 403.

```powershell
deploy\postal\postal.cmd init
```

```powershell
deploy\postal\postal.cmd provision
```

```powershell
deploy\postal\postal.cmd status
```

```powershell
deploy\postal\postal.cmd dkim
```

- `init`: run once. Creates the network, secrets and config, and initialises Postal's database.
- `provision`: creates the organisation, mail server, sending domain, SMTP credential and webhook, then writes
  `deploy/postal/config/app.env`.
- `status`: shows health and the relay mode.
- `dkim`: prints the DNS records a real domain would need.

Secrets live in `deploy/postal/.env` and `deploy/postal/config/`. Both are git-ignored and never committed.

## Why this PC cannot send to Gmail or Outlook by itself (measured 2026-12-06)

| Check | Result |
|---|---|
| Outbound TCP 25 to `gmail-smtp-in.l.google.com` | Open: Google's MX answered `220 mx.google.com ESMTP` |
| Reverse DNS (PTR) of the public IPv4 address | **None** |
| Reverse DNS (PTR) of the IPv6 address Google saw | **None** |
| Spamhaus ZEN / PBL for the public IPv4 address | **Listed** (`127.0.0.11`: the ISP's own policy listing for consumer ranges) |
| Barracuda reputation list | **Listed** (`127.0.0.2`) |
| A domain whose DNS we control | **None** (no paid domain; `trycloudflare.com` and `github.io` are not ours) |
| Outbound 587 / 465 to `smtp.gmail.com`, 993 to `imap.gmail.com`, 587 to `mail.gmx.net` | Open |

- **Gmail** requires every sending IP to have a PTR record whose forward DNS points back to it. Without one, it
  rejects mail with `550-5.7.25`.
- **Microsoft (Outlook.com, Hotmail, Microsoft 365) and most other large receivers** refuse connections from
  Spamhaus PBL ranges.

The PBL entry and the missing PTR belong to the ISP, not to us. No software running on this PC changes them, so
Postal, Mailcow, Stalwart or any other mail server here would be rejected the same way, however well SPF, DKIM and
DMARC are configured.

### Every free route we evaluated

| Approach | Free? | Real delivery to Gmail and Outlook from this PC? | What it needs | Verdict |
|---|---|---|---|---|
| Self-hosted MTA sending directly (Postal, already deployed; Mailcow, Stalwart, docker-mailserver) | Yes | **No.** The IP has no PTR and is on Spamhaus PBL | A static IP with PTR from the ISP, plus a domain | Kept as the sandbox and for a future static IP |
| The same MTA, plus a free domain (eu.org, or a free subdomain with MX/TXT) for SPF, DKIM and DMARC | Yes | **No.** Authentication doesn't override a PBL listing or a missing PTR | Registration, which takes weeks for eu.org | Doesn't solve the IP problem |
| Asking the ISP for a PTR and a PBL exclusion | Sometimes | Yes, once both are done | A business line or static-IP product. Consumer lines usually can't get one | Owner's call with the ISP |
| Free VPS (Oracle Always Free) as an outbound relay | Yes | Possibly. Port 25 is blocked for new accounts until a request is approved | An account, card verification, and a VPS the owner said not to use | Excluded by the owner |
| Cloudflare Email Routing and Email Service | Routing is free | **No** for sending to any address. Free routing only forwards inbound mail; arbitrary-recipient sending (public beta, April 2026) needs the Workers Paid plan | A domain on Cloudflare | Paid; excluded |
| Outlook.com or Hotmail account over SMTP | Yes | **No.** Microsoft removed basic-auth SMTP for personal accounts in September 2024, and app passwords don't restore it. Only OAuth2 works | OAuth app registration | Not usable with a simple relay |
| Free tiers of transactional services (Brevo, Mailjet, SMTP2GO, Resend) | Free tier | Yes | An account, usually a verified domain. These are the commercial providers the owner ruled out using without approval | Not used without approval |
| **Authenticated relay through a free mailbox the owner controls (Gmail app password; GMX; Zoho where SMTP is included)** | **Yes** | **Yes.** The provider sends from its own reputable, authenticated servers. Bounces come back to that mailbox and are read over IMAP | One dedicated account and its app password, entered once by the owner | **Live since 2026-12-06** (`academy.cmd email-relay -Public`) |

**What the relay does.** Mail is submitted with a username and app password to the mailbox provider's own SMTP
server, for example Gmail (`smtp.gmail.com:587`, free, about 500 recipients a day). The provider then sends it from
its own servers, which have PTR, SPF, DKIM and DMARC alignment for its own domain. It's the only free route that
works from this connection without the ISP. Creating that account needs a person:
- a CAPTCHA;
- phone verification;
- the owner's acceptance of the provider's terms.

That's why it's the one remaining owner step.

Sources:
- [Google, email sender guidelines FAQ](https://support.google.com/mail/answer/14229414)
- [Spamhaus, a survival guide for the small mail server](https://submit.spamhaus.org/resources/a-survival-guide-for-the-small-mail-server/)
- [Microsoft, Outlook.com basic authentication](https://support.microsoft.com/en-us/office/f4202ebf-89c6-4a8a-bec3-3d60cf7deaef)
- [Cloudflare, Email Sending public beta](https://developers.cloudflare.com/changelog/post/2026-04-16-email-sending-public-beta/)

## Delivery modes

| Mode | Set by | What happens to a code email | Shown on the site |
|---|---|---|---|
| **Sandbox** (current) | `POSTAL_RELAY_IS_SANDBOX=true` | Postal relays it to the local Mailpit (`127.0.0.1:8027`). Nobody outside this PC receives it | Start and retrieve screens say email is still being set up, and that codes don't reach real inboxes yet |
| **Relay** (real email) | `academy.cmd email-relay -Public` | The worker submits it to the relay over SMTP with STARTTLS; the provider delivers it | No notice |
| Off | A real provider that hasn't been verified | Recorded as `blocked`; nothing is sent | Notice, as for sandbox |

The site learns the mode from `GET /api/v1/config` (`email_delivery`: `live`, `sandbox` or `off`). It never claims to
send a code that cannot arrive.

## Switching on real email (one command, one credential)

```powershell
deploy\pc\academy.cmd email-relay -Public
```

Before running it, you need a sending account with an app password. For Gmail:
- turn on 2-Step Verification;
- create an app password at <https://myaccount.google.com/apppasswords>.

Recipients see this account as the sender, so a dedicated account is best.

The command then:

1. **Asks for the account and the app password.** The password input is hidden; it never appears on screen, in
   logs or in Git.
2. **Writes the relay settings to `.env.public`,** which is git-ignored. The previous version is kept as
   `.env.public.before-relay-<time>`. The settings:
   - `EMAIL_HOST`, port 587 with STARTTLS;
   - `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD`;
   - `DEFAULT_FROM_EMAIL=Pause <account>`;
   - `EMAIL_RELAY_IMAP_HOST`;
   - `OUTBOX_DAILY_LIMIT=400`, which stays under Gmail's daily limit.
3. **Restarts the app services.** The tunnel and its address are untouched.
4. **Proves delivery** with `manage.py verify_mail_relay`:
   - it sends a one-time code through the relay to the relay mailbox;
   - it reads the code back over IMAP;
   - only if the code arrives does it record the provider as verified. Until then the outbox sends nothing.

Then run the full public journey with real email:

```powershell
.venv\Scripts\python scripts\public_check.py --mailbox imap
```

The checker:
- registers a plus-address of the relay account (`name+pause-<random>@gmail.com`), so each run is a new user whose
  mail lands in a mailbox the checker can read;
- reads the real code from it, completes the journey and checks both PDFs;
- decodes each QR code and opens it in a fresh browser;
- checks the certificate email attachment, a second-device sign-in and the retrieval link.

To go back to the sandbox, restore the `.env.public.before-relay-…` copy and run `academy.cmd up -Public`.

### Statuses in relay mode

- **`accepted`** means the relay's submission server took the message for delivery. It is the strongest status a
  relay can report, and the outbox never upgrades it to `delivered` on its own.
- **`bounced` / `delayed`:**
  - A recipient's server that refuses the message sends a bounce (RFC 3464) back to the relay mailbox.
  - Every 5 minutes, the beat task `poll_relay_bounces` reads unread bounces there over IMAP, using the same account
    and app password.
  - It matches each one to its outbox row by Message-ID or the `X-Pause-Ref` header, and records it.
  - After a permanent failure it marks the row `bounced` and suppresses the address.
  - Notifications that aren't about Pause messages are left unread and untouched.
- **Admin email log:** says "Real email goes through the authenticated relay …", and explains that *accepted is not
  proof of delivery*.

Gmail keeps a copy of every sent message in the account's Sent folder. That is another reason to use a dedicated
account.

## With a domain later (optional)

With a domain of your own, publish SPF, DKIM and DMARC for it. Then either:
- keep the relay and send from an address on that domain (most providers support this); or
- point Postal at a relay that accepts its mail.

These are the records `postal.cmd dkim` prints:

| Record | Name | Value |
|---|---|---|
| SPF (TXT) | `@` | `v=spf1 include:<relay> ~all` |
| DKIM (TXT) | `postal-<id>._domainkey` | `v=DKIM1; k=rsa; p=…` (the key Postal generated) |
| DMARC (TXT) | `_dmarc` | `v=DMARC1; p=none; rua=mailto:<owner-chosen address>` (tighten to `quarantine` later) |
| Return path (CNAME) | `psrp` | the return-path host Postal shows |

Postal sending directly from this PC still needs a PTR on a static IP: in practice a VPS, which is excluded here.

## Testing

- `tests/test_outbox.py` covers:
  - idempotency, after-commit queueing, retries and backoff, stale release, the daily cap, suppression;
  - signed and tampered webhooks, sandbox labelling, masking, no codes in logs, retention;
  - bilingual rendering.
- The E2E suite reads codes and certificate emails from Mailpit and checks the attachment and links. It labels
  them as sandbox mail, never as delivered.
- `tests/test_outbox_relay.py` covers relay mode:
  - bounces parsed from Gmail-style notifications, matched by Message-ID or `X-Pause-Ref`, applied once, and
    suppressing the address; delay notices; foreign notifications left unread;
  - the round-trip, which verifies only when the code comes back;
  - the `email_delivery` mode the site is told.
- `scripts/public_check.py` runs the deployed journey: `--mailbox mailpit` for the sandbox, `--mailbox imap` for real
  email.
