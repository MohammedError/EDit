# Design: AI at Work, version 3

> Revision 1 (26 December 2026) changed the closings to plain text, rebuilt the end of lesson 5, replaced two practice items and one stem: see `revision-1.md`, which supersedes the closing and lesson 5 cells of section 3 below.

Written 25 December 2026 for the creative refoundation. Program: `docs/academy/programs/ai_at_work_v3.py`. It is the
next version of the published course «الذكاء الاصطناعي في بيئة العمل» (same Arabic title, so the build finds it).
Objectives ذ1 to ذ6 (`../ai-at-work-v2/brief.md`), the alignment matrix and the assessment are those of v2
(`../ai-at-work-v2/design.md` sections 2 and 3). What changes is how each lesson opens, makes the learner commit, reveals
and lands.

## 1. What stays and why

- **Structure:** the same four modules and seven lessons (before the tool, while writing, after the output, new
  situations). The structure follows the three moments of using a tool and was never the problem.
- **The ten scored questions:** meaning, options, feedback, explanations, painted cues, one attempt, the pass mark of 8
  of 10 and the retake rule are unchanged. Only three stems changed (`scored-changes.md`). A script compared every
  scored block of v2 and v3 field by field.
- **Kept from audit Part E:** the faded worked example (lesson 1 three tasks, then a half done one, then one alone),
  the near miss of lesson 4 with its line «فتحت التقرير فلم تجد الرقم وبحثت عن الدراسة فلم تجد لها أثرا», the line
  «فأول ناتج بداية الحوار لا نهايته» (now the closing of lesson 3), the initials and district distractor, the questions
  for management (now the closing tool of lesson 6), over-caution as a wrong answer in the assessment, a sources block
  with explicit dates in every lesson.
- **Course question:** the summary now names the one question that runs through every lesson: «هل أستطيع أن أتحقق من
  هذا» / "Can I check this" (audit Part C).

## 2. Platform used

Blocks only, no image, no experience layer: the decision path, explorer and rule layers are retired and v3 must stand
on its blocks (coordinator, 25 December 2026). Used:
- `text(..., reveal=True)`: eight reveal paragraphs, each after a practice question, never after a scored one.
- One branching `scenario` (lesson 5), practice only, eight scenes, three good and two poor endings.
- The first block of each teaching lesson is a short text written as the lead: its first line stands alone as a hook.
- The last block before the sources is the closing in every teaching lesson. Where a visible closing would answer the
  last practice question above it, it is a reveal and arrives after the answer (lessons 1, 2, 3, 4).
- The assessment opens with a notice (its three rules are the one thing not to miss). This also keeps the course from
  opening every lesson with the same block kind (`same_opening`).

## 3. Lesson by lesson

