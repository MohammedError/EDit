# Review of the designed experiences

The owner's directive asked that the 28 experience records and the earlier demonstration layers be reviewed and that
whatever no longer belongs be removed, without deleting business data. This is that review (25 December 2026).

## What existed

30 rows in `LessonExperience` on production (replica counts): the situation path on 28 lessons, the explorer on 3, the
channel map on 8 (one lesson carrying two), the comparison on 1, the rule layer on 1, the card on 7, the improving
draft on 3. Security lesson 2 carried six parts at once. The old scenes layer (`ACADEMY_SCENES`) styled every lesson.

## Decisions

| Layer | Decision | Reason |
|---|---|---|
| Situation path (`decisions`) | retired | a numbered stepper over the lesson's own questions; the new decision points carry the situation, the choice and the feedback, so the path only added chrome. It was on 28 lessons, which is what made every lesson look alike |
| Explorer | retired | it turned details into buttons and a counter; the new question index (`.unfold`) is the explorable form, with less to learn |
| Rule layer | retired | it repeated the closing notice and the card; the new lesson closing carries the rule |
| Channel map | kept, restyled | the one diagram that shows why a check through a channel you know protects you; shown inside the decision it belongs to, quieter than before |
| Comparison | kept, restyled | it lets the learner see the real and the false check side by side |
| Card | kept, restyled as a printed reference card | the course's spine: each lesson adds its rule to what came before |
| Improving draft | kept, restyled as a proof correction | the marketing course's draft desk |
| Scenes layer | retired, files removed | its answer motion now lives in learn.css; it kept the old look on every lesson |

## How it was done without touching data

- `apps/courses/experiences.py`: `TYPES` holds the four kept types; `RETIRED` names the three retired ones, and
  `parts_of` drops them before anything is shown or offered. The rows stay exactly as stored; a code rollback restores
  the retired parts at once. No migration.
- The Creation Center no longer offers or shows the retired types; saving or publishing a lesson's experience carries its
  stored retired parts along untouched (`experiences.retired_parts`, after the independent code review found they would
  otherwise be dropped).
- The scripts `decisions.js` and `explorer.js` and the files `scenes.css`, `scenes.js`, `journey.css` were removed.

## Evidence

- `tests/test_experiences.py::test_a_retired_part_is_ignored_and_its_stored_row_is_never_changed` and
  `::test_saving_and_publishing_carry_the_retired_parts_untouched`.
- The experience gate on the production replica: 32 lessons in Arabic and English (64 pages), 38 configured parts,
  every one mounted, no console error (`experience_gate.py` in the session scratchpad, to be moved to `scripts/`).

## The rewritten courses (v3)

v3 lessons are rebuilt with new ids, so no experience row applies to them. They stand on their blocks alone: predict
then reveal, branching scenarios, the lead and the closing. The card, the improving draft and the channel map can be
authored on v3 lessons in the Creation Center once the owner publishes v3; the content keeps what they need (rule
notices end on the rule, draft situations start with «مسودة»).
