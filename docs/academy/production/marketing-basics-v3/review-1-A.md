# Review cycle 1, pass A: Marketing Basics, version 3 of the program

Independent course reviewer, 25 December 2026. Course file: `docs/academy/programs/marketing_basics_v3.py`. I did not
write it and did not change it.
Read: `.claude/agents/course-reviewer.md`, `CLAUDE.md`, `rubric.md`, `register.md`, `retakes.md`, `decisions.md`,
the skill references `platform.md` and `assessment.md`, the brief and the evidence pack in `marketing-basics-v2/`, the v2
design and reviews, `marketing_basics_v2.py` (to compare the scored items), and `build.py` and `apps/courses/` for the
new `scenario` block and `reveal` paragraphs. The writer's notes in `marketing-basics-v3/` were not read before both
passes were judged. Afterwards I searched `claims.md` for two lines only (finding 4).

Lint, run from the repository root with the project venv:
`marketing_basics_v3`: 0 errors, 0 warnings, 13 notes. Guess chance 4 percent counting the near-mark retake (exactly
751 of 19683, about 3.8 percent; 163 of 19683 on first attempts). Notes: no image, and shared six-word phrases (most of
them with `marketing_basics_v2`, expected for the next version of the same course).

Block references: L1 to L8 are the lessons in order (L8 is the assessment), and b1, b2 and so on count the blocks
inside a lesson from the top. ت1 to ت9 are the scored items in L8 (blocks b2 to b10).

## Pass: A

## Decision for this pass: accept

Rule (rubric section 6, accept): every gate in this pass passes (ب3, ب4, ب7). The critical dimensions in this pass
(3, 4, 13) are at 3 or more, no dimension is at 1, and no non-critical dimension is at 2. Dimension 1 and gates ب1,
ب2 and ب5 are not decided here: ب5 (lint) is clean, and findings 4 to 6 go to the source verifier and the owner.
Pass B is in `review-1-B.md`.

## Scored items compared with version 2

Checked field by field with a read-only script that loads both files through `lint.py`.

| What | Result |
|---|---|
| Arabic of all nine items (situation, prompt, options, feedback, explanation, cue) | Identical |
| Right answer, attempts (1), points, required, painted cues (both languages) | Identical |
| Pass mark | 75, that is 7 of 9, unchanged; intro still says right answers are needed to pass |
| English wording changes | ت2 situation and options A and B; ت4 option A and its feedback, option C, the explanation; ت7 option B and its feedback; ت8 option A feedback |

Each English change keeps the meaning of the Arabic. Retake path for the changed wording:
- **ت2:** wrong option A now reads "longer than what most rivals on the market offer"; its feedback "cannot tell which
  rivals you mean" still names only its own flaw and does not rule out C, which names the rival. The right option got
  shorter (54 characters against 64 and 63), so the old English length cue is gone. The cue "as both websites show"
  is still copied exactly from the situation.
- **ت4:** wrong option C changed only "goes" to "go"; its feedback is unchanged. The right option now says "the notice
  needed to cancel" where the Arabic says «شرط الإلغاء». The meaning holds, but the English right option is now the
  longest of the three (finding 1).
- **ت7:** "signed by the sales rep with no company name"; the feedback "A message signed by the rep does not tell the
  customer which company sent it" names only the sender flaw. It does not touch option A (consent through the service
  terms) and does not name the right action.
- **ت8:** "That is a week of messages he no longer wants" says the same as «أسبوع الحملة رسائل لم يعد يريدها». It
  names only the delay. Its pull toward "stop now" is the same as in the Arabic that the acceptance check passed.

Nothing in the changed wording gives away the right option.

## Gates

- **ب3 objectives: pass, global.** The goal field states م1 to م6 from the brief as observable actions with their
  conditions, for example «وأن ترسل الرسائل الدعائية لمن وافق فقط وتجعل التوقف سهلا وتوقف الإرسال فور الطلب». Matrix,
  checked against the brief and the v2 design matrix (the v3 design was not read): م1 L1 b2 and b5, ت1. م2 L2 b3 and
  b5, L7 b5, ت2. م3 L3 b2 and b4, ت3 and ت4. م4 L4 b2 (scenario) and b3, L7 b3, ت5 and ت6. م5 L5 b2, b4 and b6, L7 b6,
  ت7 and ت8. م6 L6 b2 and b6, L7 b4, ت9. No scored item measures anything outside the objectives.
- **ب4 assessment integrity: pass, global.** Nine items in new situations, one attempt, guess chance about 3.8 percent
  with the retake, under the 10 percent limit. In every item the two wrong options fail for different reasons, and each
  wrong option's feedback names only its own flaw. I checked all nine, not only the changed ones (see the probe
  below). Explanations stay hidden until the retake (`platform.md`). The pass mark of 7 of 9 is justified in the v2
  design, section 4, and is unchanged. The intro wording is right: «سبع إجابات صحيحة تكفي للنجاح في الدورة». The English
  length shift in ت4 (finding 1) is three characters in one language and does not expose the answer.
