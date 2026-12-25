# Journey, presence and joined count: verification (25 December 2026)

The status audit of 25 December found no automated tests for the personal journey, presence, or the joined count's
threshold. This records the tests added, what they found and what was corrected. Production data was not touched and
nothing was deployed.

## The tests (`tests/test_journey_and_presence.py`, 32 cases)

| Area | What is checked |
|---|---|
| Real records | Each milestone, its date and details come from the learner's own records: account, enrolment, completion, pass with the recorded score, valid certificate with its number. A course begun but not finished claims nothing more. |
| Nothing twice | Lessons reopened, questions answered again and a certificate reissued still give one milestone each. A revoked certificate is not a milestone. |
| Returns | A return after 14 days is marked once with the real gap. 14 days counts and a minute less does not. An answer after a long break counts. |
| Order | Milestones run in time order. The page groups by local month (Riyadh) and reads newest first, including an event late on 30 November UTC that is already 1 December locally. |
| Whose journey | Another employee's course, certificate number and name never appear, whatever is added to the address. There is no address for another person's journey. Visitors are sent to sign in. An account without a record, a disabled account and a former employee are refused. |
| No history | Someone who has not started is invited to a first course, sees the one true milestone (joining) and no row of zeros. A roster entry without an account has no milestones. |
| Languages | The journey in Arabic and English: direction, every milestone sentence, the month name, and an English course title keeping its own language on the Arabic page. |
| Presence rule | Every combination of up to 29 colleagues against the rule: a number only when at least 5 are learning and at least 5 are not. |
| Small academy | Four employees: every one of the 16 combinations of who is learning, seen by each of the four, says nothing on the home page or in a course. |
| Boundaries | 10 colleagues with 4, 5 and 6 learning; 11 with 6 and 7; 9 with 5; 20 with 15 and 16. |
| Who counts | The person asking is never counted. Only the window counts, and each person once. Former, disabled, switched-off and public accounts are neither counted nor allowed to pad the group of people not learning. |
| On the page | The home page and a library row say the number in Arabic and English and never a name or address. A small academy shows no presence line. |
| Joined count | 9, 10 and 11 in Arabic and English: said from 10. Invited, disabled, former, public and switched-off accounts do not count. No name appears. |

## What the tests found in the code as it was

12 of the 32 cases failed against the code before the corrections (a 13th failure was a mistake in the test itself,
an enrolment dated before its account existed, and was fixed in the test):

1. **Presence exposed individuals.** It showed a count from 3, on one side only. With four employees a viewer could be
   told that every other colleague was learning. On the live data of 25 December it gave 3 for the week and 3 in one
   course.
2. **Presence counted people who cannot learn,** such as former employees, and they padded the numbers.
3. **The joined count included former employees and public sign-ups.**
4. **A return to a lesson opened before was never marked,** because a lesson is recorded as opened only once.
5. **The invitation for someone who has not started was never shown,** because joining is always a milestone. The
   page showed a row of zeros instead.

## Corrections

| File | Change |
|---|---|
| `apps/courses/learning.py` | `PRESENCE_MIN` 5, `colleagues()`, `safe_count()` with the two-sided rule, presence counts only colleagues |
| `apps/courses/journey.py` | A return is seen in lessons opened and questions answered |
| `apps/courses/learn_views.py`, `templates/courses/learn/journey.html` | Before any learning: the invitation, the joining milestone, no figures. Unchanged once learning has begun. |
| `apps/core/views.py` | The joined count uses the same colleagues, with an active account |
| `docs/academy/experience/decisions.md` | D2, D3 and D4 say the revised rules and why |

## Results

- New tests: 32 passed.
- Full suite: 702 passed, none failed.
- Browser, local throwaway copy, Arabic: the journey of someone who has not started shows the invitation, the library
  button and "joined", with no figures. The journey of a learner with two courses begun is unchanged: figures,
  milestones with the course paintings. No console errors.

## Release (25 December 2026)

| Step | Result |
|---|---|
| Commit and merge | Commit `020c78b`, merged into `phase-1/foundation` as `d25c080` (MohammedError/EDit#11). The merge has the same tree as the commit. |
| Diff | Only the files listed under Corrections, the new tests and these two documents. No migration file. |
| Tests on the release commit | Full suite at `d25c080`: 702 passed, none failed. |
| Migrations | `makemigrations --check`: no changes. `migrate --plan` with the release image: no planned operations. The deploy's migrate applied nothing. |
| Background processes | The watcher (`academy.ps1 watch`) was not running, and its task starts only at a Windows sign-in, so nothing could restart services during the release. |
| Backup and rollback | `backups/academy/academy-manual-20261224-200603.dump` (674 KB). The image that ran before is tagged `academy-app:before-presence-privacy`. |
| Deploy | Image built from `d25c080`, migrate run, then `web` and `worker` recreated only. Both healthy, no server errors afterwards. |

## Production verification (25 December 2026)

Read-only checks, then pages rendered inside a database transaction that was rolled back. The check left nothing behind.

| Check | Result |
|---|---|
| Records | Users 6, employees 4, enrolments 4 (1 completed and passed), attempts 8, activity records 6, lesson visits 14, certificates 1 valid, course versions 12, library courses 4, portraits 0: identical before the release, after it and after the checks. |
| The unsafe count | For each of the 4 employees as viewer, the old rule would have shown "3" (for the week and for one course). The released rule shows no number to anyone. A viewer who is not learning, the case the old rule exposed, sees no presence line on the home page, in Arabic or English. |
| Welcome and joined count | Arabic and English: 200, right title and direction, the gate and the 4 courses, no joined sentence (4 employees, under 10), no address or portrait. |
| Journey, no history | Arabic and English: the invitation, the library button and "joined", no figures. |
| Journey, with history | Arabic and English, after opening a lesson through the real page: "started", the figures, no invitation, no text of the other language. |
| Real journeys | The milestones of the 4 employees compute without errors (1, 2, 3 and 5). Only the counts were read. |
| Access | Visitors are sent to sign in for `/learn/`, `/learn/journey/` and `/studio/`. Another employee's id in the address shows no other name. Another person's journey address answers 404. An employee is refused the Studio (403). An account without an employee record is refused (403). |

## Follow-up validation, not done

- The journey and home pages on a real phone, and with a screen reader (NVDA or VoiceOver).
- A real employee's own look at their journey on the live site. The checks above used test accounts that were rolled back.
- When the academy reaches eleven people with active accounts, confirm that presence speaks only inside the rule.
