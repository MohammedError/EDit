# ADR 0001 — Platform architecture for EVE'S ARTS Academy

- **Status:** Accepted
- **Date:** 2026-12-03
- **Deciders:** Engineering (on behalf of the Academy project owner)

## Context

EVE'S ARTS Academy is an internal awareness academy for the company's employees. It needs:

1. A very simple bilingual (Arabic RTL / English LTR) employee portal: login, programs, short lessons, quizzes, results, certificates.
2. A separate administration area with real roles and permissions (system admin, academy admin, content editor, viewer).
3. **Priority:** employee roster management (manual entry, CSV/Excel import with a review step, invalid and duplicate email detection, preferred language, department/branch/group).
4. **Priority:** an Email Campaign Manager. It sends per-language templates to each recipient individually from a background queue, through a provider that can be swapped. It must track delivery and bounces, retry safely, never send twice, and offer test mode and an audit log.
5. Quizzes (multiple choice, scenario, true/false, ordering) with configurable pass marks and attempts.
6. Verifiable PDF certificates with a QR code, a public verification page and revocation history.

When work started, the repository (`MohammedError/EDit`) was empty: no commits, no assets and no existing stack. There was nothing to preserve or migrate.

## Options considered

### A. Moodle (4.5 LTS / 5.x) with a custom theme and local plugins

Moodle covers these out of the box:

- Quiz engine, including the ordering question type, now in core.
- Roles and capabilities.
- Arabic language pack and RTL.
- Completion tracking.
- CSV user upload and cohorts.
- Certificates with QR codes and verification, through the mature `mod_customcert` plugin.

**Gaps against this brief:**

- **Email campaigns.** Moodle has no campaign manager, no per-recipient delivery tracking, no provider abstraction with delivery and bounce webhooks, and no test-mode sandbox. All of this would be a custom `local_` PHP plugin.
- **Excel import with a review step.** `tool_uploaduser` is CSV-only, and its preview is not a roster de-duplication workflow.
- **UX for non-technical employees.** Moodle's navigation, course pages and quiz UI are dense. Making them "very simple, mobile-first, luxury" means a deep theme plus overridden renderers, which have to be maintained against every Moodle upgrade.
- **Operations.** Moodle needs PHP-FPM, `moodledata`, cron and plugin version management. A large surface for one program of four modules.

In practice the two priority features would be written from scratch inside Moodle's plugin APIs, and the UX would be fought rather than designed.

### B. Chamilo

- Chamilo 2.0 (Symfony + Vue) is the current stable line.
- As of this date, **Chamilo 3.0 is not a confirmed stable release.** The project's supported-versions page projects it for around 2027-04, subject to change, and third-party claims of an earlier release could not be verified.
- Building a company system on an unreleased major version is not acceptable.
- Chamilo 2.0 has the same gaps as Moodle for campaigns, delivery tracking and roster import, with a smaller plugin ecosystem.

### C. Purpose-built application on Django, composed of mature libraries *(chosen)*

This is not "rebuild an LMS from scratch". Each hard, security-sensitive concern is delegated to a mature, widely deployed component:

| Concern | Component |
|---|---|
| Authentication, sessions, CSRF, password hashing, ORM (SQL-injection safe), permissions/groups, i18n (gettext, RTL), admin scaffolding | Django 5.2 LTS |
| Password hashing | Argon2 (`argon2-cffi`) |
| Brute-force protection / login rate limiting | `django-axes` |
| Background queue, retries, rate limits, scheduling | Celery + Redis (+ Celery beat) |
| Email provider abstraction (SMTP, Amazon SES, Mailgun, Postmark, SendGrid, Brevo, …) with **normalised delivery/bounce webhooks** | Django email backends + `django-anymail` |
| Excel parsing | `openpyxl` |
| Database | PostgreSQL |
| Dev mail sandbox | Mailpit |
| PDF certificates and QR (phase 3) | WeasyPrint/ReportLab + `segno` (to be confirmed in that phase's ADR) |

The custom code is the domain logic the brief actually asks for: roster, import review, campaigns, programs/lessons, quizzes and certificates. That code would have to be written as plugins under options A and B anyway.

## Decision

Build EVE'S ARTS Academy as a **Django 5.2 LTS** application with **PostgreSQL**, **Celery/Redis** and **django-anymail**, packaged with **Docker Compose**.

- The quiz and certificate models are kept deliberately small, because the content is four focused modules, not a university catalogue.
- If the Academy later needs SCORM, large course catalogues or external instructors, revisit this decision and consider Moodle as a content back end behind the same portal.

## Consequences

**Positive**
- The two priority features (roster import and campaigns) are first-class, testable and fully under our control.
- One language (Python) and one security model.
- Django's i18n and the CSS logical properties give clean RTL/LTR handling.
- The email provider can be swapped with a configuration change. Delivery and bounce webhooks share one code path for every provider.

**Negative and mitigations**
- We own the quiz and certificate logic. *Mitigation:* scope it to the brief, cover it with tests, and keep the models simple.
- No SCORM/xAPI. *Mitigation:* not required. Revisit if it becomes required.

## Assumptions (documented, to be confirmed by the project owner)

- **No official logo or brand assets** exist in the repository yet. The UI uses a typographic "EVE'S ARTS" wordmark until official assets are added under `static/brand/`. No logo was invented or generated.
- **Self-hosting.** The application runs on company-controlled infrastructure or a cloud VM / container platform. GitHub hosts only source code and CI.
- **Employee accounts.** Employee accounts are created from the roster. A passwordless magic-link sign-in for employees is planned for phase 2, to suit low-tech users.
