# Creative refoundation execution record

The single durable state of the creative refoundation. Read it first after any interruption, then check the
repository, `git status` and the branch before trusting it. Keep it short and current.

## Objective

Rethink and rebuild the whole academy (employee platform, Creation Center, the four courses, design identity, motion)
from the owner's directive "The final creative refoundation", its "Execution excellence protocol" and the HTB Academy
reference (all 25 December 2026). Deliver it deployed and verified, with two verified links and one final report.

## Fixed constraints (from CLAUDE.md and the directive)

- No punctuation, symbols, emoji or tashkeel in visible text, both languages. EVES ARTS. No English contractions.
- No invented content. Company facts only from approved documents. Assessments keep their objective and meaning.
- No AI features. No video. No new outside services. CSP self only (no CDN, no outside fonts).
- Data: never delete or alter employee accounts, progress, attempts, certificates, audit records or published versions.
- Course versions never change. Rewritten courses are built into the local database only; loading them into the live
  database needs the owner's explicit exception to CLAUDE.md, and the owner alone confirms the checks and publishes.
- Release workflow: backup, rollback tag, verify, CI green. The main checkout stays on `phase-1/foundation`.
- 8 GB memory: never the dev and preview Docker stacks together. Never sign in to production with a password.

## Authorisation recorded

Directive steps 16 to 19: "Integrate changes. Back up production. Deploy. Verify production." and the earlier
"كمل الدمج والنشر بعد ما تنجح الفحوصات". Covers commit, push, PR, merge and deploy of the code with zero migrations.

## Where the work happens

- Worktree `C:\Projects\EDit-refound`, branch `refoundation/creative` from `3aa77e8`; first commit `998fbfc`.
- Local replica: published content exported read only from production (no people or records) into SQLite with
  synthetic users; scripts in `scripts/replica/`. v3 of Security, Marketing and Devices built and published there only.

## State by phase

| Phase | State |
|---|---|
| Research (design, learning and editorial, authoring and motion, app audit, content audit, HTB Academy) | done, `research/` |
| Direction, quality bar, plan, independent plan review | done; findings folded into `creative-direction.md` 11 and 12 and `plan.md` 8 and 9 |
| Foundation, employee platform, entry, welcome, errors, certificate check | done |
| Creation Center | done: five step rail, white page, serif step titles, writing in the reading serif, card on the night stage |
| Reveal, experiences (three retired in code, four restyled, retired parts carried through save and publish) | done |
| Courses v3 | all four written, blind reviewed (A and B), revised, claims checked and fixed; Security second review accepted |
| Independent gates | plan review, visual gate (`review-visual-gate.md`), code gate (`review-code-gate.md`); critical and high findings fixed |
| Tests | unit 793; browser 45 in Edge 159 and 45 in Chrome 158; reveal in 21 v3 lessons; experience gate 64 pages |
| Release | done: #44 merged as `11828de`, deployed with rollback `academy-app:before-refoundation` and backup `academy-deploy-20261226-040543.dump`, verified in production |

## Decisions (with reasons in the direction and the reviews)

White ground and Rubik kept from the 20 December record; serif for the story, mono for measures; night stage only for
occasions; no data migration; certificate PDF and emails unchanged in this release; HTB principles applied where they
fit (see `research/htb-academy.md`), sign up flow and per field sign in errors deliberately not copied.

## Verification log

| Claim | Class | Evidence |
|---|---|---|
| Unit suite green after the redesign | automated | full run, no failure lines |
| Every live experience mounts | production equivalent | experience gate on the replica |
| Every static reference in the production manifest | automated | `scripts/check_static_references.py` after collectstatic with production settings |
| Contrast of every token pair incl. night stage | automated | `scripts/build_design_rationale.py` refuses a pair below its threshold |

## Final pass (26 December 2026, branch `refoundation/final`)

The owner asked for one last walk through the whole product and for the four rewritten courses to be properly prepared
in the Creation Center; "I trust your judgment on the remaining decisions" answered the open question above, read as
approval to load v3 into the live database as drafts, never to publish them.

What the walk found and changed:

