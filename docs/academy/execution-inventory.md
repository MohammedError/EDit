# Execution inventory (25 December 2026)

Every commitment found in the project's history, decision records, pull requests, branches, code and live site, with
its real status and evidence. Built for the owner's master execution directive of 25 December 2026. Statuses:
**Done** (implemented and verified), **Implemented** (code exists, some verification still open), **Partial**,
**Decided not to build** (with the reason), **Blocked** (a real external dependency), **Open** (not started).

## Courses

| Commitment | Status | Evidence |
|---|---|---|
| Security Awareness redesign | Done, live v5 | MohammedError/EDit#5, `docs/academy/production/security-awareness-v2/publication.md` |
| Work Devices redesign | Done, live v2 | MohammedError/EDit#4 |
| Marketing Basics redesign | Done, live v3 | MohammedError/EDit#6, the one completed learner and certificate untouched |
| AI at Work redesign | Done, live v2 | MohammedError/EDit#7 |
| Customer Service, Workplace Technology | Retired, not a commitment | Kept as content history (`docs/academy/closing-audit.md`); Marketing Basics replaced the customer service course at the final launch (`docs/academy/24-launch-course-sources.md`) |
| Painted cues in the four courses | Done, live | 88 cues, added in place on 25 December and verified: Security Awareness v6 (25), Marketing Basics v4 (22), Work Devices v3 (22), AI at Work v3 (19). Every unfinished learner moved with progress unchanged; the completed learner stays on Marketing Basics v2 with the one certificate |

## Learning platform

| Commitment | Status | Evidence |
|---|---|---|
| Structure: Academy, courses, modules, lessons, activities, assessment, completion rules | Done | `apps/courses`, live since 22 December |
| Studio for non-technical authors, preview, review checks, versions | Done | `/studio/`; covered end to end by the browser suites (below) |
| Self-registration, 6-digit email codes, one Administrator, employee-only defaults | Done | `apps/accounts`, live since 24 December |
| Near-mark spaced retakes | Done | MohammedError/EDit#3, `docs/academy/production/retakes.md` |
| Certificates with a public check page and email | Done | live since 22 December |
| Painted cue (decision D8) | Done, live | MohammedError/EDit#14, deployed 25 December from `5c4a800` (image `842209289a7a`, rollback `academy-app:before-painted-cue`); 18 tests; browser check on a local copy; live check below |

## Experience initiatives

| Initiative | Status | Evidence |
|---|---|---|
| Welcome before registration | Done, live | MohammedError/EDit#8 and #9, verified live 25 December |
| Personal journey | Done, live | MohammedError/EDit#11, 32 tests, verified live (`docs/academy/experience/verification.md`) |
| Presence | Done, live, privacy rule revised | Shown only with at least 5 colleagues learning and 5 not; nothing shows at the current four employees (D4) |
| Joined count | Done, live | Said from 10, current colleagues only |
| Motion (Scenes) | Implemented, live | MohammedError/EDit#8; open checks: a regular Chrome, Firefox, a real phone, a screen reader (`docs/academy/visual/validation.md`) |
| Employee portraits pipeline | Implemented, waiting for photographs | Consent manifest, approval, originals kept, bounded steps; 8 tests; runbook `docs/academy/experience/portraits-runbook.md`; integration checked locally with synthetic pictures, never faces |
| Human Mosaic | Implemented, waiting for photographs | The welcome gate takes approved public portraits in its places; checked locally with synthetic pictures (three took the top row) |
| People of EVE'S ARTS | Implemented, waiting for photographs | Not a directory (D2): "The people of EVES ARTS" band on the learner's home, approved academy or public portraits, faces only, no names, never one's own, nothing below five (D5); 2 tests; checked locally |
| Snipe-IT | Blocked by rule | The project never connects to company systems (`CLAUDE.md`); photographs come only from an export the Administrator provides with consent |
| Command palette | Partial by decision | Ctrl+K exists in the Studio editor (`static/studio/js/finder.js`); for learners it waits for about twenty courses (D7) |
| Universal search, notification inbox, offline lessons, comments | Decided not now (D7) | Scale and integrity reasons recorded in D7 |
| 3D, WebGL, physics interactions, leaderboards, AI assistance | Decided not to build (D7) | No learning job, phone cost, or the owner's rules |
| Finishing moment on the result page, painting on the review page (doc 16) | Open, lower priority | Ideas only; the painted cue came first as the one with a learning job |

