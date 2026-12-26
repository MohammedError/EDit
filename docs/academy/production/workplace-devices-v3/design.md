# Design: Using and Caring for Work Devices, version 3

Written 25 December 2026 for the creative refoundation. Revised once on 26 December 2026 after the blind review; the changes, including the lesson 6 ending (now the checklist) and the removed lesson 7 closing, are in `revision-1.md`. Program: `docs/academy/programs/workplace_devices_v3.py`.
It is the next version of the published course of the same Arabic title and is built with `NEXT_VERSION=1`.

## What stays from version 2

- **Objectives:** the six behaviours ج1 to ج6 of `../workplace-devices-v2/brief.md`. The goal field still states each one
  as an observable action with its conditions, in shorter and plainer lines.
- **Concept:** three kinds of harm (slowly, suddenly, in a moment), each with a different time to act. The summary now
  says that last idea in one line.
- **Structure:** four modules, eight lessons, the mixed review before the assessment, nothing after the assessment.
- **Assessment:** the same eight scored situations, right answers, distractor flaws, one attempt, pass mark 75 (six of
  eight) and the three-day retake for a learner one answer short. Guess chance 8 percent with the retake and 2 percent
  on first attempts (lint). Wording changes are listed in `scored-changes.md`.
- **Evidence:** every fact comes from `../workplace-devices-v2/sources.md`; no new source was added. Line by line in
  `claims.md`. Every lesson keeps a sources block with explicit dates.
- **Company gaps:** reporting route, equipment, backups, remote erase, evacuation and battery disposal stay "the way your
  company approves" or a question for the manager. The lost-device lesson tells the learner to report to the company.

## Platform assumptions

- Blocks only. The decision path, explorer and rule layers are retired, and experiences for these lessons are re-authored
  later, so nothing here depends on a layer. No images.
- New blocks used: `text(..., reveal=True)` after a practice question (predict, then see), one branching `scenario`,
  steps of three (ordered by the learner on the page), and checklists for the real desk.
- The first block of a lesson is a plain text so that it shows as the lead, except lesson 4, which opens on the scenario
  itself. The last block before the sources is a plain text or notice so that it shows as the closing, except the
  assessment (see below).
- Arabic address is the masculine singular used as generic, as in every published course.

## Lesson by lesson

