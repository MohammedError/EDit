# Product excellence phase, first pass: report

2026-12-22. Hosting is postponed as directed. Nothing was changed on DNS, GoDaddy, Railway, routers or MServer. Nothing was committed or pushed. No real email was sent. The domain **evesarts.com expires on 2027-01-04**: ownership needs the owner's attention whatever the hosting choice.

## 1. Summary

This pass was an audit before redesign:
- a full crawl of the product;
- a permission sweep of every management route;
- a review of the email audience and wording;
- real-browser checks of the first screens people meet.

Every defect found was fixed and tested, except where noted. The bigger creative redesigns (email layout, typography system, the authoring studio) are planned for the next passes. Their scope is below.

## 2. Areas inspected, and how

| Area | Method | Evidence |
|---|---|---|
| Every reachable page, 5 roles (visitor, employee, author, training manager, Administrator) x 2 languages | Crawler on a fresh local database built from the real course sources | 458 pages. **No server error.** The only refusals were the expected 403s for roles without access. |
| Every management route | New automated sweep: anonymous and employee, GET and POST | 155 routes. None answers either of them. |
| Visible text | Crawl text checked for banned punctuation, mixed languages and development leftovers | See 3 |
| Emails | All 14 kinds x 2 languages plus broadcasts rendered and checked | 0 punctuation problems. Audience wording rewritten (see 5). |
| Sign-in and sign-up | Real browser, Arabic and English, 390 px and 1280 px | Screenshots in `build/auth/` (not committed) |
| Library, course page, lesson | Live preview at 375 px | Screenshots in the session |
| Course sources | Crossref for DOIs, a real browser for the sites that block scripts | 28 of 30 confirmed reachable. 6 DOIs match title, year and journal. |
| Backups | `pg_restore -l` on the latest dump | 76 tables with data, including users, courses, enrolments and broadcasts |

## 3. Problems found

| # | Severity | Problem | Status |
|---|---|---|---|
| 1 | High (accessibility) | The completion-rule text on dark course covers had a contrast of 1.54 to 1 | Fixed, axe passes |
| 2 | High (correctness) | The course page said the certificate comes on completion. It actually also needs the pass mark. | Fixed |
| 3 | High (audience) | The welcome email and the broadcast footer spoke in the administration's voice ("a list prepared by the administration"). The certificate condition was inaccurate. | Rewritten for the employee |
| 4 | Medium | Emails pointed employees to "a training manager" and to "training asked of you and deadlines", which do not exist in the self-enrolment academy | Fixed |
| 5 | Medium | Switching language changed the account but not the employee record, so course pages kept opening in the old language | Fixed, with a test |
| 6 | Medium | The language switch on the sign-in pages rendered as a tall stacked box (a general form rule applied to it) | Fixed, verified by screenshot |
| 7 | Medium | Password fields had no way to check what was typed | Added an accessible show and hide button inside the field (`aria-pressed`, `aria-controls`, keyboard reachable), correct in Arabic and English |
| 8 | Medium | The sign-up hints were not tied to their fields for screen readers | Fixed |
| 9 | Low | A started optional course was labelled "Available to you" | Fixed ("In progress") |
| 10 | Low | The library's Continue went to the course page, not the next lesson | Fixed |
| 11 | Low | Library cards repeated the full outcomes list, about 1.5 phone screens each | The list moved to the course page |
| 12 | Low | The English page title read "Sign in At EVES ARTS Academy" | Fixed |
| 13 | Low | The sign-in artwork band pushed the phone form down | Shorter band below 520 px |
| 14 | Info | The `{lang}` placeholder in the assign page markup | Not a defect: the block is hidden and filled by script before it shows |
| 15 | Info | A "Test mode" banner in the crawl | Local test database only. The preview sends real mail and does not show it. |

## 4. Research applied

See [12-design-research.md](12-design-research.md):
- **Compare before you open** (Satr, OpenLearn): short library cards with fixed facts.
- **Resume, not restart**: one tap to the next lesson.
- **Every field explains itself** (GOV.UK patterns): hints tied to fields.
- **Outcome, path and rule before starting** (NELC): the course page states them, and now accurately.

## 5. Language

- The welcome message was rewritten in both languages: what it is, what the employee can do, how to start, the real certificate rule. Each language was written on its own, not translated.
- Broadcast footer: "You are receiving this because you are part of the EVES ARTS team. It was sent to you alone."
- Sign-up lead: what the account gives the employee, instead of repeating the email hint.
- The punctuation rule holds: 0 violations across 458 pages and all emails.

## 6. Engineering and security

- New `tests/test_permission_sweep.py` walks the whole URL configuration. Future routes are covered automatically.
- New tests: language switching moves the employee record. Library and broadcast tests from the previous pass.
- Backups are verified by their table of contents, not just by the command finishing.

## 7. Test results

| Suite | Result |
|---|---|
| Backend (`pytest tests`) | **547 passed** (543 before, plus the permission sweep and the language-switch test) |
| Browser: studio, refinement, learner (Playwright, includes axe scans) | **All passed** |
| Password button, real browser | Works in Arabic and English, phone and desktop, and the button sits inside the field in both directions |
| Crawl | 458 pages, 0 server errors, 0 banned punctuation in visible text |

Not tested in this pass: Outlook and Apple Mail rendering, a screen reader by hand, a real slow network.

## 8. Next passes (planned, not started)

1. **Email layout, editorial redesign**: a tested structure for Gmail, Outlook and Apple Mail in Arabic and English, with real sends to the owner's own inboxes for evidence. Outlook rendering is **unverified** until then.
2. **Typography system**: one scale across site, email and certificate. Check every text below 14 px. Arabic line height.
3. **Authoring studio walk-through**: create, organise, preview and publish as a first-time author, measuring steps and confusion points.
4. **Administrator journeys**: user management, broadcast preparation through history, error states.
5. **Error, empty and slow states** across the product.

## 9. Waiting for the owner

The list in [13-overnight-report.md](13-overnight-report.md) is history now. Its domain items were dropped, because the Academy never uses the company domain (doc 19).
