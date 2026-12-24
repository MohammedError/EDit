---
name: course-production
description: Plans, writes, revises and reviews EVES ARTS Academy courses, from the owner's request to a checked draft ready for the owner, using the project's rubric, pattern register, lint and two independent agents. Use when asked to create a course, redesign or correct a course or lesson, write questions or feedback, gather sources for a course, or prepare a course for review or for a local build.
---

# Course production

## Read first: what never changes

1. No punctuation, symbols, emoji or tashkeel in any text an employee sees. A sentence ends with a line break.
2. No fact without a source that was actually opened, and no company fact without an approved document
   (`docs/academy/production/internal-sources.md`). When a fact is missing, leave it out or turn it into a question
   the employee takes to their manager. Never fill the gap.
3. The drafting session never judges its own course. The `course-reviewer` agent does, blind, against
   `docs/academy/production/rubric.md`, and the owner decides.
4. The owner decides at three points: the brief, the chosen concept, the final draft. Nothing is published,
   assigned or loaded on the live site by Claude; the owner confirms the six Studio checks and publishes.
5. Run `python docs/academy/programs/lint.py <name>` after every change to a course file. A hook does this for edits
   made with Edit or Write; run it yourself after any change made by a script.
6. Variety is designed and measured, not hoped for: read `docs/academy/production/register.md` before proposing a
   design, and never repeat a default it names.

## Stages

Each course gets a working folder `docs/academy/production/<name>/` and a `progress.md` in it (template below).
Read a reference only at the stage that needs it.

| # | Stage | Output | Gate before moving on | Read |
|---|---|---|---|---|
| 1 | Brief | `brief.md` | **Owner approves the brief** | `references/principles.md` (sections 1 and 2) |
| 2 | Evidence pack | `sources.md` | Every key message has a source or a recorded gap | `references/sources.md` |
| 3 | Divergence | `concepts.md` (long list, then three or four concepts) | Concepts differ from each other and from the register on two axes | `references/patterns.md`, `register.md` |
| 4 | Convergence | comparison and recommendation in `concepts.md` | **Owner chooses or combines** | |
| 5 | Design | `design.md` | Every objective has practice and an assessment item; guess chance under the limit | `references/assessment.md` |
| 6 | Writing | `docs/academy/programs/<name>.py` | lint has no errors | `references/writing.md`, `references/platform.md` |
| 7 | Fact check | final claims ledger in `sources.md` | No claim without a source | |
| 8 | Independent review | `review-1.md` (and `review-2.md` at most) | Accept by the rubric's decision rule | `rubric.md` |
| 9 | Local build and preview | draft in the local database, screenshots | Reads correctly on phone and computer | `references/platform.md` |
| 10 | Owner review | the one-page decision sheet (rubric section 7) | **Owner approves or returns it** | |
| 11 | Publish | done by the owner in the Studio | | |
| 12 | After publishing | a new row in `register.md` | | |

## Stage notes

**1 Brief.** Ask the owner only what is missing, at most five questions. Record: the work goal; who the course is for
and what they already know; three to seven behaviours that can be observed; for each behaviour why it does not happen
today (knowledge, skill, motivation, environment); what is not a training problem and so stays out of the course;
languages; available approved documents; constraints. If the cause is not knowledge or skill, say so and suggest a
job aid or a message to the owner instead of a course.

**2 Evidence pack.** Delegate to the `source-verifier` agent in its pack mode with the path of `brief.md`. Save what it returns to `sources.md`. Do not add sources it did not open.

**3 Divergence.** Read the register and its list of banned defaults. Write fifteen to thirty one-line core ideas,
thinking step by step; give each an estimate of how common it is and keep the uncommon ones. Drop near duplicates and
any idea that matches the register on three axes. Expand the three or four ideas that differ most into concepts, each
with: the core idea in one line, the opening, the thread, the main activity, the assessment form, why it fits the
behaviours, how it could fail, what it needs from the platform.

**4 Convergence.** Compare the concepts on: serving the behaviours, buildable with today's elements, evidence behind
the patterns, difference from the register, cost to the owner. Recommend one or a specific combination, say why each
other concept lost, and let the owner choose.

**5 Design.** Objectives are decisions in the employee's work, with conditions. Build the matrix objective, practice,
assessment item. Design the assessment by `references/assessment.md`, including the guess chance (the lint computes
it once the file exists). Plan the feedback for every option.

**6 Writing.** Arabic first, then English written for its own reader, never translated word for word. Follow
`references/writing.md`. Use only the helpers in `build.py`. Give every sources element explicit dates: the helper's
default date belongs to the launch courses.

**7 Fact check.** Delegate to `source-verifier` in claim mode with the course file and `sources.md`. Fix or remove
every claim it marks unsupported, partly supported or out of date.

**8 Independent review.** Run lint first and fix its errors and warnings. Then call `course-reviewer` twice, once
for each pass, with the neutral prompt below. Save each report as returned. Apply the rubric's decision rule (accept,
revise, or reject and redesign). Fix every finding that holds; where a finding rests on a rigid reading of the rubric,
write why in `review-N.md` and improve the rubric instead of bending the course. After two revise cycles without
acceptance, go back to the brief or the concept.

**9 Local build.** Only when the owner asks. Build into the local SQLite database with the command in CLAUDE.md and
preview with the `academy-local` server. Never build into the live database.

**10 Owner review.** Give the decision sheet from rubric section 7: the decision, the gates, the sixteen scores
without an average, the three most important notes, what needs the owner, and the five owner questions.

**12 After publishing.** Add the course to the register: its four axes, its lint result, its source review date.

## Small jobs and published courses

Correcting one question or one lesson still runs lint, a fact check of any changed fact, and one reviewer pass on the
changed lessons. A published version never changes: a fix is the next version. Edit the program file (it becomes the
source of the next version), then build it into the same course with `NEXT_VERSION=1`; the owner publishes it and
decides separately whether to move learners who have not completed. Small fixes and full redesigns are told apart, and
logged, in `docs/academy/production/corrections.md`.

## Deciding, not asking

The owner delegated professional decisions on content (24 December 2026). Take the decisions at the stage gates
yourself from the brief, the rubric and the evidence, write the reason in the working folder, and keep going. The owner
still decides at stage 10, publishes, and approves any push, merge or change to the live site. Record missing company
facts as gaps; never fill them.

## Prompts for the agents

Keep them neutral: never say who wrote the course, that the owner likes it, or which version is preferred.

```
source-verifier, pack mode: Build the evidence pack for the brief at docs/academy/production/<name>/brief.md.
source-verifier, claim mode: Check every factual claim in docs/academy/programs/<name>.py against
docs/academy/production/<name>/sources.md and the sources it lists.
course-reviewer, pass A: Review docs/academy/programs/<name>.py, pass A (alignment and assessment). Brief:
docs/academy/production/<name>/brief.md. Sources: docs/academy/production/<name>/sources.md. Lint output: <paste>.
course-reviewer, pass B: the same, pass B (experience and language).
```

## progress.md template

```
# <course title>
Stage: <number and name>
Next decision: <who decides what>
- [ ] 1 brief approved by the owner on <date>
- [ ] 2 evidence pack saved
- [ ] 3 concepts written
- [ ] 4 concept chosen by the owner on <date>
- [ ] 5 design with matrix and assessment
- [ ] 6 course file written, lint clean
- [ ] 7 claims checked
- [ ] 8 review accepted (review-1.md, review-2.md)
- [ ] 9 local build checked
- [ ] 10 owner approved on <date>
Notes:
```