| Found | Change |
|---|---|
| A wrong answer showed the navy "chosen" style, not the red "wrong" one | mark rules outrank the chosen rule (`learn.css`), asserted in `e2e/test_motion.py` |
| A completed course was listed again in the library | the library excludes completed courses; a finished library says so (`lib_all_done`), unit test added |
| The publish and share step showed every option at once | due date and note fold under one line; once a course is available, making it available another way folds too |
| The Arabic verdict and file size line used the mono face | added to the Arabic exception list with the other labels |
| The card's new entry was bold throughout | only the rule, its last line, is bold |
| Emails kept 8 to 14 px corners and a pill label | 2 px corners and a red ruled label, as in the product |

The v3 experiences, authored through the Creation Center operations by `scripts/replica/prepare_v3_experiences.py`:
the growing card on Security lessons 1 to 7; five of the eight channel maps the owner approved in v2, carried only where
v3 kept the question word for word (same situation, same answers under the same keys), so their routes and channel names
still hold; and the improving draft on every Marketing practice draft. The three other v2 maps sat on questions the
rewrite replaced, and the one comparison needed two notices in a lesson, which v3 no longer has; neither is re-invented.
Devices and AI had only retired kinds in v2 and gain nothing. 13 lessons, 34 parts; experience gate 64 pages, 0 failures.

Loading: `scripts/replica/load_v3_drafts.py` refuses unless every draft equals its last published version, builds the
four drafts with `NEXT_VERSION`, authors the experiences and checks that no existing experience or version changed, all
in one transaction. Rehearsed on a fresh copy of production course content: drafts equal, four built, 13 experiences
added, 30 existing unchanged, 16 versions unchanged, every count identical, a second run refused, the drafts invisible to
employees (the course page links the 9 published lessons and none of the draft) and visible in the author preview.

Released and loaded (production):

- MohammedError/EDit#46 merged as `c24b33f`; `academy.ps1 deploy before-final-pass` (backup
  `academy-deploy-20261226-053350.dump`, no migrations); all 439 application files in the container equal `c24b33f`.
- v3 loaded after a fresh backup (`academy-manual-20261226-053836.dump`): the four drafts equal their last versions, four
  built, 13 experiences added, the 30 existing experiences and 16 versions unchanged.
- Records identical before the deploy, after it and after the load: users 6, employees 4, enrolments 6, completed 1,
  passed 1, attempts 12, records 9, visits 19, certificates 1, versions 16, library 4, portraits 0.
- Every draft shares no lesson with its published version, and its only review item is the owner's six checks.
- 93 pages rendered and the one certificate verified, in a rolled back transaction. 68 draft previews in both languages
  delivered all 34 experience parts, also rolled back.
- Unit 794. Browser 45 of 45 in Edge 159 and in Chrome 158. CI green on #46.

## Final polish (26 December 2026, branch `polish/final`)

What was built and why: `final-polish.md`. Research: `research/final-polish.md`.

| Check | Class | Result |
|---|---|---|
| Unit suite | automated | 633 passed (613 after the cleanup removed about 190 tests of retired systems, plus 20 new) |
| Browser suites, Edge 159 and Chrome 158 | automated | RESULTS_PENDING |
| Themes and unveiling in a browser (both languages, phones at 320 and 390, axe in both themes, reduced motion, dark device without a choice) | automated | `e2e/test_polish.py`, 7 cases, Edge and Chrome |
| Creation Center in dark | local | axe on nine pages including all five steps and the preview: no violation |
| Certificate email | local | rendered from a real certificate in both languages, light and dark, 700 and 390 pixels; 11 KB HTML; plain text complete |
| Independent code review | agent | no critical or high; every medium and low fixed or recorded below |
| Independent visual review | agent | 12 findings; fixed except the two below |

Not changed, on purpose: the official logo artwork reads EVE'S ARTS with its apostrophe (the logo is the owner's
artwork, used as an image in the email and on the certificate; the rule about writing the brand covers text); the
email keeps the logo on a white plate in dark mail apps, because a transparent logo loses its navy dome when a mail app
darkens the message on its own (research 3.5).

## Next actions

1. The owner confirms the six review checks of each course in the Creation Center and publishes it. Learners already
   in a course stay on their version until someone moves them; experiences on the new lessons appear with publishing.
