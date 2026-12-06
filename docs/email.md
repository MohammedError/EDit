# Email: Pause transactional mail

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

## Current delivery mode: local sandbox (honest status)

**No email from this setup reaches Gmail, Outlook or any real inbox today.** Postal is configured to relay every
message to a local Mailpit sandbox (`127.0.0.1:8027` for the public instance). This proves:

- rendering in both languages, the attachment, the outbox, retries and idempotency;
- the SMTP hand-over;
- the signed webhook path end to end.

It does **not** prove external delivery, and nothing in the product claims it does.

Why external delivery is not possible yet, with the free-only constraints (no paid domain, no VPS, no commercial
email provider):

1. **No domain.** Gmail and Outlook now require authenticated mail (Gmail's sender rules from February 2024,
   Outlook's from May 2025, strictest for bulk senders):
   - SPF for the sending IP;
   - a DKIM signature aligned with the From domain;
   - a DMARC record.

   All three are DNS records on a domain you control. `trycloudflare.com` and `github.io` are not ours to add
   records to. Postal's placeholder domain `pause.test` is reserved and cannot be published.
2. **No reverse DNS (PTR) on a static IP.** A home connection has a dynamic, residential IP without a matching
   PTR record, and most ISPs block outbound port 25. Gmail and Outlook reject or spam-folder such mail, even when
   SPF and DKIM pass.
3. **No sending reputation.** A brand-new IP and domain also need gradual warm-up.

## What real delivery needs (one owner decision)

Either one of these paths works with the code as it is. Only configuration changes.

**A. A domain plus an authenticated relay.**
- Point Postal's smart-host at the relay, or point Django straight at its SMTP.
- The relay can be the owner's existing mailbox provider's authenticated SMTP, or a provider the owner explicitly
  chooses.
- Publish the DNS records from `postal.cmd dkim`:

  | Record | Name | Value |
  |---|---|---|
  | SPF (TXT) | `@` | `v=spf1 include:<relay> ~all` |
  | DKIM (TXT) | `postal-<id>._domainkey` | `v=DKIM1; k=rsa; p=…` (the key Postal generated) |
  | DMARC (TXT) | `_dmarc` | `v=DMARC1; p=none; rua=mailto:<owner-chosen address>` (tighten to `quarantine` later) |
  | Return path (CNAME) | `psrp` | the return-path host Postal shows |

- Then set `POSTAL_RELAY_IS_SANDBOX=false`.

**B. Postal sending directly.**
- Needs a domain as above, plus a server with a static IP, a PTR record matching the HELO name, and port 25 open
  outbound. In practice that means a VPS, which these constraints exclude.

Until the owner picks a path, the platform keeps working end to end:
- codes and certificates are issued;
- certificates verify publicly;
- emails land in the local sandbox.

So the public site is **not yet ready to share**: a stranger who signs up would never receive their code.

## Testing

- `tests/test_outbox.py` covers:
  - idempotency, after-commit queueing, retries and backoff, stale release, the daily cap, suppression;
  - signed and tampered webhooks, sandbox labelling, masking, no codes in logs, retention;
  - bilingual rendering.
- The E2E suite reads codes and certificate emails from Mailpit and checks the attachment and links. It labels
  them as sandbox mail, never as delivered.
