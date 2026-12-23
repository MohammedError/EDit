# 18. Post-launch review: what the public access really rests on, and what was strengthened

> **Superseded on 2026-12-23 by [19-workers-dev-address.md](19-workers-dev-address.md):** the Academy's permanent address is `https://academy.fanoun.workers.dev`. The plan for `academy.evesarts.com` below was dropped: the Academy is the owner's own project, and the company domain, GoDaddy and Railway are not used.

Date: 2026-12-22, the night after the launch (doc 17). This review follows the owner's request to treat the first
setup as a proof of concept: audit it, look again for a better zero-cost architecture from first principles, and
strengthen recovery and data protection. Account and DNS steps were deliberately left for last.

## 1. Four different things, kept apart

| What | What it proves | Evidence in this review |
|---|---|---|
| The landing page answers | Only that GitHub Pages serves `academy/` | 9 probes in 7 countries, all 200 with valid HTTPS |
| The Django application answers | The tunnel, Caddy, Django and PostgreSQL all work (`/healthz` runs a database query) | 18 of 18 `/healthz` probes on both tunnels, plus the sign-in, sign-up and static checks on the main tunnel: 63 of 63 |
| A complete employee journey works | Registration through certificate and password reset, with real email | A browser run through the stable link after the changes (section 6) |
| Long-term availability | Only time can show it | `build/logs/availability.csv` now records every minute whether each tunnel, the email links and the entry page answer. A few hours of samples are **not** an uptime figure. |

The stable link and the application are different things. The address of the stable link (GitHub Pages) does not
change, but that page cannot make the Academy available. When the computer, its power, its line or both tunnels are
down, the link opens a page that says the Academy is not answering and keeps retrying.

## 2. Audit of the first implementation

| Question | Finding (how it was established) |
|---|---|
| Which components carry public access | Two `cloudflared` quick tunnels (`tunnel`, `tunnel-b`, added in this review) → Caddy → Django. The watcher (`academy.ps1 watch`, Windows task "EVES ARTS Academy") finds each tunnel's address in its log, checks `/healthz`, writes the email-link address to `build/run/site_url` and publishes `academy/address.json` and the page to the gh-pages branch with `scripts/publish_entry.py`. |
| How the page finds its destination | `entry.js` reads `address.json`, asks each listed address for `/healthz` (allowed across sites by a CORS header on that path only), and opens the first that answers. The addresses also sit in the page itself as a fallback. |
| After a tunnel is recreated | The watcher sees the new address within a minute and republishes. Measured: 61 to 79 seconds (doc 17). While that happens, the page opens the other tunnel. Measured: with the main tunnel just restarted, the stable link opened the sign-up page through the second one (screenshot taken). |
| If publishing to GitHub fails | `publish_entry.py` exits with an error and nothing is half-published (one commit, pushed or not). The watcher logs the failure and tries again every minute. The page keeps its previous list, and with two tunnels at least one listed address usually still answers. |
| If the network drops | Tested by cutting the tunnel's network for 90 seconds. During the cut, public requests returned 530. They answered 200 again 16 to 30 seconds after reconnection, **with the same address**: a quick tunnel keeps its address through network loss. Only a restart of the tunnel process changes it. |
| After a Windows restart with nobody signing in | The Academy stays down. Docker Desktop runs only inside a signed-in session, and automatic sign-in is off on this computer (`AutoAdminLogon=0`, read from the registry). It comes back by itself within a few minutes after someone signs in (the task starts Docker Desktop and the services). |
| Do sessions survive an address change | No. Session and CSRF cookies belong to one host name (no cookie domain is set, by design). After a change, people sign in again. Nothing is lost: progress is saved on the server. |
| SSE or other unsupported tunnel features | None. The code has no server-sent events, WebSockets or streaming responses (searched). |
| Security or policy issues | (a) Cloudflare describes quick tunnels as for testing and development, with no uptime promise. (b) GitHub Pages is not meant to host commercial transactions or to take passwords. The entry page only forwards and collects nothing, but it is still a dependence on GitHub's goodwill. (c) Whoever controls the owner's GitHub account controls where the stable link points. (d) Old email links went stale after an address change. This is fixed: links meant to last now go through the stable page, and secret links never do (section 3). |
| Does the public repository expose anything | The public branches were scanned for internal addresses, server names, real addresses, keys and secret patterns. Only made-up test fixtures were found. **But the two local commits not yet pushed held internal network notes** (internal addresses, server inventory, remote-access software). They were moved to `docs/private/`, which git now ignores. Before any push, the branch must be published without that history (section 7). |

