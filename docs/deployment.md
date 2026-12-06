# Deployment: GitHub Pages + the production PC + Cloudflare Tunnel

## How it fits together

```
 Employees' browsers                                        Admin, on the production PC only
        │                                                            │
        ▼                                                            ▼
 GitHub Pages  https://mohammederror.github.io/EDit/          https://localhost:8443/manage/
 (static site: journey + /verify/)                                   │
        │ fetch() with a bearer token                                │
        ▼                                                            │
 Cloudflare edge  https://<API_PUBLIC_HOST>   (HTTPS, DDoS protection)│
        │ outbound tunnel opened by cloudflared (no inbound port)    │
 ┌──────┼─────────────── Docker Desktop on the Windows PC ───────────┼───────────┐
 │      ▼                                                            ▼           │
 │  cloudflared ──► api (gunicorn, API only: /api/v1, /healthz)   caddy ──► web  │
 │  └─ "edge" network: cloudflared + api, nothing else ─┘        (admin console) │
 │                                                                               │
 │  worker + beat (Celery: emails, scheduled campaigns)    migrate (once a start) │
 │  db (PostgreSQL 17)   redis   backup (nightly, restore-tested → C:\…\backups) │
 └───────────────────────────────────────────────────────────────────────────────┘
        │
        ▼
 Microsoft 365 (Graph API) ──► sign-in codes, invitations, reminders, certificate emails
```

[`docker-compose.prod.yml`](../docker-compose.prod.yml) runs these services. Start and stop them only with the wrapper,
[`deploy\pc\academy.cmd`](../deploy/pc/academy.ps1). It adds the env file, the tunnel and the protected volumes.

| Service | Role |
|---|---|
| `cloudflared` | Named Cloudflare Tunnel. Opens an outbound connection to Cloudflare, so no port is opened on the PC or the router. It shares a network with `api` only. Starts once `CLOUDFLARE_TUNNEL_TOKEN` is set. |
| `api` | Django with the API-only URL configuration (`config.urls_api`). It serves `/api/v1/` and `/healthz` only: no admin, no sign-in pages, no static files. It has no mail credentials (it queues email; the worker sends it). |
| `web` + `caddy` | The admin console and management pages, at `https://localhost:8443` on this PC only. Caddy issues the certificate from its own local authority. |
| `worker`, `beat` | Celery: the email queue and scheduled campaigns. |
| `migrate` | On every start: applies migrations and loads the validated awareness content, then exits. Nothing else starts if it fails. |
| `db`, `redis` | PostgreSQL 17 and Redis. Never published. |
| `backup` | Nightly `pg_dump`. Each dump is verified by restoring it into a scratch database. The files go to `.\backups` on the Windows disk. |

Every service restarts automatically (`restart: unless-stopped`): after a crash, and whenever Docker Desktop starts.

The employee site has no server of its own: GitHub Pages serves it, and it calls the API through the tunnel. The
certificate QR code points at the verify page (`CERTIFICATE_VERIFY_BASE_URL`), which asks the API for the record.

## What the internet can reach

| Address | Reachable from the internet | How it is enforced |
|---|---|---|
| `https://<API_PUBLIC_HOST>/api/v1/…`, `/healthz` | **Yes**, through Cloudflare | The tunnel's only route goes to `api:8001`. |
| Anything else on the API host (`/manage/`, `/accounts/`, `/admin/`, `/static/…`, old portal pages) | No: JSON 404 | `config.urls_api`. WhiteNoise and the old-portal redirects are off in that instance. |
| Admin console | No, this PC only | Published on `127.0.0.1:8443` only. `cloudflared` is not on the admin's network, so even a wrong route in the Cloudflare dashboard cannot reach it. |
| PostgreSQL, Redis, gunicorn, Celery | No | Never published. Internal Docker networks. |

