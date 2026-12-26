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

## Next actions

1. The owner's one step: decide whether v3 is loaded into the live database as drafts (an exception to CLAUDE.md),
   then confirm the six checks and publish each course.
2. Re-author the card, the draft and the channel map on v3 lessons once v3 is published.