## 3. What was strengthened

| Change | Why | Tested |
|---|---|---|
| A second independent quick tunnel | One tunnel restarting or dropping no longer takes the Academy offline for people using the stable link | Failover with the main tunnel down: the page opened the other tunnel and the right page |
| The entry page asks before it opens | It never sends people to a dead address when another answers. It retries automatically when none answers. It carries a path (`?to=/check/...`) so links that must last can point inside the Academy | Browser tests on the live page |
| The page lists only addresses that answer | A dead address never sits first in the list | Watcher log |
| The email-link address is read live from `build/run/site_url` | Changing it used to restart web and worker. That caused a 30-second outage across **all** routes, found during the failover test. Now nothing restarts. | The web container's start time was unchanged after the address moved |
| The email links move only after two missed checks | A tunnel that restarts is back within a minute. This avoids moving links needlessly. | Watcher log: moved once, at the second miss |
| Links meant to last go through the stable page | A certificate's check link and QR code, the course page in the certificate email, and the welcome now keep working after any address change. Activation, password and sign-in links stay direct and short-lived, so their token never passes through GitHub. | Unit tests, and the live journey (section 6) |
| Asset fingerprints on the page | See section 4 | |
| A minute-by-minute availability log | Honest long-term evidence instead of a few probes | `build/logs/availability.csv` |
| Encrypted copies of the backups, off this computer | The backups lived only on the same disk | Section 5 |
| Watcher fix | It listed services wrongly and called "start" every minute | Log is quiet now |

## 4. A limit found in GitHub Pages

GitHub Pages serves every file with `Cache-Control: max-age=600`, and its CDN **ignores query strings**: a request
with `?t=<random>` was answered from the cache (`X-Cache: HIT`, `Age: 140`). So after a publish, any edge may serve the
previous page, script or address list for up to 10 minutes. One journey run hit an edge still serving the very first
script version, which had no address checks, and was sent to an address that had gone.

What keeps this harmless:
- From now on every script version checks the addresses itself.
- The page names its script and style with a content fingerprint.
- The second tunnel normally survives a restart of the first, so even a 10-minute-old list holds a working address.

The remaining case: when both tunnels change at once (a full restart), the page keeps retrying until its cache
expires. The wait is up to about 10 minutes.

## 5. Backups: an independent, encrypted copy

- **Where:** the Academy's own mailbox (the Gmail account it already sends from), folder "Academy backups". No new
  account, no cost. Each copy is about 0.4 MB, and 30 are kept (older ones go to the trash). That is roughly 13 MB of
  the account's free 15 GB.
- **Confidentiality:** each dump is encrypted on this computer with AES-256-GCM. The dump's name is bound into the
  encryption, so a copy cannot pass for another day's dump. The key is a random 32-byte value in `.env.academy` and in
  `build/backup-key.txt`. It never goes to the mailbox. Google holds only ciphertext. **The owner must keep a copy of
  the key somewhere other than this computer.** Without it no copy can be read.
- **How:** the worker sees the backups folder read-only. Every hour at twenty past, if the newest dump has no copy
  yet, it encrypts the dump and stores it. It then reads the copy back, decrypts it and compares the SHA-256 before
  counting it. Commands: `manage.py offsite_backup` (now), `--list`, `--fetch <name>`.
