# Publication of Security Awareness, the redesigned version

## On the live site

| Live version | When | What |
|---|---|---|
| 3 | 24 December 2026 10 50 UTC | The redesigned course as accepted after review 4. Published from the Administrator account, with the note «إصدار أعيد تصميمه عبر مسار إنتاج الدورات وراجعه مراجع مستقل». |
| 4 | 24 December 2026 | Version 3 with the two fixes from review 5 (`review-5-wording.md`): the second wrong option of ت2, and the feedback of ت1 option A. Published by Claude under the owner's delegation of 24 December 2026 ("Publish it when your quality and technical checks establish readiness"). |

Versions 1 and 2 stay as they were, for everyone who took them.

## The six review checks confirmed for version 4, with their evidence

| Check | Evidence |
|---|---|
| The goal is clear | Reviews 3 A and 3 B: gate 3 passed; objectives traced in `design.md` section 3. |
| It fits the audience | Review 3 B: dimension 3 scored 3; plain language checked in review 5. |
| The facts are sourced | Claims checks 3 and 4: no unsupported claim. The NCSC S14 record was corrected in review 5. |
| The language was checked | Lint: 0 errors and 0 warnings. Review 5 found both languages natural, with one reading. |
| The assessment is clear | Nine new situations, each with one attempt, 7 needed to pass. The chance of passing by guessing is about 1 percent (lint). The ت2 distractor was fixed in review 5. |
| It looks right | Checked in a browser on a local copy, on 24 December 2026: Arabic at phone size, English at desktop size, and the retake message on a wrong scored answer. |

## Moving learners

- Only one person had begun the course. They were on version 2 and had not completed it, and were moved to version 4
  with the platform's own move (`learning.move_learners`).
- The platform keeps their answers only on content that did not change, so in practice they start the redesigned
  course afresh.
- Completed results are never moved. Nobody had completed the course.
- Why move them: version 2's final assessment could be passed by guessing about 59 percent of the time, and the
  redesigned course is the one that measures the objectives.

## After publishing

- On the live database, inside a transaction that was rolled back, a new learner got version 4.
- A wrong answer to a scored question showed no explanation, and offered the spaced retake (`../retakes.md`).

Rollback, if ever needed:
- The image is `academy-app:before-retakes-20261224`, and the backup is `academy-manual-20261224-062046.dump`, taken
  before both the platform update and version 4.
- A published version is never deleted, so the course would be corrected by publishing a new version.

## Still open: company facts the course does not invent

- In the lessons concerned, the course says «بالطريقة التي تعتمدها شركتك», and tells the learner to ask their manager.
- Question ت5 teaches "change it at once and report straight away". No approved company document says to wait
  before changing a password given to a scammer. NCSC "Recovering a hacked account" never says to wait for
  instructions, and FTC S26 says to change it right away. So the safe, sourced guidance stays.
- The gaps are listed in `brief.md` and `../corrections.md`.

| 5 | 24 December 2026 | Wrong-option feedback that names only its own flaw, after an independent review (`review-6-feedback.md`), and an accurate line about the retake. The one learner on version 4 who had not finished was moved, and no certificate exists. Backup `academy-manual-20261224-115821.dump`. Checked live in a rolled-back transaction: a newcomer gets version 5, nine scored questions, and the explanation stays hidden while the retake is undecided. |