| # | Objective | Personality and why | Opening (lead) | How the learner commits | Ending (closing) |
|---|---|---|---|---|---|
| 1 هل تناسب هذه المهمة | ذ1 | **Discovery sequence.** The objective needs a belief replaced: that knowing the subject protects you. Telling the rule first would sound obvious; the study shows professionals failing through over-reliance | A finding that contradicts expectation: with the same tool consultants got faster and better at one kind of task and made more mistakes at another (758 consultants, no figure in the first line) | Predicts why those with the tool got it right less often (lack of knowledge, trust in the tool, poor requests). Two reveals then give the task, what the tool missed, the 60 percent of those trained in requests, and the reason. Then the three questions, the worked tasks, a half done case and one alone | Reveal after the last decision: the consultants knew their work and went wrong by following the tool, so ask first whether you can check, and if not have someone who can |
| 2 ما لا يدخل الأداة | ذ4 | **Workshop.** The objective is to produce something usable: a request that does the job without restricted data | A scene stopped mid action: a colleague under time pressure typed a request into an unapproved tool, then stopped | Marks which parts of the request come out (multiple choice, the delay stays because the reply needs it). The rewritten request is revealed after. Then the initials and district case, then a confidential price table alone | Reveal after the last decision: the reply needed what happened and never who it happened to, and what must not leave the company waits for an approved tool |
| 3 طلب واضح ثم متابعة | ذ2 | **Working model.** The objective is to understand what a request gives the tool and how a conversation steers it, so the learner can predict outputs in new cases. Worked example first because novices learn a procedure faster from one (audit Part B keeps worked then faded) | An outcome to diagnose: a one line request brought back a formal page that would suit anyone anywhere, because the tool cannot know what it was not told | Worked request, its four parts in details, a faded case (which part is missing), then back to the opening page alone (which follow up) | Reveal after the follow up: a follow up builds on what came back, and «فأول ناتج بداية الحوار لا نهايته». Comes back to the opening case |
| 4 تحقق قبل أن تستعمل | ذ3 | **Investigation.** The objective is telling what can be checked from what only sounds right; the question of the course is asked literally: where do I find this | The near miss as a cliffhanger: a figure an hour away from a presentation to management | Chooses the first step before the ending is told (look it up, cite the study name, judge plausibility). The ending of the near miss is revealed, then why tools invent references and why people over trust, then a biased job ad alone | Reveal after the last decision, full circle: the figure never reached the presentation because someone asked where to find it before believing it |
| 5 اسمك على العمل | ذ5 | **Decision path.** The right move (correct and tell) competes with tempting ones (wait, blame the tool); consequences teach it better than a rule | In medias res: the report went out yesterday with your name, and so did the mistake | A branching scenario: wait, blame the tool, or correct and tell. Waiting leads to a plan built on the wrong figure (recover late or stay silent); blaming leads to the question who checked (own it or deflect). Endings named good or poor | The finding that people who see themselves as accountable over rely less on automated systems, and the line that knowing your name is on the work protects you before it holds you to account |
| 6 مراجعة قبل التقييم | ذ6 ذ4 ذ3 ذ5 | **Mixed review.** Consolidation across lessons in new situations, mixed on purpose | Why mixing matters, in concrete images: at work a situation does not arrive with the name of the lesson on it | Three mixed situations (an unapproved meeting tool, a table of deadlines, disclosure under a stated hypothetical rule), then the questions for management as a checklist | Each of these questions has an answer only your company can give, so ask before you need it |
| 7 التقييم | all | Assessment, unchanged items | The three rules in a notice, worded apart from the other courses | Ten scored situations | None on purpose: any closing visible before the questions risks hinting ت10 (v2 removed its closing notice for that reason), and a reveal may not follow a scored question |

Consecutive openings differ: a research finding, a scene stopped mid action, an outcome to diagnose, a cliffhanger, the
morning after, a montage of a week, the rules card. Lessons 1 and 2 both place a practice question second, but one asks
for a cause and the other edits an artifact.

## 4. What changed from v2, and why

| Lesson | Change | Reason (audit reference) |
|---|---|---|
| 1 | Opens on the contradiction, not on five figures in one line; figures one per line in the question situation; the reason (over reliance, not ignorance) revealed after a prediction; new facts from the same source: the brand strategy task, what the tool missed, the 60 percent of those given a prompt overview | A1 statistics opening, calque «داخل قدرتها»; Appendix 1 over reliance hook; Part D 2 no withheld reveal |
| 1 | The colleague is gone from this lesson; the worked tasks and the faded case are in the second person. «ما قرارها» replaced | A1 "What is her decision" calque; anonymous actor |
| 1 | Faded case option B is now a teammate who does not know the field either, instead of the tool reviewing itself | A distinct half measure that does not preview the flaw of ت5 A and ت6 B |
| 1 | Contract case feedback shows the consequence and calls back to the consultants | A3 feedback formula (denials) |
| 2 | Commit first: the learner removes the identifying parts before the rewrite is revealed; the delay is the plausible wrong choice | A2 treatment (before and after, spot the identifier) |
| 2 | The OpenAI statement and a Microsoft statement move from the teaching text to details, each with vendor name and page date, with a third item explaining why the rule names unapproved tools | A4 citation memo; Part F 6 vendor date kept |
| 2 | English possessive workarounds removed ("the complaint of customer") | A6 |
| 3 | Opens on the generic output; the worked request, then a faded case, then the learner returns to the opening page; Microsoft and OpenAI attribution moved into a details item | A3 citation memo, "Your colleague wrote this full request"; Part B fade made visible |
| 3 | «فأول ناتج بداية الحوار لا نهايته» becomes the revealed closing | Part E best line; Part D 7 endings that stop |
| 4 | The near miss stops before its ending; the learner chooses the first step, then sees what happened | A4 treatment (guided investigation) |
| 4 | Multiple choice with «اسم شركتك في التوقيع» removed; the bias practice now has a delete and post half measure instead of asking the tool | A7 dead distractor |
| 4 | Time pressure added as a driver of over trust (S5), tying back to the hour before the presentation | Substance from the evidence pack |
| 5 | From 105 Arabic words and one question to a lead, an eight scene scenario, a rule card, the judges guidance, disclosure as a question for management, and the accountability finding | A5 stub; Part D 10 |
| 6 | The disclosure case now opens with «افترض أن شركتك تطلب» / "Suppose your company requires" | A6 accuracy note: a hypothetical read as policy |
| 6 | The checklist moves from opening to the closing tool, followed by a closing line | A6 treatment |
| 7 | New intro wording with the same three facts; three neutral stems | A2 one stem everywhere, identical intros |
| All | Practice stems varied and neutral: the bare stem «ماذا تفعل» is now used in none of the 13 practice questions (two use it with an object, «بالملخص» and «بالأداة الجديدة») and in 6 of the 10 scored ones (v2: 16 of 22 questions in all) | A2, Part D 3 |
| All | Right option feedback no longer restates the choice; wrong option feedback gives the consequence where the source allows | A3 |