- **ب7 training is the answer: pass.** The brief separates a knowledge gap and time pressure from environment matters
  (who approves content, where consent is recorded). The course sends the environment matters to the manager:
  «اسأل مديرك عن قواعد شركتك مع صناع المحتوى» (L4 b6) and «ودورك أن تعرف كيف تطبق شركتك هذا» (L5 b7). Approval,
  brand guide, consent system and legal advice stay out of scope.

## Legal limits recorded in the production folder

- **Consumer Protection Law: pass.** Every mention reads as published on 27 November 2026 and in force 180 days later,
  or is conditional on its coming into force:
  - L2 b6, L3 b7, L4 b5 and L5 b7 give the date line, in varied wording.
  - L4 b2 (scene fake) and L5 b5 say «وحين يبدأ العمل بنظام حماية المستهلك الجديد».
  - The source dates say "in force 180 days after publication".
  - One present-tense line inside the L2 b6 drawer (finding 5).
- **PDPL duties on the company: pass.** L5 b7 opens with «الواجبات في هذا الدرس تقع على الشركة التي ترسل» and ends
  with the employee's part: know how the company does it, and ask the manager. L5 b3 says «تأخذها الشركة قبل الرسالة
  الأولى». No line puts a PDPL duty on the employee personally.
- **No exception for existing customers: pass.** ت7 still sends the question to the manager.
- **No named enforcer for the new law: pass.** The Media Regulation Authority is named only for its own regulation's
  task (S5 Art. 3), not as the law's enforcer.

## Scores

| Dimension | Score | Location and evidence |
|---|---|---|
| 3 Link to the employee need | 3 | Every lesson is a desk moment for someone who writes, reviews or sends marketing: a one-line post (L1 b1), a colleague proposing ten five-star reviews two days before launch (L4 b1), a contest sheet of «ثلاثمئة رقم جديد» (L5 b1), a meeting nobody can settle (L6 b1). It is not 4 because whether these happen for this group in this company is the owner's call (rubric section 7, question 1; see review-1-B finding 1) |
| 4 Clear objectives | 4 | Goal field, six actions with conditions: «وأن تحدد قبل الإطلاق هدفا واحدا تقيس به النتيجة وتراجعها بعده». Each one can be seen in the work |
| 11 Quality of interactions | 4 | Practice asks for application to cases the lesson has not solved. Examples: rewriting the line (L1 b2), describing the reader of an after 8 pm offer (L1 b5), separating a provable note from an opinion (L2 b2 and b3), spotting the implied claim in a picture (L3 b2), a branching decision (L4 b2), a counterfactual "add one thing to the plan" (L6 b2). Scored items are all new situations |
| 12 Quality of feedback | 3 | Practice feedback gives the reason and the consequence in the situation: "The line got louder but not clearer" (L1 b2), «فمن نسي كلمة المرور لا يستطيع أن يتوقف» (L5 b4). Scored feedback gives a reason for each option, but four right-option lines restate the choice instead of naming the cue: ت3 «انتظرت الدليل قبل أن يقرأ العملاء الرقم», ت5, ت6, ت7. They are locked as published scored items |
| 13 Strength of assessment | 3 | New situations, distractors from real mistakes, guess chance about 3.8 percent. It is not 4 because of residuals carried from v2 (finding 3), one new English length cue (finding 1) and one new phrase echo (finding 2) |
| 14 Use at work | 4 | L7 b7 «احفظ الأسئلة السبعة حيث تكتب» and "Any of them you cannot answer is a question for your manager before anything goes out". L4 b6 steps, L6 b7 «اكتب الهدف قبل أن تبدأ» |

No score is below 3, so no root cause is needed.

## Probes

**1. The guessing employee** (scored items alone, no lessons):
- A careful option is visible in ت3 (hold the phrase), ت6 (keep every review and reply) and ت7 (ask the manager). In
  all three, both distractors are half-measures that look careful but break the course's rule:
  - ت3: soften to "most germs", or post now and ask for the report.
  - ت6: hold back only the negative reviews, or staff reviewing "like any customer".
  - ت7: consent taken from the service terms, or consent with the sender hidden.
  By the rubric's rule these items are not exposed.
- ت1: caution alone separates B from C (C is B plus an unprovable claim), and A against B still needs the
  one-reader-per-message rule.
- ت2: B is the only option with figures, which a test-wise reader might favour. But C also names the rival, and A
  sounds safe.
- ت4, ت5, ت8 and ت9 need the course's specific rule: next to the riyal and not in small print; "ad" at the start and
  not only the gift; pass the request on now; set the goal before launch and compare the cost.
- A smart non-learner gets about three or four of nine by general sense, and passing needs seven.

**2. Transfer**, one new situation per objective that the course does not mention:
- م1: a weekend offer for families in one district. L1 b4 and b5 prepare the learner to describe the reader before
  writing.
- م2: a brochure line "trusted by experts". L2 b7 asks "can I prove it" and "can the customer check it".
- م3: a before and after photo with "results in three days", and a free trial that renews. L3 b3 covers implied
  claims and evidence held beforehand; ت4 covers renewal terms.
