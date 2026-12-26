# Creative refoundation execution record

The single durable state of the creative refoundation. Read it first after any interruption, then check the
repository, `git status` and the branch before trusting it. Keep it short and current.

## Objective

Rethink and rebuild the whole academy (employee platform, Creation Center, the four courses, design identity, motion)
from the owner's directive "The final creative refoundation" and its "Execution excellence protocol" (2026-12-25).
Deliver it deployed and verified, with two verified links (employee platform, Creation Center) and one final report.

## Fixed constraints (from CLAUDE.md and the directive)

- No punctuation, symbols, emoji or tashkeel in visible text, both languages. EVES ARTS. No English contractions.
- No invented content. Company facts only from approved documents. Assessments keep their objective and meaning.
- No AI features. No video. No new outside services. CSP self only (no CDN, no outside fonts).
- Data: never delete or alter employee accounts, progress, attempts, certificates, audit records or published versions.
- Course versions never change. Rewritten courses go to drafts; the owner confirms the six checks and publishes.
- Live site, database and Docker changes follow the release workflow: backup, rollback tag, verify. CI must pass.
- The main checkout `C:\Projects\EDit` stays on `phase-1/foundation` (the watcher loads academy.ps1 from it).
- 8 GB memory: never run the dev and preview Docker stacks together.
- Never sign in to production with a password. Authenticated production checks need the owner.

## Where the work happens

- Worktree `C:\Projects\EDit-refound`, branch `refoundation/creative`, from `3aa77e8`.
- Local replica: course content exported read only from production (4 courses, 16 versions, 30 experiences, no
  people or records), loaded into a fresh SQLite with synthetic users. Scripts in the session scratchpad
  (`replica.sh`, `replica_load.py`, `export_replica.py`).
- Research and audits: `docs/academy/refoundation/research/`.

## Phases

| Phase | State |
|---|---|
| 1 Audit of product, rules and brand | in progress |
| 2 Research (design, learning and editorial, authoring and motion) | in progress, three specialists |
| 3 Creative direction, design system, plan, independent plan review | pending |
| 4 Employee experience | pending |
| 5 Creation Center and five steps | pending |
| 6 Four courses rewritten as drafts with independent editorial review | pending |
| 7 Experiences and obsolete layers | pending |
| 8 Tests, visual review, final independent quality gate | pending |
| 9 Release: CI, backup, deploy, production verification | pending |
| 10 Final report | pending |

## Decisions

(added as they are made, each with its reason)

## Risks

- Scope is very large; each phase must leave the product releasable.
- Rewritten course content cannot go live without the owner publishing it.
- Visual redesign breaks e2e tests that assert class names; update them deliberately, never weaken them.

## Verification log

(each claim with its class: production, production-equivalent, local, automated, not verified)

## Next actions

1. Finish the audit of rendered screens on the local replica.
2. Synthesise research into `creative-direction.md` and the plan; have it challenged independently.