## 5. Editorial self-check (learning-and-editorial.md E3), Arabic and English read separately

| Item | Arabic | English | Fixed after the check |
|---|---|---|---|
| 1 Objective, personality, shape | Pass | Pass | |
| 2 Opening concrete, rationale, no stock opener | Pass | Pass | |
| 3 One idea, delete test | Pass after fix | Pass after fix | Lesson 1 "the first question is not do I know" line deleted (repeated the closing); vendor lines moved to details |
| 4 Thinking in every segment | Pass: every teaching lesson has a commit before an explanation | Pass | |
| 5 Options real mistakes, similar length | Pass; practice right options are not systematically the longest | Pass | |
| 6 Feedback verdict, cue, reason, consequence | Pass after fix | Pass after fix | Lesson 1 option B second line was a fragment, now a sentence |
| 7 Scenario realism, planned endings, recoverable errors | Pass: late correction is a good ending, blaming can still be owned | Pass | |
| 9 Line craft, one sentence per line | Pass after fix | Pass after fix | Lesson 5 closing ran one sentence over two lines; lesson 1 long line split in two |
| 10 Arabic naturalness | Pass after fix: internal passives replaced by active verbs (أعطي to تلقى، يحفظ to تحفظه، نشرت to صدرت); one gendered choice kept (masculine generic you, a feminine unnamed colleague) | | |
| 11 English naturalness | | Pass after fix: no contractions or possessive apostrophes; "the X of Y" forms rebuilt; "before the end of the day" (shared with Security) and the assessment intro (shared with Devices) reworded | |
| 12 Machine writing sweep | Pass: no label lines, no moral endings, no triads of synonyms | Pass | |
| 13 Facts and sources | Pass (`claims.md`) | Pass | |
| 14 Ending and transfer | Pass: every teaching lesson ends on an action, a return to the opening case, or a question for management | Pass | |

## 6. Lint

`lint.txt`: 0 errors, 0 warnings, 10 notes. The notes are the guess chance (about 2 percent with the near mark retake,
limit 10), no image (no image helper by design), and shared phrases. The phrases shared with v2 are mostly the ten
scored questions, kept on purpose. With the launch course `ai_at_work` they are rule wording ("a tool the company has
not approved"). With Marketing, Devices and Security they are generic ("in the name of the company", "what do you do
with the"), none of them a stock phrase.

## 7. For the reviewers

- The scenario consequences (a plan built on the wrong figure, the question from the manager) are hypothetical events
  inside a clearly hypothetical case. No incident, company procedure or result is presented as real.
- The colleague of lessons 2, 3 and 4 is unnamed by rule; she carries the worked examples and the near miss.
- A retake path review of the three changed stems is in `scored-changes.md`.