Checked on 2026-12-06 through a real Cloudflare tunnel ([Rehearsal](#rehearsal)):

- **Windows listening ports:** only the 127.0.0.1 ports above.
- **API traffic:** never cached by Cloudflare (`cf-cache-status: DYNAMIC`, `Cache-Control: no-store`). This includes the personal certificate PDF and its `.png` preview, which were checked on repeat requests.
- **Client IP:** cannot be forged. Cloudflare rejects a client-supplied `CF-Connecting-IP` (error 1000). A forged `X-Forwarded-For` is ignored: rate limits used the real address.

## What the owner provides

These items need the company's accounts, money or authorisation. Everything else is ready on this PC.

| # | Item | Why | Notes |
|---|---|---|---|
| 1 | **A Cloudflare account** (free plan) | Hosts the tunnel and the API's HTTPS address | Created with a company email. |
| 2 | **A domain on Cloudflare** | A stable named tunnel needs a hostname on a domain whose DNS Cloudflare manages | [Cloudflare Tunnel needs a domain](#cloudflare-tunnel-needs-a-domain). Free if the company already has one on Cloudflare; otherwise about US$10–11 a year for a new `.com`, which needs cost approval. |
| 3 | **The tunnel token and hostname** | Connects this PC to that hostname | [Steps](#connect-the-named-tunnel), about 5 minutes in the Cloudflare dashboard. |
| 4 | **Microsoft 365 app registration** for the sending mailbox | Sends codes and certificates without a mailbox password | [Steps](#email-microsoft-365-through-graph). Needs a tenant admin. |
| 5 | **An authorised test mailbox** | Acceptance test before anyone else can receive email | Goes into `EMAIL_PILOT_RECIPIENTS`. |
| 6 | **Company reporting contact** | Shown to employees in the scenes | `AWARENESS_REPORT_CONTACT_AR/EN`, optional `AWARENESS_REPORT_CHANNEL`. |
| 7 | **The first administrator** | Only the owner types the password | `deploy\pc\academy.cmd admin` |
| 8 | **Keep the PC available** | The API runs on it | [Keep it running](#keep-it-running). Includes turning on Docker Desktop's start at sign-in. |
| 9 | **Go-live approval**, then separately **approval to email employees** | Switches the public site; later, real invitations | [Go-live](#go-live-and-rollback). Both are reversible or controlled. |

Decide one more thing before real certificates are issued: **the long-term verify address**. Every certificate's QR
code contains it, so it must keep working for years. The default is the GitHub Pages address.

## Cloudflare Tunnel needs a domain

**A stable, named tunnel needs a Cloudflare account and a domain whose DNS is on Cloudflare.**

- The public hostname you route through the tunnel is a DNS record in that domain's Cloudflare zone ([Cloudflare: DNS records for tunnels](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/routing-to-tunnel/dns/), [Tunnels FAQ](https://developers.cloudflare.com/cloudflare-one/faq/cloudflare-tunnels-faq/)).
- **Quick tunnels need no account or domain, but they are not for production.** The `*.trycloudflare.com` address is random and changes on every restart. Cloudflare gives no uptime guarantee and caps them at 200 concurrent requests ([Quick Tunnels](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)). The site's API address is fixed at build time, so a changing URL would break it. Quick tunnels are used only for the [rehearsal](#rehearsal).
- **Keeping the company's DNS where it is (CNAME "partial" setup) is not available on the free plan.** It requires Cloudflare Business or Enterprise ([CNAME setup](https://developers.cloudflare.com/dns/zone-setups/partial-setup/)).

Choose one:

| Option | Cost | Who | Notes |
|---|---|---|---|
| **A. A new dedicated domain** bought through Cloudflare Registrar | Registry price with no markup: about US$10–11 a year for `.com` (third-party listings for 2026; the exact price is shown at checkout) | Owner, with cost approval | Simplest and isolated from company DNS. Employees never type it; only the site's code calls it. |
| **B. The company's existing domain**, if its DNS is already on Cloudflare (or IT agrees to move its nameservers there) | Free | Company IT | Moving nameservers affects every company DNS record, including Microsoft 365 mail records. That decision belongs to IT. |

Use a **first-level** subdomain, for example `awareness-api.example.com`. Cloudflare's free certificate covers
`*.example.com`, not `a.b.example.com`.

## First start on the PC

Done on 2026-12-06:

- `.env.production` was created with generated secrets.
- The stack was built, migrated and started without the tunnel.
- The first backup passed its restore test.
- `check --deploy` was clean.
- The stack was then stopped again.

From PowerShell in the project folder (`C:\Projects\EDit`):

```powershell
deploy\pc\academy.cmd init      # only if .env.production does not exist yet
deploy\pc\academy.cmd up        # build, migrate, start (the tunnel starts once its token is set)
deploy\pc\academy.cmd status    # services, exposure, tunnel, email mode, last verified backup
deploy\pc\academy.cmd admin     # create the first administrator (you type the password)
```

Admins sign in at `https://localhost:8443/accounts/login/` on this PC. The browser warns about the certificate
until Caddy's local authority is trusted (optional, [below](#trust-the-admin-certificate-optional)). Other roles:
`campaign_admin`, `content_editor`, `reporting_viewer`; add people and roles from the admin.

`.env.production` holds every secret. It is git-ignored: keep it only on this PC, and never commit or email it.

## Connect the named tunnel

1. In the Cloudflare dashboard, open **Zero Trust → Networks → Tunnels → Create a tunnel**. Choose **Cloudflared**
   and name it, for example, `eves-arts-awareness`.
2. On the install page, choose **Docker** and copy only the token, which is the long value after `--token`. Do not run
   the command shown there.
3. Add a **public hostname**:
   - subdomain `awareness-api` (or the name you chose) and your domain
   - path empty
   - service type **HTTP**, URL `api:8001`

   Add no other hostnames or catch-all routes.
4. In `.env.production` set:
   ```
   API_PUBLIC_HOST=awareness-api.example.com
   CLOUDFLARE_TUNNEL_TOKEN=<token>
   ```
5. Run `deploy\pc\academy.cmd up`, then `status`. It should report registered tunnel connections and
   `https://<API_PUBLIC_HOST>/healthz -> 200`.

In Cloudflare, leave caching as it is: the API marks every response `no-store`. Don't put Bot Fight Mode, "I'm
Under Attack" or other browser challenges on the API hostname, because the site's background requests cannot solve
them. "Always Use HTTPS" may be on.

## Keep it running

The API is only up while the PC and Docker Desktop are running.

| Setting | State on 2026-12-06 | Recommended |
|---|---|---|
| Docker Desktop → Settings → General → **Start Docker Desktop when you sign in** | Off | **On**. The containers then come back by themselves. |
| Windows power plan | Sleep and hibernate: never. Lid close: do nothing. | Keep it like this and keep the laptop plugged in. |
| Windows Update | Default | Set **active hours** to working hours. After an update restart, someone must sign in: Docker Desktop is a per-user app and does not run before sign-in. |
| Network | Wi-Fi | Fine: the tunnel reconnects after drops. Wired is better if available. |

When the PC is off, the site still opens (GitHub Pages), but sign-in, progress and certificate verification fail
until it is back. Queued emails are sent then. The backup service catches up within an hour of starting if the
nightly run was missed.

### Trust the admin certificate (optional)

Caddy's local authority signs the admin's certificate. To stop the browser warning on this PC only, export the
authority and add it to the current user's trusted roots. Windows asks you to confirm.

```powershell
deploy\pc\academy.cmd compose cp caddy:/data/caddy/pki/authorities/local/root.crt .\caddy-local-root.crt
Import-Certificate -FilePath .\caddy-local-root.crt -CertStoreLocation Cert:\CurrentUser\Root
```

## Email: Microsoft 365 through Graph

Exchange Online is retiring Basic authentication for SMTP AUTH, so the platform sends through the Graph API with an
app registration (OAuth client credentials). No mailbox password is stored anywhere.

1. **Sending mailbox:** use a shared mailbox such as `awareness@company.com` (no licence needed for a shared mailbox).
2. **Register the app** (Microsoft Entra admin center → App registrations → New registration). Name it, for example,
   "EVE'S ARTS Awareness". Note the **Application (client) ID** and the **Directory (tenant) ID**.
3. **Create a client secret** (Certificates & secrets). Copy the **value** straight into `.env.production` on the
   PC. Note its expiry date: secrets last at most 24 months, so put a renewal reminder in the calendar.
4. **Allow it to send as that one mailbox only.** Recommended: Exchange Online *RBAC for Applications*, scoped to
   the mailbox, and **no** tenant-wide Mail.Send consent in Entra (an Entra consent would apply to every mailbox).
   In Exchange Online PowerShell (`Connect-ExchangeOnline`):
   ```powershell
   New-ServicePrincipal -AppId <client-id> -ObjectId <enterprise-app-object-id> -DisplayName "EVE'S ARTS Awareness"
   New-ManagementScope -Name "Awareness sender" -RecipientRestrictionFilter "PrimarySmtpAddress -eq 'awareness@company.com'"
   New-ManagementRoleAssignment -App <client-id> -Role "Application Mail.Send" -CustomResourceScope "Awareness sender"
   Test-ServicePrincipalAuthorization -Identity <client-id> -Resource awareness@company.com   # InScope: True
   ```
   The object ID is the *Enterprise application's* object ID, not the app registration's. Microsoft documents this
   under "Role Based Access Control for Applications in Exchange Online".
5. **Settings** in `.env.production`:
   ```
   EMAIL_BACKEND=apps.core.mail_graph.GraphEmailBackend
   GRAPH_TENANT_ID=<tenant id>
   GRAPH_CLIENT_ID=<client id>
   GRAPH_CLIENT_SECRET=<secret value>
   GRAPH_SENDER=awareness@company.com
   DEFAULT_FROM_EMAIL=EVE'S ARTS <awareness@company.com>
   EMAIL_PILOT_RECIPIENTS=<authorised test mailbox>,<your own admin address>
   EMAIL_TEST_MODE=false
   ```
   Then run `deploy\pc\academy.cmd up`. `status` shows the email mode.
6. **Verify the provider** in the admin (Email provider → Send me a code). The code goes to your own inbox, which
   must be on the pilot list. Real sending stays blocked until this succeeds.

**Two locks stay on until the owner says otherwise:**

- With `EMAIL_PILOT_RECIPIENTS` set, real email reaches **only** those addresses. Everyone else is refused before
  Microsoft is contacted and shows as `pilot_blocked` in the message log.
- If the list is empty, real email is blocked for **everyone**. This only changes when `EMAIL_ALLOW_ALL_RECIPIENTS=true`
  is set, which is the final step after the owner authorises emailing employees.

SPF/DKIM/DMARC are already in place for a domain that uses Microsoft 365 mail. Graph needs nothing extra.

## Acceptance test on production

With the pilot list in place, nobody but the test mailbox can receive anything.

1. In the admin, add one employee whose email is the **authorised test mailbox** (Employees → Add).
2. Build the site against the real API and open it locally:
   ```powershell
   python scripts/build_web.py --env production --api-base https://<API_PUBLIC_HOST>/api/v1
   ```
   Either serve `build/web/production` locally and add that origin to `API_ALLOWED_ORIGINS` for the test, or publish
   it at `/preview/` temporarily. Sign in with the test mailbox, enter the emailed code, and complete the five scenes
   and the assessment.
3. Check the certificate:
   - the **certificate email** arrives with the PDF;
   - the certificate verifies on the public verify page and from a phone (scan the QR code);
   - signing in again on another device shows the same certificate.
4. In the admin: the result shows under Awareness results; the audit log shows the actions.
5. Run `deploy\pc\academy.cmd backup` and a restore drill ([Backups and restore](#backups-and-restore)).

Only after this passes, and **with the owner's authorisation**, do the following:

- set `EMAIL_ALLOW_ALL_RECIPIENTS=true`, empty `EMAIL_PILOT_RECIPIENTS`, and run `up`;
- import the real roster (Employees → Import, review, apply);
- send the invitation campaign.

## Go-live and rollback

The public address `https://mohammederror.github.io/EDit/` serves the `gh-pages` branch. Before the redesign, the
site was tagged `pages-live-before-redesign`; the review build lives at `/EDit/preview/`.

**Go-live** (after the acceptance test and the owner's approval):

```powershell
python scripts/build_web.py --env production --api-base https://<API_PUBLIC_HOST>/api/v1
python scripts/publish_pages.py --source build/web/production --target root           # dry run: shows the change
python scripts/publish_pages.py --source build/web/production --target root --push    # publish
```

The script refuses demo builds and builds whose API is not https or is a local address. It keeps `preview/`. It
prints the commit it pushed and the exact rollback command.

**Rollback** of the site (about a minute, no history rewritten):

```powershell
python scripts/publish_pages.py --rollback <commit printed at go-live> --push
```

The old edition does not depend on the PC, so rolling back the site is enough. The database and backups stay. For a
full return to the pre-redesign files, the tag `pages-live-before-redesign` has them.

## Rehearsal

[`deploy/rehearsal/compose.override.yml`](../deploy/rehearsal/compose.override.yml) runs the same stack with
fictitious data. It uses a temporary **Cloudflare Quick Tunnel** instead of the named one (no account needed), Mailpit
instead of real email, and the production build of the site at `https://localhost:9443/`. It has its own volumes, so
production data is never touched.

```powershell
deploy\pc\academy.cmd init -Rehearsal            # .env.rehearsal with its own secrets (once)
deploy\pc\academy.cmd up -Rehearsal
$url = deploy\pc\academy.cmd tunnel-url -Rehearsal
python scripts/build_web.py --env production --api-base "$url/api/v1" --out build/web/rehearsal
deploy\pc\academy.cmd status -Rehearsal
```

Browser acceptance tests against it (see [e2e/conftest.py](../e2e/conftest.py)):

```powershell
$env:E2E_FRONTEND = 'https://localhost:9443/'; $env:E2E_SERVER = 'https://localhost:8444'
$env:E2E_MAILPIT = 'http://127.0.0.1:8026'; $env:E2E_INSECURE_TLS = '1'
$env:E2E_COMPOSE = 'docker compose -p eves-arts-academy-rehearsal --env-file .env.rehearsal -f docker-compose.prod.yml -f deploy/rehearsal/compose.override.yml'
.venv\Scripts\python -m pytest -c e2e/pytest.ini e2e
```

Stop it with `deploy\pc\academy.cmd stop -Rehearsal`. Its volumes (`academy-rehearsal-*`) hold fictitious data only.

## Updating

```powershell
deploy\pc\academy.cmd backup     # before releases with migrations
git pull
deploy\pc\academy.cmd up         # rebuilds the image; migrations and content load run before the app starts
```

For content changes, edit `content/awareness/*.json` and check it with `python manage.py load_awareness --check`.
Then rebuild and republish the site (`build_web.py` + `publish_pages.py`) and run `up`, so both sides carry the same
content version.

## Monitoring and logs

- **Status:** `deploy\pc\academy.cmd status` shows:
  - services and health;
  - anything published beyond 127.0.0.1;
  - tunnel connections and the public `/healthz`;
  - the email mode;
  - the age of the last verified backup;
  - whether Docker Desktop starts at sign-in.
- **Uptime:** point a free external uptime monitor at `https://<API_PUBLIC_HOST>/healthz` (`{"status": "ok"}`). It
  alerts when the PC, Docker or the tunnel is down.
- **Logs:** `deploy\pc\academy.cmd logs api worker cloudflared`. Errors are logged without personal data: email
  failures log the error class only, never the address or a code.
- **Email delivery:** Admin → Campaigns → messages (status per recipient), and the Email provider page.
- **Audit log:** Admin → Audit log records sign-ins, imports, campaign launches, revocations and reissues.

## Backups and restore

- **Where the data lives:** Docker volumes `academy-prod-db`, `academy-prod-redis` and `academy-prod-caddy`, inside
  Docker Desktop's disk on C:. They survive restarts and updates. They are *external* volumes, so
  `docker compose down -v` cannot delete them. Uninstalling Docker Desktop or using "Clean / Purge data" would delete
  them; the backups below are the safety net.
- **Automatic backups:** every day at `BACKUP_HOUR_UTC` (23:00 UTC, which is 02:00 in Riyadh), to
  `C:\Projects\EDit\backups\academy-<timestamp>.dump`. This folder is on the Windows disk, outside Docker. If the PC
  was off at that time, a catch-up backup runs within an hour of starting.
- **Verified every time:**
  - The archive is read in full.
  - It is then **restored into a scratch database**, and its tables and migrations are compared with the live ones.
  - Only then are dumps older than `BACKUP_RETENTION_DAYS` (14) pruned.
  - A failing dump is kept as `*.dump.failed` and never replaces a good one.
  - The result is in `backups\last-backup.txt`, and `status` shows it.
- **Manual backup:** `deploy\pc\academy.cmd backup`. List backups with `deploy\pc\academy.cmd backups`.
- **Copy off the PC (recommended):** a backup on the same laptop does not survive losing the laptop. Set
  `BACKUP_COPY_DIR` to a company-controlled, access-restricted folder that syncs elsewhere, such as a OneDrive for
  Business folder. Each verified dump is then copied there too. Backups contain employee data, so where they go is a
  company decision.
- **Restore:** `deploy\pc\academy.cmd restore academy-<timestamp>.dump -Yes`. It stops the app, takes a safety
  backup first (so a restore can itself be undone), restores, and starts the app again.
- **Restore drill:** do one every quarter and before go-live. Rehearsed on 2026-12-06 through the wrapper:
  - backup taken;
  - data deleted;
  - `restore` run;
  - counts identical to before the deletion, and certificates verify through the tunnel.

## Security notes

- **Client IP** (audit logs, rate limits, login lockout):
  - **API:** taken from `CF-Connecting-IP`. Cloudflare sets that header and rejects requests that try to supply it. Only `cloudflared` can reach the API, so nothing else can add it. `X-Forwarded-For` (last hop) is the fallback.
  - **Admin:** Caddy sets the header (`TRUSTED_PROXY_COUNT=1`).
- **Rate limits:** per-IP ceilings on the public API are generous, because an office can share one address
  (`AWARENESS_*_PER_IP_*`). The strict limits are per email address.
- **Tunnel token:** reaches only the `cloudflared` container; it is blanked in the app containers. The API container
  gets no mail credentials.
- **TLS:** Cloudflare terminates HTTPS at its edge and forwards requests to this PC through the encrypted tunnel, so
  API traffic (names, work emails, codes) is visible to Cloudflare in transit, as with any CDN. Data is stored only on
  this PC (and in the backup copy location, if set).
- **Settings:** production refuses weak secret keys and SQLite. It sets HSTS on the API, secure cookies, a strict CSP
  and an SSL redirect, and `academy.cmd check` passes (`manage.py check --deploy` on both instances). The admin on
  `https://localhost` sends no HSTS: it would force HTTPS on every localhost port of the browser.

## Official logo

Copy the official logo, as PNG or JPG with a transparent background, to `static/brand/logo.png`. Then set:

```
BRAND_LOGO_PATH=/app/static/brand/logo.png
```

Rebuild with `deploy\pc\academy.cmd up`. Certificates then use the logo. Without it they show the typographic EVE'S
ARTS wordmark. The app never generates or guesses a logo.
