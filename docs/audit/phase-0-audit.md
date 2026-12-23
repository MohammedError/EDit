# Phase 0 audit: repository, environment and the live site

Audited on 2026-12-06, before the employee-awareness redesign started. Every result below was produced by running the command, not by reading code.

## 1. Branches

| Branch | Commits | Tip | Relationship |
|---|---|---|---|
| `phase-1/foundation` (default on GitHub) | 1 | `37edf2c` | Base |
| `phase-2/learning` | 2 | `1535208` | Descends from phase-1. The local copy is 1 commit ahead (`712d35d`, CI workflow) and cannot be pushed; see 5.3. |
| `phase-3/quiz-certificates-deploy` | 5 | `63b2be4` | Descends from phase-2 |
| `phase-4/static-site` | 8 | `255d2cb` | Descends from phase-3. **Most complete:** full Django platform plus the static edition in `site/`. |
| `gh-pages` | 2 | `501dc9d` | Built from `site/`. Serves the live site. |
| `ci/workflow-pending` (local only) | 4 | `04ebaae` | CI workflow plus phases 3–4 rebased onto it. Not an ancestor of phase-4. |

Each phase branch is an ancestor of the next (checked with `git merge-base --is-ancestor`), so nothing is lost by building on phase-4.

**Decision:** `redesign/employee-awareness-experience` starts from `phase-4/static-site`. No branch was deleted, rewritten or force-pushed.

## 2. Tests: actual results

### 2.1 Each branch, in an isolated worktree (SQLite)

Script: `git worktree add --detach`, then `compilemessages`, then `pytest`.

| Branch | Result |
|---|---|
| `phase-1/foundation` | 57 passed |
| `phase-2/learning` | 98 passed |
| `phase-3/quiz-certificates-deploy` | 142 passed |
| `phase-4/static-site` | 149 passed |
| `ci/workflow-pending` | 139 passed |

Without `compilemessages`, two tests fail on every branch from phase-2 onwards (Arabic email subject, Arabic default page):
- The cause is the environment, not the code: `*.mo` files are git-ignored, so a fresh checkout has no compiled translations.
- The Docker image and CI both compile them, so those runs are unaffected.

### 2.2 Full suite on PostgreSQL 17 in the Docker dev stack

Command: `docker compose exec web pytest`.

- **Before the fix: 12 failed, 137 passed.** These are real production bugs: every campaign delivery and every delivery webhook.
- **Cause:** `Message.objects.select_for_update().select_related("campaign", "employee")`. `Message.employee` is nullable, and PostgreSQL rejects `FOR UPDATE` on the nullable side of an outer join. SQLite ignores `FOR UPDATE`, so local runs passed. The CI workflow that would have caught it was never pushed (see 5.3).
- **Fix:** commit `8958310` locks only the message row, `select_for_update(of=("self",))`. **After: 149 passed.**
- **Older branches** (`phase-3`, `phase-4`, `ci/workflow-pending`) still contain the bug. Preserved branches are left as they are.

## 3. Docker

- Docker Desktop: client and server 29.10.1, linux/amd64, Compose v5.8.1. Data at Docker's existing location on C:, and nothing was reinstalled.
- `docker compose build` succeeded (136 s, from no cached images).
- `docker compose up -d` brought up db (healthy), redis, mailpit (healthy), web, worker and beat.
  - `GET /healthz` returns `200 {"status": "ok"}`.
  - Mailpit UI returns 200.
- Ports to fix in the redesign stack:
  - The dev compose publishes `8000` and `8025` on all interfaces (`0.0.0.0`). Bind them to `127.0.0.1`.
  - PostgreSQL and Redis are not published, which is correct.

## 4. What the backend already provides