| # | Lesson | Objective | Personality and why | Opening | How the learner commits | Ending |
|---|---|---|---|---|---|---|
| 1 | اضبط مكانك قبل أن تبدأ / Set up your desk before you start | ج1 | **Workshop** (الورشة): the product is the learner's own desk, set up during the lesson. ج1 is a physical procedure done at a real desk | Do it now: look at the top of your screen and at your feet; two small questions, then the supported reason (a badly set up desk can cause neck and back pain and tired eyes) | Required checklist done at the real desk, each item carrying its reason; then a laptop case to diagnose with a reveal of why a laptop needs a separate keyboard; then a new shared desk | "A desk is set up for whoever sits at it today", and ask the manager what the company provides |
| 2 | لا تبق في الوضعية نفسها / Do not stay in one position | ج2 | **Discovery sequence** (سلسلة الاكتشاف): replaces the belief that a good position is enough and that rest time is what counts. Telling the rule first makes it sound obvious | A surprising supported fact as a callback: you have just set up your desk, but no position is healthy if held for long (OSHA) | Predicts which of two days is better for the body (short and often against long and rare, same rest time); reveal; then tries the postponed call case before being told that a change of activity counts; second reveal | Look far away when you get up (no lasting eye harm, but tiredness), and "the best position is always the next one" |
| 3 | اشحن بأمان / Charge safely | ج3 | **Investigation** (التحقيق): tell a safe charging set-up from an unsafe one. The bedroom scene is the case file | A personal question: where does your work phone spend the night, on which charger, and nobody watches it once you sleep | Multiple choice on the bedroom scene, with a real near miss (pillow moved but phone still on the mattress); reveal names the three risks and adds a fourth, heat from outside (sun, hot car); then the travel charger decision | "Charge where you can see the device", unplug when you sleep or move away |
| 4 | توقف حين تظهر علامة الخطر / Stop when a battery shows a warning sign | ج4 | **Decision path** played as a branching scenario: the right move (stop now) competes with tempting ones (save first, unplug and carry on, press to check, put it away and reuse) | Starts inside the meeting: a faint hiss, a very hot edge, no smoke | Eight-scene scenario with one good and four poor endings; then the other warning signs; then a three-step procedure the learner orders | Smoke or fire: it is no longer a device for you to deal with; get out, warn, call 911 or 998, follow the company evacuation procedure |
| 5 | قبل أن تقوم من مكانك / Before you get up | ج5 | **Story in frames** (القصة في لقطات): one cafe moment paused at the turn. The twist (a lock protects the screen, not the device) lands only after the learner commits | Four frame lines in a cafe: open laptop, long queue, you want to order | Decides what to do with the laptop; reveal of the twist; then the prayer stop with the bag on the back seat on a hot day | Before you get up at work lock the screen even for minutes; away from the office take it with you, never leaving it in a car or a hotel room |
| 6 | استعد لفقد لا تتوقعه / Get ready for a loss you do not expect | ج6 | **Pre-mortem** (تخيل الفقد قبل أن يقع), built from the story in frames and the workshop: imagine the loss now, find what you would wish you had known, then fix it today | Imagine reaching into your bag one day and the laptop is not there: who do you tell, how, which accounts were signed in | Hindsight question (what would have saved you the first hour), with three "before" actions that all look careful; the optional Get ready today list; the airport case; reveal on reporting at once, passwords, and company-decided erase and backups | "A loss gives you no time to ask around / Know before you need to" |
| 7 | مواقف من أسبوع عادي / Situations from an ordinary week | ج1 to ج3, ج5 | **Mixed review** (المراجعة المختلطة): four new situations interleaved across the three kinds of harm | In a real week the three kinds of harm do not take turns | Four practice decisions with varied stems | The course idea as something to keep: a small habit for slow harm, stop sudden harm the moment you notice it, prepare for loss before it happens |
| 8 | التقييم / Assessment | all | Assessment | The intro as the lead: eight new situations, one answer each, six to pass, a retake after three days for one answer short | Eight scored questions | None on purpose: the page shows every block from the start, and a closing line could steer a scored answer (version 2 removed its closing notice for the same reason) |

**Opening patterns in order:** do-it-now instruction then a checklist (1); surprising fact then a prediction (2);
personal question then a hazard hunt (3); straight into a scene you play (4); frame-by-frame scene then a decision (5);
imagined loss then a hindsight question (6); framing line then mixed decisions (7). No two consecutive lessons share one.
Block shapes: T C P Tr P N, T P Tr P Tr T, T P Tr P N, Sc T St N, T P Tr P N, T P C P Tr N, T P P P P T, T Q×8
(Tr is a reveal). Lessons 3 and 5 share a shape but are not consecutive and open differently.

## What changed from version 2 and why

| Lesson | Change | Reason (audit reference) |
|---|---|---|
| All | Cold practice openings replaced by a lead that gives a reason; answers no longer printed under the question: reveals wait for the commit | Audit Part D problems 1, 2 and 4 |
| All | Feedback rewritten to show the consequence in the option's own terms; no agency named inside text or feedback; varied stems | A3, A4, A2 |
| All | Arabic text and notice lines beginning with و cut from 25 of 44 to 19 of 87; verbless list lines rewritten as sentences | A6 Arabic list syntax |
| All | English rebuilt, not patched: "arm length" became "about as far away as your outstretched arm"; "the passwords of the accounts" became "the password for every account"; "boot" became "trunk"; line fragments joined or given a verb | A6 English |
| 1 | The eight-line specification text removed; the checklist is the single source of the rules, each item with its reason; the laptop explanation is a reveal after the diagnosis | A7 triple repetition; Part B D1 treatment |
| 2 | Opens on the OSHA line that was buried in a wrong option; the HSE example becomes a prediction; "no fixed rule" is said as "the minutes are only an example" | Part B D2; appendix 1; Part F 6 (no fixed break length) |
| 2 | The three steps on grouping tasks removed: their order meant nothing, and every steps block now gets an order practice | Platform change |
| 3 | The absurd "phone on silent" option replaced by the mattress near miss; the nine-line text cut to a reveal that adds the heat rule; the charger that stops working phrased without "the X of Y" | A7 dead distractors; Part B D3 |
| 4 | The context-free list question with "dim screen in sunlight" removed; the hissing laptop is now the learner's own and is played as a scenario; the signs list moved after the scene; steps cut to three ordered actions | Part B D4; audit recommendation of scenes for battery danger |
| 5 | Opens in the cafe instead of an exposition; the lock-versus-device twist moved from wrong-option feedback to a reveal; the NCA sentence removed from the text (kept in sources) | Part B D5; A4 |
| 6 | Framed as a pre-mortem; the colleague who "spent half a day" (read as a real incident) replaced by an imagined loss; the first practice now offers three careful-looking "before" actions instead of one obvious answer | Part B D6; Part F 5 (hypotheticals read as hypotheticals) |
| 7 | Retitled; a framing lead and a closing added; stems varied; right-option feedback no longer restates the choice | Part B D7; A3 |
| 8 | Intro reworded with the same three facts; four stems varied and kept neutral; three right-option feedback lines, one wrong-option line and four English lines reworded | `scored-changes.md` |

