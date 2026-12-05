# ADR 0003 — Quizzes, certificates and reports

- **Status:** Accepted
- **Date:** 2026-12-05

## Final quiz

- **Question bank in content files.** Questions live in `content/<program>/quiz.json` with the lessons and are loaded by `load_content`. There are four kinds:
  - multiple choice
  - workplace scenario
  - true/false
  - ordering

  Each question has independent Arabic and English text and an explanation. A question removed from the file is **retired** (`is_active=False`), not deleted, so past attempts still show what was asked.
- **Attempts are frozen at start.** Starting an attempt stores a `layout`: the question order and the option order, both shuffled. True/false options are never shuffled, and an ordering question is never shown already solved. Reloading the page or switching language shows the same attempt.
  - The attempt **counts as used when it starts**, which stops "peek and restart".
  - The pass mark is **snapshotted** on the attempt, so changing the program settings never changes an attempt already in progress.
- **Pass mark and attempts are configurable.** Each program has a pass mark (default 80%) and a maximum number of attempts (default 3). An academy admin can grant extra attempts to one employee. Grants are recorded with who granted them, the reason, and an audit entry.
- **Grading is server-side only.** The page never contains the answers. Submission uses `select_for_update`, so a double submit is graded once.
- **The result page reviews every question with its explanation.** This turns failure into learning, not only a score.

## Certificates

- **Issued automatically on passing.** Issuing is idempotent. The database allows **at most one valid certificate per employee per program** (a conditional unique constraint).
- **Data is snapshotted.** The holder's name, both program titles, the score and the completion date are copied onto the certificate. Later roster edits therefore don't silently change an issued document.
- **Unique code.** Codes look like `EVA-XXXXX-XXXXX` and come from a random source using an alphabet without 0/O/1/I, to avoid misreading. The verification page accepts loosely typed codes (lowercase, spaces, missing dashes) and redirects them to the canonical form.
- **PDF.** The PDF is rendered on demand with ReportLab:
  - A4 landscape.
  - Arabic is shaped with arabic-reshaper and python-bidi.
  - IBM Plex Sans Arabic font (SIL OFL), bundled.
  - A QR code (segno) that links to the public verification page.

  The official logo is used when `BRAND_LOGO_PATH` is set. Otherwise the certificate shows a typographic wordmark. No logo is invented.
- **Public verification is minimal.** It shows only: valid/revoked, holder name, program, completion date. No score, no email, no department.
  - Pages are `noindex`.
  - Requests are rate-limited to 60 per IP per 10 minutes.
  - An unknown code returns 404, so codes can't be listed.
- **Revocation and reissue keep history.**
  - Revocation needs a reason. It is recorded in `CertificateEvent` and the audit log, and the public page then shows "revoked".
  - Reissue, for example after a name correction, creates a new certificate, revokes the old one and links the two. The verification page for the old code points to the new one.

## Motivation without public ranking

Badges are private to the employee:

- first step
- one per module
- quiz passed
- perfect score
- certified

There are no leaderboards or public rankings. The brief asks for moderate motivation, and ranking colleagues on security training creates pressure and gaming, not learning.

## Reports and reminders

- **Stages come from real actions only.** Each employee is in one stage: not signed in → signed in → learning → quiz attempted → certified. Opening an email is **never** treated as reading: it is unreliable (image proxies, privacy protection) and would overstate progress.
- **Breakdowns.** Reports break down by department and branch.
- **Exports.**
  - CSV (UTF-8 with BOM, so Excel opens Arabic correctly) and XLSX (an employees sheet and a summary sheet).
  - Cells beginning with `= + - @` are escaped to prevent formula injection.
  - Every export is audited.
  - Viewers can see reports but **cannot export**.
- **Reminder campaigns** target only employees who do not yet hold a valid certificate for the program. They reuse the full campaign pipeline: test mode, previews in both languages, queue and tracking.

## Client IP behind a proxy

Audit logs and rate limits use one client IP. `TrustedProxyMiddleware` runs first and takes the Nth-from-right `X-Forwarded-For` entry, where N is `TRUSTED_PROXY_COUNT` (0 by default, 1 behind Caddy in production). Entries further left were supplied by the client and are ignored.
