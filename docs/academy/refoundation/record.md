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
| Direction, quality bar, plan, independent plan review | done; review findings folded into `creative-direction.md` 11 and `plan.md` 8 and 9 |
| Foundation (`tokens.css`) | done: white, Rubik, Markazi and Newsreader as a composite reading family, Plex Mono, night stage |
| Employee platform (`learn.css`, templates) | done: bar, home, course dossier, lesson player, results with ring, journey, account |
| Entry, errors, welcome (`entry.css`, `welcome.css`) | done |
| Reveal (predict then reveal) | done, tested (`tests/test_reveal.py`) |
| Experiences | three retired in code, four restyled; gate passes on the replica (64 pages, 38 parts, 0 errors) |
| Creation Center | rail rebuilt (five numbered steps), sheet flattened, pills and badges replaced, writing in the reading serif, reveal option only after a practice question |
| Courses v3 | all four written, lint clean; blind reviews running (pass A and B per course) |
| Tests | unit suite green; browser suites running in Edge; then Chrome |
| Release | pending: PR, CI, backup, deploy, verification |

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

1. Fix what the browser suites report; run them in Chrome too.
2. Apply the v3 reviews (revise once if asked), then the claims checks.
3. Final independent quality gate (visual, accessibility, code and data).
4. Release, production verification, final report.