- م4: an employee sharing an offer in a personal story, and a creator paid by commission. L4 b4 says the reader has a
  right to know «مدفوعا كان المنشور أو غير مدفوع»; L7 b3 covers the personal account.
- م5: offers to people who wrote in with a complaint. L5 b3 says «الرقم وصل إليك لغرض واحد».
- م6: a poster campaign in a mall. L6 b5 names channels that are hard to measure and asks the team to agree on one
  way to measure.
- The lessons prepare each case, and no scored item repeats a lesson example. The lesson settings moved away from
  the scored situations: the competition in L5 replaces the exhibition, which is ت8's setting, and first-time
  customers in L1 replace the companies and individuals of ت1.

## Findings

1. **Improvement, high confidence. ت4, English only.**
   - What is wrong: changing "the cancelling condition" to "the notice needed to cancel" made the right option the
     longest of the three (93 characters against 90 and 58; in v2 it was 91 against 92 and 58). The Arabic is
     unchanged and the right option there is not the longest (59 against 65 and 50). In English the right option is
     now the longest in four of nine items (ت3, ت4, ت5, ت6).
   - What satisfies the rubric: shorten the English right option, for example "Ask that the ad show the renewal
     amount and the notice period next to the one riyal". Make the matching change in its right-option feedback,
     which only shows after a right answer. That brings it back under option C and leaves three of nine.
2. **Improvement, low confidence. ت9 cue echoed by new lesson lines.**
   - What is wrong: the painted cue of ت9 is «ومديرك يريد أن يعرف بعدها هل كان يستحق». Version 3 adds the same words,
     paired with the answer, in L6 b5 («المقارنة بالتكلفة هي التي تقول هل كانت الحملة تستحق») and in the L7 b4
     right-option feedback («هي التي تقول هل كانت تستحق»). A learner can match the phrase instead of reasoning. The
     item still needs the before-launch rule to reject option B, and the principle is legitimate teaching, so this is
     not a ب4 failure.
   - What satisfies the rubric: keep the principle but word it in the lessons without the cue's verb. For example:
     «المقارنة بالتكلفة هي التي تقول هل عاد على الحملة أكثر مما صرف عليها».
3. **Improvement, medium confidence. Residuals carried from v2.** They were accepted then and are not new.
   - What they are:
     - ت1: option C is option B plus an unprovable claim (recorded in `acceptance-check.md`).
     - ت7: the right answer «أسأل مديري» is also the right answer in L5 b2. "Ask the manager" is never a wrong
       option anywhere in the course, so a test-wise learner can lean on it.
     - ت4: its terms-page distractor and its next-to-the-riyal answer mirror the options of L3 b4, and L3 b5 says
       "appears in the ad itself", which is close to ت4's explanation.
   - What satisfies the rubric: no change in this version, because the scored items must keep their published
     meaning. Record them for the parallel question bank (`retakes.md`, limits).
4. **For the source verifier (ب1 direction), medium confidence.**
   - What is wrong: two lines in the course are not in the evidence pack (`marketing-basics-v2/sources.md`):
     - L3 b7: the FTC reads an ad "the way a typical person would looking at its words and phrases and pictures".
     - L6 b5: "Some channels are hard to measure though such as print ads or word of mouth".
     `claims.md` records them from pages reopened on 25 December 2026 (S13 and S11).
   - A related point: L3 b3 now states «ودليله يكون في يدك قبل أن يخرج الإعلان لا بعده» as plain teaching. The pack
     asks for this to be shown as a safeguard taken from foreign examples. The label «فهو هنا مثال لا حكم» sits only
     inside the closed drawer L3 b7.
   - What satisfies the rubric: the verifier spot-checks both pages. It also decides whether L3 b3 needs a word that
     marks the line as practice and not Saudi law.
5. **Improvement, low confidence. Present tense in the law drawer, L2 b6.**
   - What is wrong: the last line, «ومن التضليل الذي يحظره ما يخص الجوائز» ("Among the misleading practices it
     bans"), reads in the present tense. The scope of the block's «وحين يعمل به» carries it, so the recorded limit
     holds, but it is the only such line.
   - What satisfies the rubric: «ويعد من التضليل حين يعمل به ما يخص الجوائز» and "Once in force it also counts as
     misleading".
6. **Important, medium confidence. ب2 direction: examples that could be read as company facts.**
   - What is wrong: version 3 sets every lesson in one company ("our services", "the company account", "the order
     log"). See `review-1-B.md` finding 1 for the locations and the fix.
   - What satisfies the rubric: the verifier and the owner decide ب2 on it.

## Strengths to keep

1. The published scored set is kept intact: the Arabic is identical, along with one attempt, the cues, 7 of 9 and the
   distinct flaws. The English edits remove the old length cue in ت2 and the possessive workaround "the warranty of
   our rival".
2. The lesson settings move away from every scored situation: the online competition in L5 b1, first-time customers
   and late workers in L1, and the Sunday meeting in L6. This keeps the assessment a test of transfer.
3. Application tasks that need the rule and not its words: the provable note in L2 b2 and b3, the picture as a claim
   in L3 b2, and the counterfactual in L6 b2, "The team goes back to launch day and can add one thing to the plan".
