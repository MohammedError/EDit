# ADR 0002 — Employee sign-in and the learning model

- **Status:** Accepted
- **Date:** 2026-12-03

## Employee sign-in: one-time email links

Employees may only use a phone and email, and many will never have set a password for this system. Password resets would be the main support burden.

**Decision.** Employees sign in with a **single-use link sent to their work email**:

- The link is valid for 15 minutes.
- Only a SHA-256 hash of the token is stored.
- Requesting a link is rate-limited per email address and per IP address.
- The response is identical whether or not the address is on the roster, so it can't be used to discover who works here.

Opening the link shows a **confirmation button**, and the sign-in happens on that POST. This is deliberate. Corporate mail scanners such as Microsoft Safe Links and Proofpoint open links automatically, and they would otherwise use up the token before the employee clicks.

**Who can sign in this way.** Only active roster employees whose address is deliverable. **Accounts with any management role are excluded and must use a password.** A stolen inbox must never grant administrative access.

The employee's `User` account is created on the first successful link request and linked to their roster entry. That entry keeps its name and preferred language.

## Learning model

The structure is Program → Module → Lesson. Each lesson stores its **Arabic and English content as separate, structured documents** that follow the lesson template in the brief:

- objectives
- plain explanation
- example
- workplace situation
- correct steps
- check question with feedback
- summary
- term notes
- sources

The two languages are written independently. They are not machine translations.

- **Where content lives.** Lesson content is kept as JSON files under `content/` (version-controlled, reviewable in pull requests) and loaded with `manage.py load_content`, which is idempotent. Database edits through an editor UI come in a later phase.
- **Facts, guidance and fiction are labelled separately.** Examples and workplace situations are marked as illustrative. Each lesson lists its references from NIST, CISA and other official sources.
- **No invented company policy.** Wherever a lesson needs a company-specific contact (for example, where to report a suspicious email), it uses `{{report_contact}}`. That value comes from configuration (`ACADEMY_REPORT_CONTACT_AR/EN`), not from made-up internal rules.
- **Progress.** A lesson counts as complete when the employee answers its check question. A wrong answer is fine: they see the explanation and can try again, because the check question is for practice and active recall, not grading. Graded assessment is the final quiz (phase 3).
