# 19. The permanent address: https://academy.fanoun.workers.dev

Date: 2026-12-23. This replaces the plan in docs 17 and 18 for `academy.evesarts.com`. The owner decided the Academy is
their own project, not the company's, so the company domain, GoDaddy and Railway are never used. The evesarts.com zone
that had been added to the owner's Cloudflare account, and was never active, was removed after a check: the `.com`
registry and public resolvers delegate it to GoDaddy, not Cloudflare. Nothing of the company's was changed.

## 1. How it works, in plain language

The Academy still runs on the company computer in Docker. A small program on Cloudflare (a **Worker** called
`academy`) receives every visit at `https://academy.fanoun.workers.dev`. It passes each visit, through Cloudflare's
**Workers VPC** feature, along a **remotely managed tunnel** that the computer opens outward. Nothing is opened inward
on the computer or the router.

```
Employee's browser
  │  https://academy.fanoun.workers.dev   (HTTPS certificate by Cloudflare, address never changes)
  ▼
Worker "academy" (Cloudflare, free plan)      deploy/academy/worker/index.js
  │  VPC Service binding ACADEMY → service "academy-web" (host "caddy", port 80)
  ▼
Tunnel "academy-vpc" (remotely managed)        container tunnel-vpc, QUIC over outbound UDP 7844
  ▼
caddy:80 → Django (web) → PostgreSQL, Redis; worker → Gmail
```

- **Address:** `fanoun` ("arts" in Arabic) is the account's workers.dev subdomain and `academy` is the Worker's name.
  Neither contains a personal name or the company domain. The address doesn't depend on the computer, the tunnel's
  connection or any deployment.
- **Fallback, still running:** the two quick tunnels and the GitHub Pages entry page
  (`https://mohammederror.github.io/EDit/academy/`). The entry page now lists the permanent address first, so old links
  keep working.

## 2. What is configured, and where

| Piece | Where | Notes |
|---|---|---|
| Worker `academy` | Cloudflare › Workers & Pages | Code in `deploy/academy/worker/index.js`. It forwards method, path, query, headers and body unchanged, keeps the host, and returns responses untouched. When the tunnel is down it shows a bilingual 503 page. |
| Binding `ACADEMY` | Worker › Settings › Bindings | Type VPC Service → `academy-web` |
| VPC service `academy-web` | Cloudflare › Workers VPC › Services | HTTP, host `caddy`, ports 80/443 by default (the Worker uses `http`, so port 80). The tunnel acts as resolver, so `caddy` resolves inside Docker. |
| Tunnel `academy-vpc` | Cloudflare › Tunnels | Remotely managed. No public hostname. The token is in `.env.academy` as `VPC_TUNNEL_TOKEN` (git-ignored, never shown). |
| Container `tunnel-vpc` | `deploy/academy/compose.yml`, profile `vpc` | `cloudflared tunnel --protocol quic run`. Workers VPC requires QUIC. |
| Django | `.env.academy` | `academy.fanoun.workers.dev` is in `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS`. `STABLE_SITE_URL` makes it the address used for email links. |
| Watcher | `academy.ps1 watch` | Starts `tunnel-vpc` with the rest, and keeps email links on the permanent address whenever it answers. When it doesn't, it moves them to a quick tunnel, and moves them back as soon as it answers again. No service restarts for this (`build/run/site_url`). |

## 3. Evidence (2026-12-23, against the live deployment)