- **Recovery on any computer:** `python scripts/decrypt_backup.py <copy>.dump.enc --key-file backup-key.txt`, then
  `academy.ps1 restore`.
- **Drill, done:**
  1. A copy was stored and verified.
  2. It was fetched back from the mailbox and decrypted on the host with the standalone script.
  3. It was restored into a throwaway PostgreSQL.
  4. It matched live on users, employees, courses, enrolments, certificates, activity records and the audit log
     (10, 7, 4, 4, 3, 63, 81).
- **Limits:**
  - The copy depends on that Gmail account and its app password. A company Google Workspace mailbox would be better
    and works the same way.
  - Local backups are still kept 14 days.

## 6. Public evidence after the changes

- Independent probes (Globalping): 63 of 63 HTTPS requests answered 200 with a valid certificate, on both tunnels.
  - Probes in Saudi Arabia (three providers), the UAE, Egypt, Germany, Finland, the USA and Japan.
  - The checks covered the landing page, the sign-in page, the sign-up page, a stylesheet and `/healthz`.
- Network loss of 90 seconds: recovered by itself, same address (section 2).
- Full Arabic journey through the stable link after all changes, real email to the owner's own alias:
  - Registration, activation and the welcome. The welcome's link goes through the stable page.
  - A 14-lesson course, the certificate PDF, and the certificate email. Its link goes through the stable page and
    opened the course summary.
  - Password reset.
  - The employee is refused on every admin page.
  - The certificate's lasting check link (`?to=/check/<number>/`) opened the valid-certificate page.
- A bug the journey found and that was fixed:
  - The home page sent signed-out visitors to a sign-in address held in a setting that only refreshed on restart.
  - Once address changes stopped restarting the services, that address went stale.
  - The redirect is now relative, so each tunnel sends visitors to its own sign-in page. A test covers it.

## 7. First principles: can anything beat this without accounts?

An ordinary browser can only reach the Academy at a name that resolves to an address on the public internet, over
HTTPS on port 443. The measurements on this computer:

| Fact | Measurement |
|---|---|
| IPv4 | The carrier shares one address behind CGNAT: the router's WAN address is private (docs/private). Nothing can be opened inbound. |
| IPv6 | The computer has a global STC IPv6 address and outbound IPv6 works. The router blocks inbound IPv6 and has no setting to allow it (docs/private). Even if it allowed it, many visitors' own networks lack IPv6, and HTTPS still needs a name. |
| NAT behaviour | STUN through Google and Cloudflare saw the same public port from three servers: the mapping does not depend on the destination. Hole punching would be possible from this side. |

So **some machine with a public address must relay**, and since the company has no such machine with spare capacity,
it is a third party's. The options and why each stands where it does:

| Approach | Verdict |
|---|---|
| Cloudflare quick tunnel, no account | **In use.** Free, HTTPS, no warning page, keeps its address through network loss. For testing only, with no promise. Two independent ones now reduce the impact of either restarting. |
| localhost.run, serveo, pinggy, tunnelmole free | Weaker. Rotating or time-limited names, shared bandwidth, a stable name only when paid (localhost.run). No gain over the quick tunnel. |
| ngrok free | A dev domain, but browser visits see a warning page first. |
| Tailscale Funnel | Its Personal plan is for non-commercial use. |
| WebRTC peer-to-peer from a page on GitHub Pages | Possible from this side (the NAT mapping is endpoint-independent). It still needs a signalling server, and a relay (TURN) for the many visitors behind strict NAT or networks that block UDP. Every page would also have to run through a service worker on the github.io origin. Too fragile for employees. Rejected. |
| Tor or I2P hidden services | Need a special browser. Not an ordinary-browser site. |
| IPFS or other decentralised storage | Static content only. The Academy is a live application with accounts. |
| A free cloud VM as our own relay (Oracle, Google) | Needs a bank card, and moves part of the service to a provider. Rejected by the owner's rules. |
| Cloudflare named tunnel on the company's domain (free account) | **The strongest zero-cost setup.** Permanent `https://academy.evesarts.com`. No changing addresses, sessions or links. Cloudflare's normal production product. It needs the company's Cloudflare account and the evesarts.com nameserver move. The checker (a DNS comparison script, removed on 2026-12-23) is ready, and the code switches with one setting. |

