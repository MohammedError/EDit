# Execution inventory (25 December 2026)

Every commitment found in the project's history, decision records, pull requests, branches, code and live site, with
its real status and evidence. Built for the owner's master execution directive of 25 December 2026. Statuses:
**Done** (implemented and verified), **Implemented** (code exists, some verification still open), **Partial**,
**Decided not to build** (with the reason), **Blocked** (a real external dependency), **Open** (not started).

## Courses

| Commitment | Status | Evidence |
|---|---|---|
| Security Awareness redesign | Done, live (v6 with cues) | MohammedError/EDit#5, `docs/academy/production/security-awareness-v2/publication.md` |
| Work Devices redesign | Done, live (v3 with cues) | MohammedError/EDit#4 |
| Marketing Basics redesign | Done, live (v4 with cues) | MohammedError/EDit#6, the one completed learner and certificate untouched |
| AI at Work redesign | Done, live (v3 with cues) | MohammedError/EDit#7 |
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
| Motion (Scenes) | Implemented, live | MohammedError/EDit#8; the page turn seen in the installed Edge and Chrome, also on an emulated touch phone with no error; still open: Firefox, Safari, a real phone, a screen reader (`docs/academy/visual/validation.md`) |
| Employee portraits pipeline | Implemented and tested, waiting for photographs and consent | Grain and orientation measured, a verdict per photograph (ready, improved, needs a better original), approval refused for a photograph that needs a better original, a database-free preview with before and after pictures, portraits cached five minutes at most; 16 unit tests. Earlier: consent manifest, originals kept, bounded steps; approval refused without consent to be shown or a consent note; a changed consent needs approving again; approvals, withdrawals and consent changes in the audit log; 11 unit tests and a browser test with synthetic gradients (never faces); the exact import line dry-run against the live stack with a row matching nobody (nothing stored); runbook `docs/academy/experience/portraits-runbook.md` |
| Human Mosaic | Implemented and tested, waiting for photographs | The welcome gate takes approved public portraits in its places; the browser test shows only the public ones to a visitor, every picture loading, no names, accessibility scan clean |
| People of EVE'S ARTS | Implemented and tested, waiting for photographs | Not a directory (D2): "The people of EVES ARTS" band on the learner's home, approved academy or public portraits, faces only, no names, never one's own, nothing below five (D5); unit tests, and the browser test in both languages and on a phone |
| Snipe-IT | Blocked by rule, owner decision needed | `CLAUDE.md` line 5 forbids using any company system, reading included (analysis in D5). Not connected; no existing access found on this PC without opening Snipe-IT, which the rule forbids (D5, 25 December). The draft also reads a JSON user list in Snipe-IT's shape. An export the owner makes as an authorised user does not conflict, and the intake is ready for it: `--preview` (nothing stored), `--draft-manifest` from file names or a Snipe-IT style mapping (every row hidden), then consent, import and approval |
| Command palette | Partial by decision | Ctrl+K exists in the Studio editor (`static/studio/js/finder.js`); for learners it waits for about twenty courses (D7) |
| Universal search, notification inbox, offline lessons, comments | Decided not now (D7) | Scale and integrity reasons recorded in D7 |
| 3D, WebGL, physics interactions, leaderboards, AI assistance | Decided not to build (D7) | No learning job, phone cost, or the owner's rules |
| Finishing moment on the result page, painting on the review page (doc 16) | Open, lower priority | Ideas only; the painted cue came first as the one with a learning job |

## Operations