## Operations

| Commitment | Status | Evidence |
|---|---|---|
| Backups, encrypted off-machine copies, restore drill | Done | doc 18 section 5 |
| Safe watcher and one release command | Implemented, merged | MohammedError/EDit#13: starts only what is missing (never migrates or recreates), stands aside during releases and restores, `deploy`, `monitor`, `-Once -DryRun`; 9 guard tests; a dry run against live changed nothing |
| Watcher running | Done | Started through its own task on 25 December after the owner's approval (the safe version of MohammedError/EDit#13 and #17). First round: every check answered (permanent address, fallback tunnel, email links, entry page), nothing started, no link moved, nothing published, web untouched. It starts again at every sign-in and brings Docker Desktop up |
| Release of the painted cue | Done | First run of `academy.ps1 deploy` stopped at the build (Windows PowerShell 5.1 turned Docker's progress line into an error under redirection); nothing went live, `academy-app:current` was pointed back at the running image, and MohammedError/EDit#17 fixed it with a test that runs the real functions in PowerShell. The second run: backup `academy-deploy-20261224-210623.dump`, empty migration plan, no migration applied, web and worker healthy, lock removed |
| CI workflow on GitHub | Blocked, one owner action | Workflow ready on local branch `ci/github-actions` (`40c8876`), every step run locally against PostgreSQL 17 (deployment check clean, 731 tests). GitHub refuses the push: "refusing to allow an OAuth App to create or update workflow `.github/workflows/ci.yml` without `workflow` scope". The gh token has `repo`, `gist`, `read:org`, `admin:public_key`. Owner action: run `gh auth refresh -h github.com -s workflow` on this PC and approve in the browser; then the branch is pushed and merged. A new SSH key or other credential to get around it was rejected on purpose |
| Browser suites (`e2e/`) | Done | Rebuilt for the redesign (MohammedError/EDit#21 and the validation pass): 22 tests pass in Edge 159 and in Chrome 158, both languages, axe scans at four sizes. The two Pause suites belong to the retired product and its stack and are not run |

## The in-place cue update

The course builder rebuilds a next version with new block identities, which would reset a moved learner's progress.
The cues are therefore added to the existing draft blocks through the Studio service, then published and learners
moved: same blocks, and the cue is not part of a block's fingerprint, so every visit, answer and attempt is kept. The
script refuses to write when the draft differs from the published version. It was rehearsed on a local throwaway copy
on Work Devices: version 3, 22 cues in both languages, the moved learner's progress unchanged.

**Live, 25 December:** Security Awareness, version 6: 25 cues written, 25 in the version and 25 in English; its one
unfinished learner moved with progress unchanged (the script asserts it). Checked in a rolled-back transaction: no cue
on the page before an answer; after a wrong practice answer the Arabic and the English phrases; a scored question still
open shows none. Records identical before and after except one new course version (12 to 13): users 6, enrolments 4,
attempts 8, lesson visits 14, certificates 1.

**Live, the other three, 25 December (after the owner's approval):** Work Devices version 3 (22 cues, no learners),
Marketing Basics version 4 (22 cues; its two unfinished learners moved with progress unchanged, the completed one
untouched on version 2), AI at Work version 3 (19 cues, no learners). Checked in a rolled-back transaction: in each of
the four courses a wrong answer to the first cued practice question returns its phrase in Arabic and in English.
Records identical except the course versions (13 to 16).

## Not verifiable from here

- A real phone and a screen reader (NVDA or VoiceOver) across the product.
- Outlook and Apple Mail rendering of the emails.
- Firefox.

## Second completion pass (25 December 2026, later)

**Found by the rebuilt browser suites, and fixed**
- Moving unfinished learners to a new version had no way in from the interface (the training pages are hidden by the
  console focus): the availability step now shows how many are behind and moves them after a confirmation.
- The author saw no numbers anywhere: the counts (started, completed, passed, never names) are back in the approval step.
- The Studio's logo link had no accessible name on a phone; the English sign-in page scrolled sideways on a phone; the
  footer line of every email failed colour contrast; Chrome 158 reported a policy violation while reading pasted markup
  with an event handler (nothing ran; handlers and media are now removed before the editor reads a paste).

**Content production session:** every course it committed is live and verified (above). Its worktree and branch, fully
merged, were removed. The session itself could not be archived from here: the app keeps it because it is pinned or
open, so the owner archives it from the sidebar. Its open "internal gaps" (`docs/academy/production/corrections.md`)
each need a company document; every course already sends the employee to "the way your company approves", so none
blocks anything.

**Released 25 December 2026** with `academy.ps1 deploy before-completion-pass` from `1df92d6`: backup
`academy-deploy-20261224-223720.dump`, empty migration plan, web and worker healthy, records identical before and after
(users 6, enrolments 4, attempts 8, visits 14, certificates 1, course versions 16). Checked live: the fixed styles and
scripts served, the availability state reporting who is behind (nobody: every learner is on the newest version), the
new email footer colour, no portrait shown because none exist, every page answering.

**The watcher during that release:** its log showed `starting: web` at 22:37:42. A round that began just before the
release saw web briefly absent while the release recreated it, because docker answered slowly during the build. Its
flags (`--no-recreate --no-deps`) kept it harmless, but it must not act at all during a release: since
MohammedError/EDit#23 a service is started only when it was missing a round ago too, and the lock is checked again
right before anything is done. A guard test keeps both. The running watcher is restarted through its task to load it.

## Validation: done here, and what needs a device or account

| Check | Status | How |
|---|---|---|
| Studio, learner journey, refinements, account pages | Done | Browser suites in Edge 159 and Chrome 158, Arabic and English |
| Accessibility (automated) | Done | axe WCAG 2.2 A and AA plus best practice on every screen, four sizes, both languages |
| Phone layout | Done by emulation | 390 by 844 and other sizes in the suites, and the app's browser; not a real device |
| Lesson page turn (view transition) | Done | Edge: revealed through a transition with motion welcome, none with less motion |
| Emails | Done for rendering | All 26 messages, both languages, at 720 and 375 wide, axe, pictures loading, code messages without links; acceptance by the provider in the outbox |
| Email delivery events | Not verifiable here | Brevo's per-message API (v4) is not enabled for the account; inbox delivery to Gmail and Outlook was verified by hand on 23 and 24 December |
| A real phone (Android, iPhone) | Needs a device | Not available here |
| A screen reader | Needs a person | Narrator exists on this PC but its speech cannot be heard or recorded here; NVDA is not installed |
| Firefox, Safari | Needs a download or a Mac | Neither is installed; Playwright's Firefox and WebKit would need a download approved by the owner |
| Outlook, Apple Mail rendering | Needs the owner's mailboxes | The new Outlook app is installed but signing in to a mailbox is the owner's to do |

## Waiting for the owner

1. The `workflow` scope on the GitHub token (one command, above), for CI on GitHub.
2. A portrait export with a consent manifest (`docs/academy/experience/portraits-runbook.md`), if portraits are wanted.
3. Archiving the finished content session from the sidebar.
4. Company documents for the internal gaps in `docs/academy/production/corrections.md`, if and when they exist.
5. Real-device, screen-reader and mail-client checks, which need a device, a person or the owner's mailboxes.
