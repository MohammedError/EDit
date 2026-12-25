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
| Studio for non-technical authors, preview, review checks, versions | Done | `/studio/`; the browser suite for it is out of date (below) |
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
| Employee portraits pipeline | Implemented, no data | Consent manifest, approval, originals kept, bounded steps, 6 tests; 0 portraits |
| Human Mosaic | Partial | The welcome gate takes approved public portraits; nothing to show until portraits exist |
| People of EVE'S ARTS | Decided not to build as a directory (D2) | A public directory is a privacy risk; the human presence is the portraits in the gate once consented |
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
| CI workflow on GitHub | Blocked | `.github/workflows/ci.yml` waits on local branch `ci/workflow-pending` for a GitHub token with the workflow scope |
| Browser suites (`e2e/`) | Out of date since the 23 December redesign | They fail on `b13458c` too (before today's work), on selectors of the old Studio; real-browser checks are done by hand meanwhile |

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

## Waiting for the owner

1. A portrait export with a consent manifest, if portraits are wanted.
2. The workflow scope on the GitHub token, for CI.
3. Archiving the finished content session, after which its worktree `C:\Projects\EDit-content-engine` and branch
   `content-engine/phase-1` can be removed (merged).