| Commitment | Status | Evidence |
|---|---|---|
| Backups, encrypted off-machine copies, restore drill | Done | doc 18 section 5 |
| Safe watcher and one release command | Done | MohammedError/EDit#13, #17 and #23: starts only what stays missing for two rounds (never migrates, builds or recreates), stands aside while `build/academy.deploying` exists (held by `deploy` and `restore`) and checks it again right before acting; 12 guard tests |
| Watcher running | Done | Runs through its task from `C:\Projects\EDit\deploy\academy\academy.ps1`. Restarted at 22:43 on 25 December after MohammedError/EDit#23 reached that checkout (22:41), so it runs the race fix. Tested live at 22:54: with the lock present it logged "standing aside", and after removal "back after standing aside". That checkout stays on `phase-1/foundation`: branch work happens in a separate worktree, because the task loads the script from there whenever it restarts |
| Release of the painted cue | Done | First run of `academy.ps1 deploy` stopped at the build (Windows PowerShell 5.1 turned Docker's progress line into an error under redirection); nothing went live, `academy-app:current` was pointed back at the running image, and MohammedError/EDit#17 fixed it with a test that runs the real functions in PowerShell. The second run: backup `academy-deploy-20261224-210623.dump`, empty migration plan, no migration applied, web and worker healthy, lock removed |
| CI workflow on GitHub | Done, running | `.github/workflows/ci.yml` (MohammedError/EDit#29), on every push to phase-1/foundation and every pull request, ubuntu-24.04 with PostgreSQL 17: translations, migrations check, the lint of the four live programs, the production deployment check, the unit suite. Unblocked on 25 December: the owner approved, the `workflow` scope was authorised in the built-in browser and confirmed by the owner in GitHub Mobile. First run (pull request, run 51753015448): success, 743 passed and 1 skipped (the test that needs Windows PowerShell), deployment check without issues, no missing migration. On the main branch after the merge (run 51753685413): success. The next pull request (MohammedError/EDit#30, run 51753758457): success, 745 passed |
| Browser suites (`e2e/`) | Done | 28 tests pass in the installed Microsoft Edge 159.0.4402.78 and the same 28 in the installed Google Chrome 158.0.8127.108 (Playwright's bundled Chromium is not installed). Every run ends with a `browser:` line naming which. The 20 tests of the two Pause suites cover the retired public journey, whose API is closed on the academy (`deploy/academy/Caddyfile`); they are kept and skipped with that reason unless `E2E_PAUSE=1` |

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

## Second completion pass (25 December 2026, later)

**Found by the rebuilt browser suites, and fixed**
- Moving unfinished learners to a new version had no way in from the interface (the training pages are hidden by the
  console focus): the availability step now shows how many are behind and moves them after a confirmation.
- The author saw no numbers anywhere: the counts (started, completed, passed, never names) are back in the approval step.
- The Studio's logo link had no accessible name on a phone; the English sign-in page scrolled sideways on a phone; the
  footer line of every email failed colour contrast; Chrome 158 reported a policy violation while reading pasted markup
  with an event handler (nothing ran; handlers and media are now removed before the editor reads a paste).

**Content production session:** every course it committed is live and verified (above). All five commits of its final
report (`d3654b6`, `9936f00`, `3c5ecdf`, `151cce0`, `b5e3603`) and every tip its branch ever had are in main. No
worktree, stash or other branch holds anything of it. The two checks it asked the parent to make before publishing
(AI at Work questions ت1, ت4, ت5 and ت6; Marketing question ت1) are covered by the independent acceptance checks in
`docs/academy/production/ai-at-work-v2/acceptance-check.md` and `marketing-basics-v2/acceptance-check.md`. Its full
transcript was exported on 25 December to the owner's Downloads folder (`session-export-1798183352852.zip`, 56 MB,
local only). The session itself is idle and kept: the app refused to archive it from here, and it is not
force-closed. Its open "internal gaps" (`docs/academy/production/corrections.md`) each need a company document. Every
course already sends the employee to "the way your company approves", so none blocks anything.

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

## Closure pass (25 December 2026, last)

**Production and the watcher reconciled.** Between the release (`1df92d6`) and main (`fea716e`) only the release
script, a test and this file changed; no application file. Every one of the 378 application files in the running web
container was compared with main: all identical, three migrations differing only in line endings. The watcher runs
the race fix and stood aside under a live lock test (above).

**Found by the new checks, and fixed**
- The Studio sign-in in the browser suites passed even when the sign-in was refused (a refused sign-in also stays at
  `/studio/`): it now asserts the sign-in form is gone.
- At 320 pixels the Studio's three tabs pushed the page sideways in English: tighter sides on a phone, a long name wraps.
- In Windows high contrast the new course field, the editor's titles and the writing area showed no focus: an outline
  in the system's highlight colour in that mode only. The test was run without the fix to see it fail first.
- Portrait approval did not look at consent: approval now refuses a portrait whose consent is `hidden` or has no
  consent note, a changed consent clears approval, and approvals, withdrawals and consent changes are audited.

**Released 25 December 2026** with `academy.ps1 deploy before-closure-pass` from `98ea103`
(MohammedError/EDit#25): backup `academy-deploy-20261224-233539.dump`, no migration, web and worker healthy, lock
removed, records identical before and after (users 6, enrolments 4, attempts 8, visits 14, certificates 1, course
versions 16, portraits 0). All 378 application files in the running container match `98ea103`. Served live: the high
contrast rule in the token styles, the wrapping Studio tabs, the consent-bound approval; every public page answers, and
the retired API stays closed (404). The release fell between two watcher rounds (round ended 23:35:21, backup 23:35:40,
web started 23:36:02, next round about 23:36:21 with the lock gone), so the watcher had nothing to stand aside from and
did nothing. Rollback: `academy-app:before-closure-pass`.

**Portrait quality, released 25 December 2026** with `academy.ps1 deploy before-portrait-quality` from `f0a3ecd`
(MohammedError/EDit#27): backup `academy-deploy-20261224-235706.dump`, no migration, records identical (portraits 0),
all 378 application files in the running container match `f0a3ecd`, and `prepare_portraits --preview` is present in
production. The release again fell between two watcher rounds (round ended 23:56:52, web started 23:57:30, next round
about 23:57:52); the watcher took no action.

**GitHub, the same day:** the built-in browser was signed in to GitHub as MohammedError and reached the device
authorization page for `gh auth refresh -h github.com -s workflow`, but auto mode refused to type the device code
there ("Unauthorized Access"). The refresh was stopped; the token still has no `workflow` scope.

**Portrait intake, released 25 December 2026** with `academy.ps1 deploy before-portrait-intake` from `fd09a8f`
(MohammedError/EDit#30): backup `academy-deploy-20261225-002100.dump`, no migration, records identical (portraits 0),
all 378 application files in the running container match `fd09a8f`. On the live stack, `--draft-manifest` with one
synthetic picture named by an address that matches nobody: 0 matched, the picture listed as matching no record, the
other file listed as not named by an address, the four current employees listed as without a photograph, nothing
stored. A watcher round overlapped the release (about 00:20:30 to 00:24:09) and took no action.

**JSON user lists, released 25 December 2026** with `academy.ps1 deploy before-json-mapping` from `4f125bf`
(MohammedError/EDit#32, GitHub run green): backup `academy-deploy-20261225-005744.dump`, no migration, records identical,
all 378 application files in the running container match `4f125bf`.

## The learning experience initiative (owner's directive of 25 December 2026)

The owner took the four courses as an employee and found the lesson itself still. Research, decisions and the order of
work: `docs/academy/experience-research.md`. Milestones, each tested, merged through GitHub Actions and released:

| Milestone | What the employee gets | Release |
|---|---|---|
| Motion language of the lesson (`docs/academy/visual/learning-motion.md`) | Arrival, a lesson bar that keeps the place and fills with every answer, scenes rising into view with the reading, situations framed as scenes, steps drawn by the reading, a ring choice and a button that stands up, the answer told in one sequence (verdict, choice, the deciding words meeting the situation, explanation), a ring on the way on | MohammedError/EDit#34, `3ea1eaf`, rollback `academy-app:before-lesson-motion` |
| Practising a procedure | Under every numbered steps block of three or more, the steps rebuilt from memory: shuffled, chosen one by one, checked, the right order shown again; ten blocks in three of the four courses | MohammedError/EDit#35, `6d4212b`, rollback `academy-app:before-procedure-practice` |
| Branching scenarios | A new experience type: authored in the Studio (scenes, decisions, consequences, outcomes, with publishing checks), played one scene at a time with consequences, an outcome and the path taken | MohammedError/EDit#36, `a8fcda6`, rollback `academy-app:before-scenarios` |
| One lesson transformed: the channel map (`docs/academy/experience/verification-lab.md`) | Security Awareness lesson 2, real and formal verification, with every word, question and record kept: an explorable model of who controls each check follows the lesson; the lesson's own answers are drawn as their routes with their own feedback; both ways of checking explored after the notices; the rule settles the model | MohammedError/EDit#38, `39b699e`, rollback `academy-app:before-channel-map`; migrations 0014 (a new table) and 0015 (attaches the map to this lesson only, in its exact shape) applied after the backup `academy-deploy-20261225-040829.dump`; learner records identical; the map fits version 6 in Arabic and English |
| Designed experiences for every lesson, authored in the Creation Center (`docs/academy/experience/system.md`) | A registry of parts over each lesson's own blocks: path of decisions, details explorer, channel map; built under each lesson in the Studio without code, previewed as a draft, published by whoever may publish courses; 28 lessons attached | MohammedError/EDit#40, `5ea81a5`, rollback `academy-app:before-designed-experiences`; migrations 0016 and 0017 after the backup `academy-deploy-20261225-052305.dump`; learner records identical; 56 render checks clean |
| Course creation in exactly five steps (`docs/academy/studio/five-steps.md`) | The course, lessons, completion and passing, review and preview, publish and share; name and goal are all step 1 needs; pass mark prefilled at 75; 9 steps and 32 actions became 5 and 28 | MohammedError/EDit#41, `ede8b25`, rollback `academy-app:before-five-steps`; backup `academy-deploy-20261225-061423.dump`; no migrations; learner records identical |
| The card and the draft, every lesson's objective (`docs/academy/experience/lessons.md`) | Security Awareness gains its pause and check card, growing rule by rule over lessons 1 to 7; Marketing Basics shows three drafts corrected by the right wording; 30 lessons with an experience, 2 conventional | MohammedError/EDit#42, `5a9f362`, rollback `academy-app:before-card-and-draft`; migration 0018 after the backup `academy-deploy-20261225-075931.dump`; learner records identical; 60 render checks clean; 443 files equal to main; the four courses replayed from production in Edge and Chrome, passed with certificates and emails |
| The creative refoundation (`docs/academy/refoundation/`) | A new identity across every screen (white ground, Rubik for actions, Markazi Text and Newsreader for the story, Plex Mono for measures, a night stage for occasions); the employee platform, entry, welcome, errors and certificate check rebuilt; the lesson as a designed sequence (lead, decision points, predict then reveal, closing); the Creation Center's five steps as a numbered rail and a sheet that looks like the lesson; three experience layers retired in code, four restyled; v3 of the four courses written, reviewed and claims checked, waiting for the owner to publish | MohammedError/EDit#44, `11828de`, rollback `academy-app:before-refoundation`, backup `academy-deploy-20261226-040543.dump`, no migration; record counts and the 30 experience rows identical before and after; 93 production pages rendered in a rolled back check with the one certificate verified; 439 files equal to main; unit 793, browser 45 in Edge 159 and 45 in Chrome 158, CI green |

Every release: backup first, records identical before and after, every application file in the running container equal
to the merged main, the watcher standing aside or not needing to. Only the channel map carried migrations (a new table
and its configuration row). On the way it fixed a live accessibility defect: every notice was an identical "تنبيه"
landmark, so a lesson with several notices had several identical landmarks; notices are now notes.

**Measured on the four courses (local copy):** scroll linked moves per lesson 0 before and 11 to 16 after; median frame
16.7 ms while scrolling, no frame over 50 ms, layout shift 0; reduced motion 0 animations; keyboard alone, a touch
phone, 320 pixels and high contrast covered by the browser suites (33 tests in Edge 159 and in Chrome 158).

**How each course benefits now:** all four get the lesson language and the decision scenes; Security Awareness,
Marketing Basics and Work Devices get the procedure practice (4, 4 and 2 steps blocks); AI at Work has no numbered
steps. No course has a branching scenario yet: writing one is course content, which comes from approved sources
through the course production process, and only the owner publishes a new version.

**Not done, by decision or rule:** AI features inside the product (`CLAUDE.md`), video (`CLAUDE.md`), 3D and WebGL (no
learning job), gamification (D7). **Next, each with its own decision:** the scenario as a scored activity (it touches
assessment), learning events beyond the existing answer records, explorable diagrams, audio.

## Validation: done here, and what needs a device or account

| Check | Status | How |
|---|---|---|
| Browsers used | Two installed browsers | Microsoft Edge 159.0.4402.78 and Google Chrome 158.0.8127.108, driven by Playwright without a window. Not Playwright's bundled Chromium, which is not installed |
| Studio, learner journey, refinements, account pages | Done | Browser suites in both browsers, Arabic and English |
| Accessibility (automated) | Done | axe WCAG 2.2 A and AA plus best practice on every screen, four sizes, both languages |
| Keyboard alone | Done | A lesson answered and moved through with Tab, the arrows, Enter and Space, the focus visible at every stop |
| Phone | Done by emulation | 390 by 844 and other sizes; a touch phone (touch events, coarse pointer, 3x density) taking a lesson by tapping; not a real device |
| Reflow at 320 pixels (400 percent zoom) | Done | Signed out, as a learner and as an author, both languages. It found the Studio tabs overflowing in English at 320, fixed |
| Windows high contrast | Done by emulation | Every control keeps an edge and every focus an outline. It found the new course field, the editor's titles and the writing area showing focus only with a colour or a shadow, fixed for that mode |
| Lesson page turn (view transition) | Done | Both browsers: revealed through a transition with motion welcome, none with less motion, and on a touch phone with no error |
| Portraits | Done with synthetic pictures | The band and the welcome drawn in both browsers with gradients, never faces |
| Emails | Done for rendering | All 26 messages, both languages, at 720 and 375 wide, axe, pictures loading, code messages without links; acceptance by the provider in the outbox |
| Email delivery events | Not verifiable here | Brevo's per-message API (v4) is not enabled for the account; inbox delivery to Gmail and Outlook was verified by hand on 23 and 24 December |
| A real phone (Android, iPhone) | Needs a device | Not available here |
| A screen reader | Needs a person | Narrator exists on this PC but its speech cannot be heard or recorded here; NVDA is not installed |
| Firefox | Needs a download | Not installed. Playwright's Firefox build (`.venv\Scripts\python -m playwright install firefox`, from Microsoft's Playwright download servers) would run the same suites once the owner approves the download |
| Safari | Needs a Mac or an iPhone | Not available on Windows. Playwright's WebKit build is close to Safari but is not Safari |
| Outlook, Apple Mail rendering | Needs the owner's mailboxes | The new Outlook app is installed but signing in to a mailbox is the owner's to do |

## Waiting for the owner

1. Snipe-IT: decide the route for the photographs (D5). An export made as an authorised user needs no change to any
   rule; a direct connection needs the rule in `CLAUDE.md` changed and the company's permission.
2. The photographs, then each employee's consent in the drafted manifest (`docs/academy/experience/portraits-runbook.md`).
3. Archiving the finished content session from the sidebar, when the owner wants (its evidence is in main and its
   transcript in Downloads).
4. Company documents for the internal gaps in `docs/academy/production/corrections.md`, if and when they exist.
5. Approval to download Playwright's Firefox, if Firefox should be checked here.
6. Real-device, screen-reader and mail-client checks, which need a device, a person or the owner's mailboxes.
