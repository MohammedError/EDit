# 17. Public launch: how the Academy reaches the internet, and the simpler email

> **Superseded on 2026-12-23 by [19-workers-dev-address.md](19-workers-dev-address.md):** the Academy's permanent address is `https://academy.fanoun.workers.dev`. The plan for `academy.evesarts.com` below was dropped: the Academy is the owner's own project, and the company domain, GoDaddy and Railway are not used.

> **Updated by [18-post-launch-review.md](18-post-launch-review.md):** two tunnels instead of one, an entry page that checks before it opens, links that follow the address without restarts, encrypted off-machine backups, and the audit of this design.

Date: 2026-12-22. Starting point: commit `9900ee5` on `redesign/employee-awareness-experience` (clean tree, verified).

## 1. In plain language

The Academy runs on the company computer, in Docker. That computer cannot be reached from the internet directly:
the STC 5G line sits behind the carrier's shared address (CGNAT), and the router blocks incoming IPv6 with no setting
to open it (measured on the router and network; the detailed notes are in docs/private, which stays on the company computer and out of the public repository). So the Academy works the other way round. It **calls out** to Cloudflare and
keeps that connection open, and Cloudflare passes visitors' requests back along it. No port is opened on the
computer or the router.

Employees use one link that does not change:

**https://mohammederror.github.io/EDit/academy/**

That page lives on GitHub Pages. It reads the Academy's current address and opens it within about three seconds.
A program on the computer watches the connection. When its address changes (after a restart), the program updates the
Academy and that page by itself.

