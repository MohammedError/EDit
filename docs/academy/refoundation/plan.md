# Execution plan of the creative refoundation

The internal instrument for building `creative-direction.md` against `quality-bar.md`. State lives in `record.md`.

## 1. Outcomes, not artefacts

1. An employee enters, finds the next step, takes a whole course in Arabic or English on a phone or a computer, and
   passes with a certificate, through screens that are one system and feel unlike an ordinary training site.
2. A non technical author creates a course in exactly five steps, writes lessons on a sheet that already looks like the
   lesson, builds an experience without code, previews it faithfully and publishes under the existing permission.
3. The four courses read as written by people who care, each lesson shaped by its objective, accurate and sourced.
4. Nothing an employee earned or did is lost, and the release is reversible.

## 2. Work streams, owners, files

| # | Stream | Owner | Files (exclusive while the stream runs) | Depends on |
|---|---|---|---|---|
| S1 | Foundation: tokens, type, base, components, motion values | principal | `static/studio/tokens.css`, `motion.js`, font preloads | direction |
| S2 | Employee frame and entry: app bar, sign in, sign up, code pages, recovery, Administrator pages, welcome, errors | principal | `templates/accounts/**`, `templates/welcome.html`, `templates/403/404/500`, `templates/courses/learn/bar.html`, `static/studio/welcome.css`, new `entry.css` | S1 |
| S3 | Employee learning: home, course, lesson player and every block, questions and feedback, reveal, scenario, summary and results, journey, account, certificate page | principal | `templates/courses/learn/**`, `templates/courses/learner/**`, `static/studio/learner.css` (rewritten), `journey.css`, `learner.js`, `scenario.js`, `practice.js`, `experience.css` | S1 |
| S4 | Creation Center: frame, home, courses, editor frame, five step rail and views, block editor, designer, preview bar, publish and share | principal | `static/studio/js/main.js`, `journey.js`, `blocks.js`, `designer.js`, `studio.css`, `workshop.css`, `authoring.css`, `console.css`, `templates/courses/{base,index,courses,editor,individual}.html` | S1 |
| S5 | Courses v3: four program files rewritten | four writer agents, one course each | `docs/academy/programs/<course>_v3.py`, `docs/academy/production/<course>-v3/` | research, reveal capability |
| S6 | Editorial and fact review of S5 | independent reviewer agents (never the writers) | `docs/academy/production/<course>-v3/review-*.md` | S5 |
| S7 | Experiences review: keep, redesign or retire each type and record | principal | `apps/courses/experiences.py`, experience scripts, a reversible data migration if records are deactivated | S3 |
| S8 | Legacy removal from the active product: dead CSS, dead JS, dead templates (never data) | principal | per `research/app-audit.md` section 5 | S2 to S4 |
| S9 | Certificate PDF in the new type (Markazi and Newsreader instances; Plex is not modified because of its reserved name) | principal | `apps/courses/certificates.py`, `scripts/build_pdf_font.py`, font instances | S1 |
| S10 | Tests: unit and browser updated deliberately, new tests for new behaviour | principal | `tests/**`, `e2e/**` | each stream |
| S11 | Independent reviews: visual, accessibility, code and data, final quality gate | reviewer agents | review files only | S2 to S10 |
| S12 | Release: CI, backup, deploy, production verification, report | principal | none in code | S11 |

Only the principal edits shared code. Writers touch only their own new files. Reviewers write only review files.

## 3. Order and internal milestones

1. **M1 Foundation (S1)**: the new tokens make every screen change type and colour at once; verified on all 30 screens
   for regressions (no broken layout, contrast checked).
2. **M2 Learning (S3)** first, because it is what employees feel most and what the courses depend on: lesson player,
   blocks, questions, reveal, home, course, results.
3. **M3 Entry and frame (S2)**.
4. **M4 Creation Center (S4)**, including the faithful sheet, the five step refinements and the experience designer.
5. **M5 Experiences and legacy (S7, S8)** once the new player shows what still adds meaning.
6. **M6 Courses (S5, S6)** run in parallel from now; each course is built into the local replica as a next version,
   reviewed in the new player, revised, accepted.
