# Product brief: EVE'S ARTS | Employee Awareness

> This brief describes the public awareness experience (`apps/awareness`, `web/`), which stays as it is. The company
> academy (`apps/courses`) is a separate product, defined in `docs/academy/05-company-academy.md`.

## The product in one sentence

A short, guided experience of 3–5 minutes in which an administrative employee sees five everyday digital risks, answers five practical questions, and receives a verifiable certificate in their name.

## Who it is for

- **Employees.** EVE'S ARTS administrative staff, on phones as often as laptops.
  - Arabic first, English equally supported.
  - They are not security specialists and have little time.
- **Administrators.** Small internal teams with different roles:
  - managing the roster
  - sending invitations and reminders
  - reading results
  - verifying or revoking certificates

## Problem

The first editions were built as an academy, with programs, 15 lessons, objectives and a 20-question exam (see `docs/audit/phase-0-audit.md` §6). That format asks for more than an hour and reads like mandatory coursework. Employees skim it or never finish, and its browser-issued certificate cannot be trusted centrally.

## What success looks like

| Outcome | Measure |
|---|---|
| People finish | Median time 3–5 minutes (never more than 7). Most invited employees complete within the campaign window. |
| People remember the action | 4 of 5 questions answered correctly on the first attempt. Each scene ends with one concrete action. |
| Records can be trusted | Every completion and certificate exists in PostgreSQL, tied to a roster employee who proved control of their work email. |
| Certificates can be checked | Anyone can scan the QR code and see valid / revoked / not found from the server record. |
| Administrators stay in control | Invitations and reminders are individually addressed and test-mode by default. Every sensitive action is audited. |

## The experience

1. **Welcome:** what this is, how long it takes, language choice.
2. **Name:** as it should appear on the certificate.
3. **Work email and 6-digit code:** proves the person is on the roster.
4. **Five scenes, "وعي يحمي | Everyday Digital Awareness":**
   1. Stop Before You Click
   2. Information Deserves Care
   3. Protect Your Account
   4. Protect Your Device
   5. Report Early

   Each scene has a headline, a short explanation, a realistic situation, one action and, where it helps, a small interaction.
5. **Five questions**, one per scene, with immediate feedback. Pass mark 4 of 5, with unlimited retries; every attempt is recorded.
6. **Celebration** (quiet, no confetti) and the **certificate**: a server-generated PDF with a QR code and a verification link.

## Principles

- **One idea per screen.** Short sentences, the employee's language, no jargon.
- **Respect time.** A visible, honest progress indicator, and no step that does not earn its place.
- **Truthful content.** Every factual claim is traced to a public source in the source register. No invented policies, contacts or statistics. Company-specific details are configuration.
- **Arabic is not a translation.** Arabic and English are written as separate editorial versions.
- **Privacy by default.**
  - Collect the minimum: name, roster match, answers.
  - Hash codes and tokens.
  - Never put personal data in URLs or logs.
- **Accessible by default.**
  - WCAG 2.2 AA
  - keyboard and screen-reader complete
  - reduced motion respected

## In scope

- The employee journey above, with a backend in Docker:
  - Django API
  - PostgreSQL
  - Redis
  - Celery
  - Mailpit locally
- Server-side scoring and certificates: PDF and image preview, random non-sequential IDs, revocation and reissue with history, a public verifier.
- An administration area:
  - roster with import, export, search and verification status
  - invitations and reminders through the existing Email Campaign Manager
  - results with name-mismatch flags
  - certificates
  - roles
  - audit log
- A frontend that is deployable on GitHub Pages under `/EDit/`, plus an isolated **preview** with a clearly labelled demo mode.

## Out of scope

- Courses, modules, curricula, long lessons, large question banks or leaderboards.
- Buying hosting, domains or email platforms.
- Sending real employee emails or connecting to company systems without the owner's explicit authorisation.
- Replacing the live site before the owner has reviewed the preview.

## Decisions that belong to the business owner

Each is configuration in the system and blocks only the step named.

1. **Real reporting contact** for Scene 5: `AWARENESS_REPORT_CONTACT_*`. Until then, the text says "your IT team".
2. **Production API host:** a domain on Cloudflare for a named tunnel, or a server. Needed before employees can use the live (non-demo) version.
3. **Email provider:** for Microsoft 365, OAuth or Graph rather than SMTP Basic authentication. Then explicit authorisation to leave test mode.
4. **Official logo file:** the typographic wordmark is used until then.
5. **The real roster:** imported on the server through the review screen and never committed.