Kept on purpose: the three kinds of harm, the do-it-now desk checklist, Get ready today, "know before you need it",
the stall charger, the prayer stop, the hissing laptop, the airport case, Thursday evening, and every scored situation.

## Alignment

| Objective | Practice in lessons | Scored |
|---|---|---|
| ج1 | Lesson 1 checklist and two practices; lesson 7 sofa | ت1 hotel room laptop, ت2 screen on the right |
| ج2 | Lesson 2 two practices; lesson 7 spreadsheet | ت3 day of video meetings |
| ج3 | Lesson 3 two practices; lesson 7 sofa and power bank | ت4 socket by the bed, ت5 dashboard in the sun |
| ج4 | Lesson 4 scenario and ordered steps | ت6 back cover lifting |
| ج5 | Lesson 5 two practices; lesson 7 unlocked colleague | ت7 printer for two minutes |
| ج6 | Lesson 6 two practices and the checklist | ت8 phone stolen on Thursday evening |

No lesson reuses a scored situation; lint `assessment_repeats_practice` finds none.

## Lint

0 errors, 0 warnings (`lint.txt`). The notes, and why they stay:
- `guess_pass` 8 percent, under the 10 percent limit.
- `no_image`: the build path carries no images, and the brief asks for blocks only.
- `shared_phrases` with `workplace_devices_v2` and `workplace_devices`: expected, since the scored items are kept and this
  is the same course. With the other courses: the assessment intro facts, "the way your company approves and ask your
  manager if you do not know how", "means stop now and not after", "what do you do with the", "is for your company to
  decide". These are fixed policy wording or plain phrases; rewording them course by course would blur the rule.
- During drafting lint warned once (`question_cue_long`, lesson 6); the English cue was shortened.

## Editorial checklist self-check

Done on every lesson against section E3 of `../../refoundation/research/learning-and-editorial.md`, Arabic and English
read separately. What failed and was fixed:
- **Arabic:** too many lines starting with و in lessons 3, 4 and 5 (reworded with أو، ثم، لكن or no connective); verbless
  fragments in lesson 2 («مهما كانت هذه الوضعية صحيحة», «كمكالمة تجريها واقفا») and lesson 3 (the charger line) given a
  verb or joined; «فيرتفع هو» in lesson 1 made actor first («فترفع الحاسوب»).
- **English:** lines that continued a sentence in lower case (now each line is a sentence or opens with And, But, So or
  Or); fragments joined ("however good that position is", "even when the minutes add up", "the same laptop that hissed
  yesterday", "bought from a shop"); "the support of the chair", "takes the place of", "the heat of the car" rephrased.
- **Checked and kept:** lesson 3 opens with a question, but it is one the learner can answer about their own phone, not a
  rhetorical "have you ever"; the closing of lesson 7 is a triad because the course concept has three parts; lesson 1
  keeps «سؤالان صغيران» as a deliberate one-line pause; the scenario has good and poor endings only, because the platform
  names no fair ending (the late stop still reaches the good ending).
- Not applicable: owner-supplied job details (none exist; every situation is a hypothetical without names).

## Open points for the review

- The lesson 1 checklist stays required, as in version 2; a learner on a phone cannot set up a desk at that moment.
- The lesson 4 scenario depicts consequences only as states (the laptop still running, the battery pressed), never as an
  outcome the sources do not state.
- The independent claims check and the two reviewer passes have not been run on this version.