| Check | Result |
|---|---|
| Real application through the new address | `/healthz` (queries the database) 200. The sign-in page loads in Arabic. The CSRF cookie is `Secure; HttpOnly; SameSite=Lax`. The strict content security policy, `nosniff` and `Referrer-Policy` are present, and redirects are relative. |
| Visitor IP seen by Django (sign-in and sign-up limits) | The real visitor address (this line's carrier IP), not a Cloudflare address |
| Full Arabic journey (real browser, phone size, real Gmail to the owner's own alias) | Sign-up, activation email, confirmation, automatic welcome, enrolment, 12 lessons and 23 activities, certificate PDF download, certificate email with the PDF (its link opened the course summary at the new address), password reset, sign-in with the new password. Admin pages refused (403, 403, 403, 404). |
| Full English journey | The same on another course (14 lessons and 23 activities), plus the certificate check page "valid" and sign-out (302, then `/learn/` asks to sign in) |
| Every email | Inbox, one recipient, no Cc or Bcc, text and HTML, inline logo, no punctuation |
| Uploads and downloads (author studio, throwaway draft course, removed afterwards) | Image accepted and served (re-encoded by design). PDFs of 1, 3 and 8 MB uploaded with 200 and downloaded byte-identical. |
| Speed of large files | About 1.5 to 2 Mbit/s each way, limited by this computer's 5G line. The test client was the same computer, so each byte crossed it twice. An 8 MB file took 39 s up and 44 s down. Pages and lessons are small. |
| Independent networks (Globalping) | 36 of 36 HTTPS requests answered 200 with a valid certificate, from 9 probes in 7 countries (Saudi Arabia on three providers, the UAE, Egypt, Germany, Finland, the USA and Japan). `/healthz`: 0.4 to 1.0 s total from Saudi Arabia. |
| Tunnel restart | Back by itself after 76 s, same address. Visitors meanwhile saw the bilingual 503 page. |
| Tunnel network cut for 60 s | Back 31 s after reconnection, same address |
| All 11 services stopped at once (database included) | The watcher started everything again. The address answered after 202 s, and email links returned to it automatically. |
| Worker deployments and the subdomain change | The address is the Worker name plus the account subdomain. It stayed `academy.<subdomain>.workers.dev` through two code deployments. |
| Free plan use | 430 of 100,000 Worker requests on the test day: two complete journeys, uploads, probes and minutes of polling during recovery tests |

**Not tested:** a full Windows restart. Docker Desktop starts only after a sign-in, and automatic sign-in is off.
After a sign-in, the sign-in task brings everything back, which is the same path as the "all services stopped" test.

## 4. Cost, terms and what it depends on

| Dependency | Cost now | Terms that matter |
|---|---|---|
| Cloudflare Workers, Free plan | 0 | 100,000 requests a day and 10 ms of CPU per request. The Worker only forwards, so it spends almost no CPU. A page view with its styles, scripts and images is a handful of requests, so 30 employees use a small part of the daily allowance. Above the limit, requests fail with an error for the rest of the day; nothing is billed without a paid plan. |
| Workers VPC | 0 | **In beta.** Cloudflare's docs say it is free for all Workers plans while in beta, and that features may change before general availability. No future price is published. It is **not** guaranteed free forever. If it stops being free or changes, the quick tunnels and the entry page are still there. |
| Cloudflare Tunnel (remotely managed) | 0 | Available on the free plan |
| workers.dev subdomain `fanoun` | 0 | Belongs to the owner's Cloudflare account. Changing it would change the address. |
| The company computer, its power, its STC line, Docker Desktop | As before (doc 18) | Docker Desktop is free only for organisations under 250 employees and USD 10 million revenue |

No paid subscription was started, and no payment method was added.

## 5. Operating it

- **The link to give employees:** `https://academy.fanoun.workers.dev`
- **Status:** `academy.ps1 status`, and `build/logs/academy-watch.log`. `build/logs/availability.csv` records each minute
  whether the main address (first column), the second quick tunnel, the email-link address and the entry page answer.
- **Change the Worker:** Workers & Pages › academy › Edit code. The binding stays in Settings › Bindings. Keep
  `deploy/academy/worker/index.js` identical to what is deployed.
- **New tunnel token** (if it is ever rotated): copy it from Tunnels › academy-vpc and store it with the
  clipboard script described in doc 18. Then run `docker compose ... --profile vpc up -d tunnel-vpc`.
- **Roll back to the earlier setup:** remove `STABLE_SITE_URL` from `.env.academy` and stop `tunnel-vpc`. The watcher
  returns email links and the entry page to the quick tunnels within a minute.
- **Release new code (since 25 December 2026):** `academy.ps1 deploy before-<change>`. It takes a backup, tags the
  running image `academy-app:before-<change>` for rollback, builds, prints the migration plan, migrates, and recreates
  `web` and `worker` only. Read the printed plan: a migration that drops or rewrites data needs its own decision.
- **The watcher (`academy.ps1 watch`, the "EVES ARTS Academy" task at sign-in):**
  - It starts Docker Desktop after a sign-in, and starts only services that are not running, as they were. It never
    runs a migration, never recreates a container and never builds.
  - It keeps email links on an address that answers by writing `build/run/site_url` only. It never rewrites
    `.env.academy` and never restarts a service for this. Links move after three missed checks, and back to the
    permanent address as soon as it answers.
  - It republishes the entry page only when a tunnel address changes, not when a check misses.
  - It stands aside while `build/academy.deploying` exists (written by `deploy` and `restore` until they end) or
    `build/academy.paused` exists (written by `down`, removed by `up`).
  - `academy.ps1 watch -Once -DryRun` says what one round would do and does nothing. `academy.ps1 monitor` runs the
    checks and the availability log only, read only.
  - The safety rules are tested in `tests/test_operations_script.py`.

## 6. Handover checks (2026-12-23)

| Check | Result |
|---|---|
| Final employee journey at `https://academy.fanoun.workers.dev` (Arabic) | Passed. Sign-up, activation, automatic welcome, 11 lessons and 20 activities, certificate PDF and email, check page "valid", password reset, sign-out. Admin pages refused. |
| Test accounts | After a backup (`academy-manual-20261223-005045.dump`), one transaction removed only the accounts named "تجربة الرحلة" or "Journey Test" on the owner's `+journey` aliases: 8 accounts, 7 employee records, 7 certificates, 7 enrolments, 150 attempts, 152 activity records, 85 lesson visits and 7 email log rows. The Administrator and the 5 other accounts are untouched. Audit log entries stay as history. |
| Live Worker code vs `deploy/academy/worker/index.js` | Identical: 1,227 characters, SHA-256 `0afde637e8d3ab5dc45393095c9f77c12b9c8ceafffb6a424dd1024ae1c427fd`. The binding is `ACADEMY` → `academy-web`. |
| Secrets in Git | All 63 commits on every local and public branch were searched for the real values in `.env.academy` and the backup key: none found. No `.env` file, key file, dump or access file was ever committed. The only hits were placeholder development values in an old `.env.example`, which are not used by the live Academy. |

## 7. Keep the backup key off this computer

`build/backup-key.txt` holds the only key that can open the encrypted backup copies in the mailbox. If this computer
is lost, the copies are useless without it. Do this once:

1. On this computer, open the file: press Windows+R, type `notepad C:\Projects\EDit\build\backup-key.txt` and press
   Enter.
2. Copy the whole line that starts with `OFFSITE_BACKUP_KEY=`.
3. Paste it into **one** of these, then close Notepad **without saving changes**:
   - a password manager entry named "EVES ARTS Academy backup key" (Bitwarden, 1Password, the phone's password
     manager), or
   - a sheet of paper, written carefully and kept locked away from the computer, or
   - a USB stick kept somewhere other than the computer (copy the whole file to it).
4. Never put it in the Gmail account that holds the copies, a chat, an email, a screenshot or an unencrypted cloud
   folder. Key and copies in the same place would make the encryption pointless.
5. To prove it works, a copy can be restored on any computer with
   `python scripts/decrypt_backup.py <copy>.dump.enc --key-file <file with the key line>` (doc 18, section 5).

## 8. Windows restarts: the limitation and the safest unattended recovery

**Limitation.** Docker Desktop runs only inside a signed-in Windows session, and automatic sign-in is off on this
computer. After a restart (Windows Update, power loss, crash), the Academy stays down until someone signs in.
Meanwhile visitors see the Worker's bilingual "not answering" page, and no data is lost. After a sign-in, the
"EVES ARTS Academy" task starts Docker Desktop and every service. Tested equivalent: all services stopped, back in
202 s.

**Safest unattended option (owner, about 10 minutes, needs the Windows password):**

1. Turn on automatic sign-in with Microsoft's own **Sysinternals Autologon** (download it only from
   learn.microsoft.com/sysinternals). It stores the password encrypted as a Windows LSA secret, not in plain text.
   Enter the user name and password, then press Enable.
2. Lock the screen straight after that automatic sign-in, so the desktop is never left open. Add a Task Scheduler task:
   trigger "At log on" for this user, action `rundll32.exe user32.dll,LockWorkStation`. The Academy keeps running
   behind the lock screen.
3. Keep BitLocker (Device Encryption) on, so a stolen laptop does not expose the stored sign-in.
4. Keep the laptop on mains power. The battery covers short power cuts, but a laptop that shuts down fully needs
   someone to press the power button.
5. Set Windows Update active hours to working hours, so updates restart it outside them.

Not chosen: running the Docker engine as a Windows service without Docker Desktop. It also needs the password stored
for a boot task, and it is a larger change to a working setup.