**Conclusion:** without any account, the current design (two quick tunnels + the stable page + the watcher) is the
strongest that can be built. Its ceiling is set by Cloudflare's testing-only terms and GitHub Pages' 10-minute cache.
With one free account and the company's own domain, the named tunnel removes both, and it costs nothing more.

## 8. Windows start-up and Docker Desktop licence

- **Start without anyone signing in:** not possible with Docker Desktop, which runs inside a user session. Options, all
  needing the owner:
  1. Automatic Windows sign-in for this account, with the screen locking straight after. Simplest.
  2. Replace Docker Desktop with the free Docker Engine inside WSL 2, started at boot by a task that holds the owner's
     password. It also removes the licence question, but it is a larger change and was not made.
- **Licence:** Docker Desktop is free for organisations with **fewer than 250 employees and less than USD 10 million
  in yearly revenue** (both). EVE'S ARTS's size and revenue are not known to me, so eligibility is **not verified**.
  The owner must confirm it. If it does not qualify, option 2 above is the free path.

## 9. Tests: from 549 to 499 to 513

At `9900ee5` the backend suite had **549** tests. The figure 548 in an earlier message was one short. At the launch
commit it had **499**. Comparing the two collected lists by name:

**Removed: 61 tests, all about removed features**

| File | Tests | Why |
|---|---|---|
| `test_campaigns.py` (whole file) | 28 | Campaign audiences, launch and delivery, daily limit, rendering, webhooks, provider checks. The app is gone. The 5 provider checks were later brought back (below). |
| `test_email_pilot.py` (whole file) | 10 | The pilot recipient list was removed |
| `test_library_broadcasts.py`, renamed `test_library.py` | 9 | Broadcast lists, sending, pausing, the sending ring, preview framing, the welcome broadcast wording |
| `test_course_refinement.py` | 4 | Course invitations, reminders, and messages made pointless by them |
| `test_awareness_admin.py` | 3 | Awareness campaign invitations and reminders |
| `test_access_and_i18n.py` | 2 | Campaign launch permissions |
| `test_reports_and_reminders.py` | 2 | Reminder audiences |
| `test_accounts_signup.py`, `test_learning.py`, `test_outbox.py` | 1 each | The pilot list, a campaign link, the pilot gate in the outbox |

**Added at launch: 11**
- Welcome email, once, naming no course (×2).
- Certificate email to its holder alone in their language (×2).
- A revoked certificate is not announced.
- Assigning a course sends nothing.
- The retired addresses answer 404.
- Mail pages belong to training administrators.
- An editor cannot see the roster or the mail settings.
- Activation reaches any address with real sending.
- Real sending waits for a verified server.

Two parametrised file-upload tests appear on both lists only because their generated zip bytes, part of the test ID,
change with the time. They are the same tests.

549 − 61 + 11 = 499.

**Added in this review: 15, now 514**
- The mail server check (6), restored after the comparison showed that its old tests left with the campaigns app
  while the code itself stayed.
- Encrypted backup copies (5).
- Live address and lasting links (3).
- The home page redirect stays on the visitor's address (1).

## 10. Rollback

| Layer | How |
|---|---|
| Application image | `academy-app:before-transactional` (before the email change). Every deploy is preceded by a backup in `backups/academy`. |
| Database | `academy.ps1 restore <backup>`, or a mailbox copy through `scripts/decrypt_backup.py` |
| Second tunnel | `docker compose ... stop tunnel-b` (the watcher and page simply use one) |
| Entry page | `git revert` of the gh-pages commit (`scripts/publish_pages.py --rollback <commit> --push`) |
| Watcher | `academy.ps1 autostart off` |