7. **M7 Certificate (S9)**.
8. **M8 Verification**: full unit and browser suites in Edge and Chrome, axe on every screen in both languages, 320 and
   390 and 768 and 1440 widths, performance traces, independent visual and code review, fixes, final quality gate.
9. **M9 Release** in two releases, each with its own PR, CI, backup, rollback tag and verification: **R1** the
   foundation, the employee platform, entry pages and the experience port; **R2** the Creation Center. Before each:
   collectstatic with the manifest storage and every routed template rendered with DEBUG off. Each release follows the
   established path: one PR, CI green, merge, backup, rollback tag, deploy, counts before and
   after, render checks on every live lesson, static files, production journeys that need no password.

Each milestone ends releasable on its own branch history; if time runs short the release still ships everything that
passed its gate, and the report names what did not.

## 4. Content in production

Course versions never change and only the owner publishes. CLAUDE.md builds courses into the local database only. So:
the v3 program files, their reviews and their rendering in the new player are finished and verified locally on the
production replica; loading them into the live site as drafts for the owner to publish is a separate change that needs
the owner's explicit yes, asked once at the end with exact scope. The new presentation applies at once to every
published version already live, so employees feel the refoundation on day one.

## 5. Data rules

- No migration deletes or rewrites employee, enrolment, visit, record, attempt, grant, certificate or audit rows.
- Experience records are never deleted; if a type is retired its rows are deactivated by a reversible migration.
- New block options (reveal) are outside block fingerprints. This does not help v3: `NEXT_VERSION` rebuilds every lesson
  with new ids, so learners the owner moves to v3 start the course again, and the publish step must say so. Before any
  v3 load the production draft must equal the last published version.
- No migration ships in this initiative. Retired experience types are dropped in code; their rows stay untouched.
- Counts before and after the release are compared; certificate verification of existing numbers is rechecked live.

## 6. Risks and answers

| Risk | Answer |
|---|---|
| Scope too large for one release | milestones ship independently; the report separates done from not done |
| Visual redesign breaks browser tests | update them deliberately with the reason; add tests for new behaviour; never weaken an assertion about function |
| The serif reads thin on phones | measured at 22px with 1.8 leading; fallback to Plex for reading if a reviewer finds it hard |
| Experience layers reference v2 block ids | v3 lessons get new ids; experiences for v3 are re authored only where the review keeps the type |
| Writers drift from objectives or scored meaning | reviewers check against brief and assessment rules; scored changes listed and reviewed |
| Production memory pressure during deploy | one stack at a time, release lock, watcher kept |
| Owner rules on punctuation in new interface text | every new string passes the visible text tests in both languages |

## 7. Acceptance

`quality-bar.md` criteria, each with evidence recorded in `record.md` and classed as production, production
equivalent, local, automated or not verified.

## 8. Authorisation and verification classes

- The owner's directive of 25 December 2026, steps 16 to 19, says "Integrate changes. Back up production. Deploy. Verify
  production.", and the earlier message "كمل الدمج والنشر بعد ما تنجح الفحوصات" stands. This covers commit, push, PR, merge
  and deploy of the refoundation code with zero migrations through the established release path.
- It does not cover building v3 drafts into the live database, which CLAUDE.md forbids ("never the live one"). That stays
  the owner's step or needs their explicit exception, asked once with exact scope.
- The two links: production evidence is status, redirect with `next`, sign in rendered in both languages, hashed static
  files served. Authenticated pages are verified on the production replica (production equivalent) and listed with a
  short check the owner can run with their own account.

## 9. Gates added after the independent review

- Experience gate: a check loads every live experience of the replica in Arabic and English and asserts the mounted
  parts equal the stored parts that are not retired, with no console error.
- States: a synthetic data script produces the home, result and certificate check states for screenshots and tests.
- Accessibility: a checklist by WCAG 2.2 criterion with its test method (axe, keyboard script, forced colours emulation,
  focus not obscured under the sticky bars, text spacing, accessible authentication on the code pages).