This setup is free and needs no new account. It is a **bridge**: Cloudflare offers this kind of connection (a "quick
tunnel") for testing, with no uptime promise. The permanent setup is **https://academy.evesarts.com**, on the
company's own domain through a named Cloudflare tunnel. It is also free, but needs two things only the company can do
(section 7).

```
Employee's browser
   │  https://mohammederror.github.io/EDit/academy/   (never changes; reads address.json)
   ▼
https://<current>.trycloudflare.com   (Cloudflare edge, valid HTTPS certificate)
   │  outbound connection opened by the computer (no port open anywhere)
   ▼
Company computer, Docker project "academy"
   tunnel ─► caddy ─► web (Django) ─► db (PostgreSQL), redis
                                      worker ─► Gmail (account and certificate emails only)
   watcher (Windows sign-in task) ─► keeps the stack running, follows the address, republishes the entry page
```

## 2. What was decided, and why

| Question | Decision | Reason (evidence) |
|---|---|---|
| Can visitors reach the computer directly? | No | The WAN address is private (CGNAT). Inbound IPv6 is blocked. UPnP and DMZ do not help behind CGNAT. Measured (docs/private). |
| Self-hosted relay or VPS | Rejected | It needs a server with a public address. The free tiers (Oracle, Google) need a bank card. The owner refused paid hosting. |
| Tailscale Funnel | Rejected | Its Personal plan is for non-commercial use. |
| ngrok, zrok, Pinggy, localhost.run free tiers | Rejected | Small quotas, a warning page in front of browser visits, or random names. |
| Cloudflare named tunnel on `academy.evesarts.com` | **Chosen as the permanent setup** | Free on every plan. Valid HTTPS. Survives restarts. Uses the company's own domain. It needs the domain's DNS on Cloudflare. Cloudflare's docs list the subdomain-only zone as Enterprise only, so the whole evesarts.com zone moves. Its records are copied exactly, with a checker (section 7). |
| Until then | **Quick tunnel plus a stable entry page on GitHub Pages, kept current by a watcher** | Zero cost and no new account. It was tested by forcing address changes (section 5). GitHub Pages is free for the public repository the company already uses. |
| Where the watcher runs | A Windows task at sign-in | Docker Desktop only runs inside a signed-in session anyway. The watcher uses the computer's existing GitHub sign-in to update the page, so no new secret is stored. |

Sources: Cloudflare quick tunnel limits (testing only, 200 concurrent requests, no server-sent events, address changes):
https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/ ·
Cloudflare subdomain zones (Enterprise only): https://developers.cloudflare.com/dns/zone-setups/subdomain-setup/ ·
Cloudflare zone setups (Free and Pro use the full setup only): https://developers.cloudflare.com/dns/zone-setups/

## 3. The email decision: the Academy is not a mailing platform

These were removed from the product completely: code, pages, permissions, background jobs, settings, tests and tables.
- The campaigns app: invitations, reminders, announcements, scheduling, recipient targeting, the message log, and the
  email-provider tracking webhook.
- The mailings app: the Communication Centre, broadcasts to address lists, the welcome broadcast and course
  announcements.
- Course reminders: the daily reminder job, the "remind before the due date" option on assignments, and the "invite"
  and "due date notice" buttons.
- The pilot recipient list. Nothing is sent to a list any more, so the only email left goes to the one person it concerns.

What remains, each sent to one person only:

| Message | When |
|---|---|
| Activate your account (and a new link if asked) | On sign-up |
| Account already exists | Someone signs up with an address that has an account |
| **Welcome** | Automatically, once, right after the address is confirmed. It introduces the Academy without naming any course. Written in Arabic and English separately, with no punctuation, under the academy identity. |
| Sign-in link | When a person asks for one |
| Choose a new password, and the password changed notice | Account recovery |
| **Certificate** | Automatically when a certificate is issued, with the PDF attached and a link to the course page. It is cancelled if the certificate is revoked before it is sent. |

How the database was changed (migration `outbox.0006`, rehearsed first on a restored copy of the live data):
- The 14 tables of the two retired apps were dropped: 2 broadcasts and their address lists, no campaigns.
- The mail server's verification record was copied into the outbox first, so real sending stayed enabled.
- The apps' migration history, content types and permissions were removed.
- The unused course-invite table was removed (`courses.0010`, no rows), and so were the reminder flags (`courses.0009`).

A backup taken just before the change is `backups/academy/academy-manual-20261222-215609.dump` (76 tables with data).
The daily cap on sent email is 300, below Gmail's limit.

## 4. Engineering assets added

| File | What it does |
|---|---|
| `deploy/academy/academy.ps1 watch` | Every minute: starts Docker Desktop if it is down, and starts any academy service that is not running. It reads the tunnel's address and checks the site answers. If the address changed, it updates the email links (`SITE_URL`) and restarts web and worker. Then it republishes the entry page. `academy.ps1 down` writes `build/academy.paused`, and the watcher then leaves the academy stopped until `up`. |
| `deploy/academy/academy.ps1 autostart` | Registers the Windows task "EVES ARTS Academy" (runs `watch` at every sign-in, restarts it if it stops). It also removed the old "Pause public instance" task, whose stack no longer exists. |
| `scripts/publish_entry.py`, `deploy/academy/entry/` | Builds and pushes the entry page (`/EDit/academy/` on the gh-pages branch only). It accepts only `https://*.trycloudflare.com` or `https://*.evesarts.com`. The page itself has a strict content policy and runs no third-party code. |
| (a DNS comparison script, removed on 2026-12-23) | Compares every record the company relies on (Google Workspace mail, Brevo, DKIM, DMARC, the Railway sites and their checks), as answered by GoDaddy and by Cloudflare, before the nameservers move. With `-After` it confirms the move and the new address. |
| `academy.ps1` named mode | With `CLOUDFLARE_TUNNEL_TOKEN` and `ACADEMY_HOSTNAME` in `.env.academy`, `up` starts the named tunnel. It also adds the hostname to Django's allowed hosts and trusted origins, and the watcher points the entry page at it. |

## 5. Evidence

### Tests run on this computer (local)
- Backend suite: all tests pass after the change (pytest, SQLite).
- Browser suites for the studio, refinement and learner: see the final report for the run of 2026-12-22.
- Migration rehearsal: the newest backup was restored into a throwaway PostgreSQL, and the new migrations ran on it.
  - Retired tables: 0 left.
  - The mail server verification carried over and is still verified.
  - Users, enrolments and roles: intact. The deploy check is clean.
- Restore drill after launch: a new backup was restored into a throwaway database. It matched live on users,
  employees, courses, enrolments, certificates, activity records, the email log and the audit log (10, 7, 4, 4, 3, 63, 11, 81).

### Tests against the real deployment, through the public internet
A real browser (Edge, phone size) went through the stable link. The live mailbox was read inside the mail worker, so
its password never left the container. The test addresses were the owner's own Gmail "+" aliases.

| Step | Arabic | English |
|---|---|---|
| Stable link opens the Academy over HTTPS | 4.2 s | 2.6 s |
| Sign-up, then the activation email | Inbox, 1 s, 1 recipient, no Cc or Bcc, text and HTML, logo inline, no punctuation | Same |
| Confirm the address, then land on the learner home | Yes | Yes |
| Welcome email | Inbox, automatic, once | Inbox, automatic, once |
| Enrol from the library, and every lesson and activity | 11 lessons, 20 activities, complete | 12 lessons, 23 activities, complete |
| Certificate PDF downloaded from the course page | Yes (100 KB, valid PDF) | Yes (92 KB) |
| Certificate email with the PDF attached | Inbox | Inbox |
| Password reset through the emailed link, then sign in with the new password | Yes | Yes |
| The employee opens `/manage/`, `/studio/`, the email log, the system admin | 403, 403, 403, 404 | Same |

### Independent networks (Globalping probes, not this computer's line)
36 of 36 HTTPS requests answered 200, all with a valid certificate. They came from 9 probes in 7 countries: Saudi
Arabia (Riyadh, Jeddah, Thuwal; three providers), the UAE, Egypt, Germany, Finland, the USA and Japan. They covered the
entry page, the sign-in page, the sign-up page and a stylesheet.

| Measure | Saudi Arabia | Elsewhere |
|---|---|---|
| Time to first byte of the sign-in page | 0.20 to 0.68 s | 0.21 to 1.2 s |

### Restarts
- **Tunnel restart (the address changes):** after 61 seconds the watcher had the new address. After 79 seconds the
  entry page was republished, and the stable link opened the new address.
- **Web, worker, caddy and tunnel all stopped at once (like a crash):** the watcher started them again 13 seconds
  later. The new address was published 93 seconds after the stop.
- **Full computer reboot: not tested by me.** It would end this working session. It also needs automatic Windows
  sign-in, which only the owner can set (section 7).

### Resources
The academy containers use about 280 MB of memory in total, against limits of 1.1 GB. The computer had 0.6 GB free
while the tests ran.

## 6. What it depends on, what it costs, what can go wrong

| Dependency | Cost | Can it change? | Effect if it fails |
|---|---|---|---|
| The company computer, its power and the STC line | Electricity and the existing line | Outages, Windows updates, a low battery | The Academy is down until power or the line returns and someone signs in |
| Docker Desktop | Free for organisations under 250 employees **and** under USD 10 million a year | Docker's licence terms | Larger organisations need a paid subscription |
| Cloudflare quick tunnel | Free, no account | Testing only. It can be limited or withdrawn at any time. 200 requests at once. | The site is unreachable until the tunnel reconnects. The permanent named tunnel removes this risk. |
| GitHub Pages (entry page) and the owner's GitHub account | Free (public repository) | GitHub terms. Whoever controls the account controls where the link points. | The stable link stops opening the Academy. The current address still works. |
| Gmail (the owner's account, app password) | Free | About 500 messages a day. The app password can be revoked. | Account and certificate emails stop. The site keeps working. |
| evesarts.com (for the permanent address) | The existing GoDaddy renewal | **Expires 2027-01-04** | Company email and sites stop too |

Known limits of the bridge, and what fixes them:
- After an address change, people who were signed in must sign in again. Their cookies belong to the old address.
- Links in emails sent before an address change point to the old address. Activation and password links expire in 30
  minutes anyway. The certificate email carries the PDF, so the certificate is never lost.
- All of this ends with `academy.evesarts.com`, whose address never changes.
- One computer means no redundancy. **The backups sit on the same computer.** Copying `backups/academy` to another
  place regularly (a company drive or an external disk) is an owner decision that is still open.

## 7. What only the owner can do

1. **Renew evesarts.com at GoDaddy before 2027-01-04.**
2. **Permanent address (about 15 minutes, free):**
   1. Create a free Cloudflare account and add `evesarts.com` (Free plan).
   2. In GoDaddy's DNS page, export the zone file, then import it into Cloudflare (DNS, Records, Import). Set `www`
      and `erp` to "DNS only".
   3. Send me the two Cloudflare nameservers. I then run
      `deploy\academy\check-dns-move.ps1 -Cloudflare <nameserver>`, and every line must say MATCH.
   4. Change the nameservers at GoDaddy to Cloudflare's. This step changes the company's DNS, so it needs your
      explicit approval on the day.
   5. In Cloudflare, go to Zero Trust, then Networks, then Tunnels. Create a tunnel with the public hostname
      `academy.evesarts.com` and the service `http://caddy:80`, then copy the token.
   6. I put the token and the hostname in `.env.academy` and run `academy.ps1 up -SkipBuild`. The watcher then points
      the stable link at the new address, and I confirm with `check-dns-move.ps1 -After`.
3. **Recovery after a power cut:** turn on automatic Windows sign-in for this computer, which needs your password.
   Keep it on mains power. Docker Desktop is set to start at sign-in, and the "EVES ARTS Academy" task does the rest.
4. **Off-computer copies of the backups:** choose where they go.
5. Optional: send from a company mailbox (for example `academy@evesarts.com` in Google Workspace) instead of the
   Gmail account, so the sender matches the company domain.

## 8. Operating it

| Task | Command (PowerShell, in `C:\Projects\EDit`) |
|---|---|
| Status | `powershell -ExecutionPolicy Bypass -File deploy\academy\academy.ps1 status` |
| Watcher log | `build\logs\academy-watch.log` |
| Backup now | `academy.ps1 backup` (daily backups run by themselves, kept 14 days) |
| Restore | `academy.ps1 restore backups\academy\<file>.dump` (backs up the current database first) |
| Deploy a new version | `academy.ps1 backup`, then build `migrate`, then `run --rm --no-deps migrate`, then `up -d --no-deps web worker` (docs/deployment.md) |
| Roll back the code | `docker tag academy-app:before-transactional academy-app:current`, then `up -d --no-deps web worker`. A schema change also needs the matching backup restored. |
| Stop on purpose | `academy.ps1 down` (the watcher then leaves it stopped). Start again with `academy.ps1 up -SkipBuild`. |