| Area | Status | Reuse in the redesign |
|---|---|---|
| Roster (`apps/people`) | Employee model with department, branch, groups, language, employment/account/email status. CSV/Excel import with preview, duplicate and invalid-row detection, CSV export, organisation units | **Reuse.** Add verification status, search/filter improvements and an awareness column. |
| Email Campaign Manager (`apps/campaigns`) | One recipient per message, queue, retries, idempotency, daily limit, test mode (Mailpit), provider verification, delivery/bounce webhooks, AR/EN previews, test send | **Reuse.** Add an invitation template for the new experience. Reminders skip people who have completed it. |
| Roles (`apps/accounts/roles.py`) | Django groups and permissions: system admin, academy admin, content editor, viewer | **Rename and refine** to system / campaign admin, content editor, reporting viewer. |
| Audit log (`apps/core`) | Append-only `AuditLog`, IP via the trusted-proxy middleware | **Reuse** for every OTP, session, certificate and admin event. |
| Employee sign-in (`accounts/magic_link.py`) | Single-use email link (15 min), hashed tokens, rate limits, no enumeration | Pattern reused. The new experience needs a **6-digit code**, because the frontend is cross-site on GitHub Pages and a link would open a different origin. |
| Learning (`apps/learning`) | Programs → modules → lessons, quiz with 4 question types, attempts, reports | **Not used** by the new experience; this is the LMS model the redesign rejects. Kept intact (tests stay green) but taken out of the employee-facing product. |
| Certificates (`apps/certificates`) | ReportLab PDF (AR/EN, QR), random code, verification page, revocation and reissue with history | The model is tied to `learning.Program` and Django users. The awareness experience gets its own certificate model (employee-based, non-sequential IDs) and **reuses the fonts, Arabic shaping and revocation/reissue pattern**. |
| Static edition (`site/`, live) | 15 lessons, 20-question exam, browser certificate, `localStorage` progress | **Replaced** by the new frontend after owner review. It stays live until then. |

## 5. Gaps and blockers found

1. **Not same-site.** GitHub Pages (`mohammederror.github.io`) and any API host are different sites.
   - Third-party cookies are blocked by Safari and restricted elsewhere.
   - So the API must use short-lived bearer tokens, CORS with an exact allow-list and no ambient credentials.
2. **No stable public API host.** Cloudflare's docs list "a domain on Cloudflare" as a prerequisite for publishing through a named tunnel. Quick Tunnels need no account, but:
   - they are documented as "for testing and development"
   - they have no uptime guarantee and a 200 in-flight request limit
   - the hostname changes each time

   A production API host is therefore **blocked by an external dependency** (a domain). Buying one is outside this work's mandate.
3. **The GitHub token lacks the `workflow` scope.** Commits that add `.github/workflows/*` cannot be pushed. The owner must run `gh auth refresh -h github.com -s workflow`.
4. **Microsoft 365.** Microsoft's published timeline disables Basic authentication for SMTP AUTH by default for existing tenants at the end of December 2026. An integration built on SMTP AUTH with a password would break within weeks. See `docs/architecture/deployment-plan.md` §6.
5. **Unknown company facts:**
   - the real reporting contact
   - the official logo
   - the email provider/tenant
   - the production host

   All of these are configuration, never invented.

## 6. Why the live GitHub Pages edition feels academic

Observed on <https://mohammederror.github.io/EDit/> on 2026-12-06.

**What it says**
- **Identity:** the brand lock-up reads "EVE'S ARTS · الأكاديمية" (the Academy). The page title is "أكاديمية EVE'S ARTS".
- **Navigation:** Home · البرنامج (Program) · الاختبار (Exam) · الشهادة (Certificate) · Verify. This is the information architecture of a course portal.

**How it looks**
- **Hero:**
  - a dark plum gradient
  - a pill tag ("برنامج التوعية الرقمية للموظفين", the employee digital-awareness programme)
  - a gold-highlighted headline
  - a gold glowing primary button
  - a progress ring card at 0%
  - a statistics strip: 5 topics · 15 short lessons · ~82 minutes · QR certificate
- **Program page:**
  - breadcrumbs and a meta row ("15 درساً · 82 دقيقة · 0/15", meaning 15 lessons · 82 minutes · 0/15 done)
  - module headings with shield icons ("المحور 1 · الأمن السيبراني", Topic 1 · Cybersecurity)
  - numbered lesson cards with chevrons ("الدرس 1 · 6 دقائق", Lesson 1 · 6 minutes)

**How it works**
- **Lessons:** each has objectives, key terms, an example, a scenario, steps, a check question and a summary. This is the textbook structure of e-learning.
- **Assessment:** a 20-question exam drawn from a bank of 50, with an 80% pass mark. It unlocks only after all 15 lessons.

**Why that is the wrong product.** The structure tells employees "this is a course you must get through".
- **Time:** about 82 minutes of reading plus an exam, against the 3–5 minutes an administrative employee will actually give.
- **Vocabulary:** it borrows LMS terms throughout: academy, program, topic, lesson, objectives, exam, score.
- **Visual language:** it is the generic SaaS/LMS kit:
  - gradient hero
  - repeated rounded cards
  - pills
  - glowing buttons
  - decorative icons
  - stat counters
- **Trust:** the certificate is issued by the browser, and progress lives in `localStorage`, so a certificate means "registered by hand later", not "verified".

**The redesign answers each point:**
- one short, guided experience instead of a catalogue
- one idea per screen
- everyday language instead of academic labels
- an editorial visual style
- server-verified identity (email code)
- server-issued certificates with a public verifier
