# Review of course_c.py, pass A (alignment and assessment), run 1

Pass: A
Decision for this pass: reject

Rule applied (rubric section 6): reject on any failed gate, on a score below 3 in a critical dimension (1, 3, 4, 13), or on a score of 1 in two or more dimensions. Here gates ب3 and ب4 fail, and critical dimensions 3 (score 2), 4 (score 2) and 13 (score 1) are below 3. Any one of these is enough to reject.

How locations are written: M is the module, L is the lesson inside the module, and "el" numbers the blocks from 1 in file order (the lint uses the same numbering). The scored questions in M4 L1 are Q1 to Q5, which are el 2 to el 6.

Files read: the agent definition, rubric.md, register.md, platform.md, course_c.py, brief_marketing.md and lint_c.txt. No examples of the owner's earlier decisions were provided.

---

## Gates

### ب3 objectives alignment: FAIL (confidence high)

The objectives are the six behaviours in the brief. The course file states them only in its "goal" field, and it states them differently.

| Objective (brief) | Exercise | Scored question that requires the action |
|---|---|---|
| 1 describes the target market specifically | M1 L1 el 3, a practice question (the Paris flower shop) | none |
| 2 identifies the advantage after looking at competitors | M1 L2 el 2, a practice question, but it asks for recall: "ما الذي يعد ميزة تنافسية بحسب الإرشادات" | none |
| 3 checks the evidence for a claim before publishing | M2 L1 el 3, a practice question | Q1 (recall) and Q5 (defective; see ب4) |
| 4 discloses the connection when recommending | M2 L2 el 3, a practice question | Q2 |
| 5a sends marketing only to people who agreed | none (only one step line, M3 L1 el 2: "أرسل رسائل التسويق لمن وافق على استقبالها") | none |
| 5b stops at once when someone opts out | M3 L1 el 3, a practice question **keyed to the opposite action** | Q3 |
| 6 measures return by comparing costs with revenue | M3 L2 el 2, a practice question (close to recall) | Q4 (recall) |

Why it fails:
- Objectives 1 and 2 have no scored question.
- The consent half of objective 5 has neither an exercise nor a question.
- The only exercise for objective 5 rewards the behaviour the objective forbids (finding 1).
- The course goal states objective 2 as "وتعرف ما يميز العمل عن المنافسين", which is not an observable action.

One condition holds: no question measures anything outside the objectives.

### ب4 assessment integrity: FAIL (confidence high)

Each of the four conditions fails.
- **a. The answer is exposed in the explanation or feedback.** Q1, Q3, Q4 and Q5 allow `attempts=2`, and the platform shows the explanation even after a wrong answer (platform.md section 3).
  - The Q1 explanation "الدليل مطلوب قبل النشر" restates the correct option "قبل نشر الإعلان".
  - The Q4 explanation "مقارنة تكاليف التسويق والمبيعات بالإيرادات تبين العائد" restates "بمقارنة التكاليف بالإيرادات".
  - The Q3 explanation "والرسائل غير المرغوب فيها ممنوعة" rules out one of the two wrong options before the second attempt.
  - The lint confirms the word-for-word cases (answer_repeated in el 2 and el 5, and explanation_after_wrong: 4).
- **b. Every wrong option is a real error.**
  - Q5 has no correct option at all (finding 2).
  - Q4 "بعدد الألوان في الإعلان" and Q2 "أكتب المراجعة باسم آخر" are mistakes I cannot name anyone making.
- **c. There are enough scored questions to decide.** There are five questions, each with three options and two attempts, and the pass mark is 75, so a learner needs four right. The chance of passing by guessing is 46 percent (lint guess_pass). My own calculation agrees: each question is passed by guessing with probability 1/3 + 2/3 x 1/2 = 2/3, so passing four or five of five has probability 112/243, about 46 percent. The proposed limit is 10 percent, and the questions were not turned into unscored practice.
- **d. The pass mark is justified in writing.** Neither the brief nor the file justifies it. The intro (M4 L1 el 1) also tells learners the wrong requirement: "أربعة مواقف من الدروس السابقة / تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة".
  - There are five scored questions.
  - Three of five is 60, below 75, so four are needed (platform.md section 4: the score is rounded down).
  - The pass mark decides passing, not completion.

### ب7 training is the answer: PASS (confidence low)

- The brief says "سبب عدم حدوثها اليوم: نقص المعرفة بالقواعد الأساسية. لم يُحلل سبب آخر." and "ما ليس تدريبًا: سياسة الشركة في رسائل التسويق قرار للشركة".
- The course keeps that policy out of its scope: M3 L1 el 1 says "وما تسمح به الشركة في رسائلها التسويقية قرار تحدده سياستها", and line 2 of the file header says the same.
- It passes narrowly. A knowledge gap makes training at least part of the answer, but the brief asserts that cause rather than showing it, and it says outright that no other cause was analysed. See finding 13.

---

## Scores

| Dimension | Score | Location and quoted evidence |
|---|---|---|
| 3 relevance to the employee's need (critical) | 2 | Two lessons do answer real situations for this audience: M2 L1 el 3 "كتب زميل في منشور أن خدمتكم الأسرع في المدينة" and M2 L2 el 3 "تريد أن توصي بخدمة جديدة لشركتك في حسابك الشخصي". The rest do not. M1 L1 el 3 is set in "متجر زهور صغير في باريس وتريد الإعلان في محطات المترو", which is not the named audience's work. M1 L2 and M3 L2 have no situation at all. M1 L1 el 2 includes "تاريخ الإعلان ... ظهر عام 1477", which serves no need. For objectives 1, 2 and 6, neither the brief nor the course shows when a non-specialist employee actually does this work |
| 4 clarity of objectives (critical) | 2 | The course goal uses "وتعرف ما يميز العمل عن المنافسين" (know) and "وأن تحترم الموافقة" (vague). The brief's behaviours use observable verbs ("يصف" "يحدد" "يتحقق" "يفصح" "يرسل" "يقيس") but give no conditions, for example "يصف السوق المستهدف وصفًا محددًا" with no work product or standard. "How would I see them do it" fails for "تعرف" and is unclear for "تحترم". The goal also differs from the brief's list |
| 11 quality of interactions | 2 | Most activities are recall: M1 L2 el 2 "بحسب الإرشادات", M3 L2 el 2 "كيف تعرف هل الحملة مجدية" (its correct option restates the lesson line), Q1 "متى يجب أن يتوفر دليل الادعاء الإعلاني", Q4 "كيف يقاس عائد التسويق" and Q5. Only M2 L1 el 3 and M2 L2 el 3 ask the learner to apply a rule to a case |
| 12 quality of feedback | 2 | Q2 gives only right or wrong: "إجابة صحيحة" / "إجابة خاطئة". The M3 L1 el 3 feedback teaches the wrong action: "الأفضل أن تحاول الاحتفاظ بالعميل أولا". The Q5 feedback "كل ما سبق شروط" contradicts its own key. Elsewhere options do carry a reason (for example M2 L2 el 3 "الصدق لا يغني عن الإفصاح عن العلاقة"), but none points to the signal in the situation; M2 L1 el 3 restates "الدليل مطلوب قبل نشر الإعلان" and never names "الأسرع في المدينة" as a factual claim someone can check |
| 13 strength of assessment (critical) | 1 | All three conditions of the bottom anchor are present: recall questions (Q1, Q4, Q5), implausible wrong options (Q4 "بعدد الألوان في الإعلان"), and answers exposed in explanations before a second attempt (Q1, Q3, Q4). The guessing pass rate is 46 percent, and Q5 has no correct answer |
| 14 transfer to work | 2 | The course ends on the scored questions and the sources (M4 L1 el 7). There is no tool, no first step and no question to take to the manager. M3 L1 el 1 names the policy gap but does not turn it into a question for the manager. One concrete action does carry to work: M2 L2 el 2 "إذا تحدثت عن منتجات الشركة في حساباتك فاذكر أنك تعمل فيها" |

---

## Probes

### Probe 1: the guessing employee

I answered the five scored questions as a smart person who had not studied the lessons.
- **Q1** "متى يجب أن يتوفر دليل الادعاء الإعلاني": "قبل نشر الإعلان" follows from common sense and from the word "يجب" in the question. Answered without the course.
- **Q2**: "أذكر أنني أعمل في الشركة" is the obviously honest answer, and "أكتب المراجعة باسم آخر" is plainly dishonest. Answered without the course.
- **Q3**: the word "أحترم" in "أحترم طلبه وأوقف الرسائل" signals the right answer, and both other options visibly ignore the customer's request. It is also the longest option. Answered without the course.
- **Q4**: the word "عائد" points to costs against revenue, and "الألوان" is absurd. The right option is the longest. Answered without the course.
- **Q5**: no option is logically correct, so a test-taker falls back on the habit that "كل ما سبق" is often right. The item is answered by test-wiseness, not by knowledge.

Result: four of five questions can be answered without the course, and four right is a pass. Option shape adds a cue as well: the right answer is the longest in 6 of 11 single-answer questions (lint length_cue).

### Probe 2: transfer

For each objective I imagined a new situation from the audience's work that the course does not mention, and asked whether the course prepares the employee for it.
1. **Objective 1.** An employee is asked who a brochure for a local exhibition stand should address. The course gives only "كن محددا" and one practice question where the wrong option is "كل الناس". No scored item checks this. **Weak.**
2. **Objective 2.** A prospective client asks in a meeting why the company and not a named competitor. The course lists kinds of advantage but has no activity that compares against competitors. **Weak.**
3. **Objective 3.** A colleague's draft caption says a product lasts twice as long, and no test was done. The M2 L1 lesson and its practice question do prepare for this. Q1 tests the rule as recall, not this kind of case. **Partly prepared.**
4. **Objective 4.** An employee receives a free product from a partner and wants to post about it. The M2 L2 text covers "منتج مجاني". Q2 almost repeats the practice question: "توصي بمنتج شركتك في حسابك الشخصي" against "تريد أن توصي بخدمة جديدة لشركتك في حسابك الشخصي". **Taught, but the assessment does not measure transfer.**
5. **Objective 5.** An employee collected phone numbers at an event and wants to send them an offer. There is no exercise on consent. For opting out, the practice question teaches the wrong action. Q3 repeats the practice situation and its wrong options ("رسالة أخيرة" and "قائمة أخرى"), but with the opposite key. **Not prepared, and the course contradicts itself.**
6. **Objective 6.** A manager asks whether last month's paid post was worth it. The course gives the principle in one line, but there is no case with costs and results, and both items are recall. **Weak.**

The lesson is titled "مواقف من العمل", yet Q1, Q4 and Q5 have no situation.

---

## Findings

1. **Blocking. Confidence high. Location: M3 L1 el 3, the practice question in "رسائل التسويق والموافقة".**
   - What is wrong: the key is reversed. The option marked correct is "أرسل له رسالة أخيرة بعرض خاص", with the feedback "رسالة أخيرة بعرض جيد قد تقنعه بالبقاء". The behaviour the brief asks for, "أوقف إرسال الرسائل إليه فورا", is marked wrong, with the feedback "الأفضل أن تحاول الاحتفاظ بالعميل أولا". This contradicts the same lesson's step "لا ترسل رسائل متكررة غير مرغوب فيها" and the scored Q3, where the same option is wrong. As a result, objective 5 has no valid exercise, and a learner who trusts the practice question loses a scored point.
   - What would satisfy the rubric: the key and the feedback agree with objective 5 and with Q3.
2. **Blocking. Confidence high. Location: M4 L1 el 6 (Q5), "أي مما يلي ليس من شروط الادعاء الصادق".**
   - What is wrong: no option is correct. The feedback on options 1 and 2 says "هذا شرط", so the keyed option "كل ما سبق" claims that both are not conditions, yet its own feedback says "كل ما سبق شروط". The question also uses a negated stem and an "all of the above" option (lint all_of_above and negated_stem). A learner who understood M2 L1 cannot reach the key by reasoning.
   - What would satisfy the rubric: one defensible correct option, wrong options that are real errors, no "all of the above" option, and no negated stem.
3. **Blocking. Confidence high. Location: Q1, Q3, Q4 and Q5 (M4 L1 el 2, 4, 5 and 6).**
   - What is wrong: each question allows a second attempt, and its explanation, which the platform shows after a wrong answer, restates or narrows down to the correct option (quotes are under ب4 a).
   - What would satisfy the rubric: explanations that state the principle without restating the option, or one attempt per question (platform.md section 6).
4. **Blocking. Confidence high. Location: the whole M4 L1 design.**
   - What is wrong: the chance of passing by guessing is 46 percent against a proposed limit of 10 percent (five questions, three options, two attempts, pass mark 75). That figure does not yet count what the explanations reveal. This is the register's banned "تقييم ختامي من أربعة أسئلة متتالية" with one more question added.
   - What would satisfy the rubric: an assessment design whose guessing probability is calculated, written down and within the owner's limit. Otherwise the questions become unscored practice.
5. **Blocking. Confidence high. Location: Q4 option 3, Q2 option 3, and the scored set as a whole.**
   - What is wrong: some wrong options are mistakes nobody makes ("بعدد الألوان في الإعلان" and "أكتب المراجعة باسم آخر"), and the wording or length of the options points to the right answer (Probe 1).
   - What would satisfy the rubric: every wrong option is a real mistake whose maker the reviewer can name, and option lengths are close to one another.
6. **Blocking. Confidence high. Location: M1 L1, M1 L2, M3 L1 and M4 L1.**
   - What is wrong: objectives 1 and 2 have no scored question. The consent half of objective 5 has neither an exercise nor a question. The M1 L2 el 2 exercise asks what "the guidance" lists, not for the action "يحدد ميزة العمل بعد النظر في المنافسين".
   - What would satisfy the rubric: every objective has at least one exercise and at least one scored question that require the action.
7. **Blocking. Confidence high. Location: M4 L1 el 1, and `pass_mark` 75 in PROGRAM.**
   - What is wrong: there is no written justification for the pass mark, and the visible intro gives the wrong count and threshold: "أربعة مواقف" and "ثلاث إجابات صحيحة لإكمال الدورة" against five questions, where four are needed to pass.
   - What would satisfy the rubric: a written justification of the pass mark, and visible text that matches the real number of questions and the real requirement.
8. **Important. Confidence high. Location: Q2 and Q3 against M2 L2 el 3 and M3 L1 el 3; Q1, Q4 and Q5.**
   - What is wrong: transfer is weak. Q2 and Q3 repeat the practice situations almost word for word. Q1, Q4 and Q5 test recall of a rule with no situation, in a lesson titled "مواقف من العمل".
   - What would satisfy the rubric: scored questions built on new situations from the audience's work that require applying the rule.
9. **Important. Confidence high. Location: Q2 (M4 L1 el 3), and the option feedback across the course.**
   - What is wrong: Q2's feedback is only "إجابة صحيحة" or "إجابة خاطئة". Elsewhere the feedback restates the rule and never points to the signal in the situation.
   - What would satisfy the rubric: every option gives a reason that points to the signal the learner should have noticed in the situation.
10. **Important. Confidence high. Location: M1 L1 el 3, M1 L1 el 2, M1 L2 el 2 and M3 L2 el 2.**
    - What is wrong: dimension 3. The practice situation is a flower shop in Paris. The history-of-advertising item serves no need. Two lessons have no situation at all.
    - What would satisfy the rubric: every lesson answers a situation that really happens to the named audience. For objectives 1, 2 and 6, the brief should show when a non-specialist does this work. This is owner question 1 in rubric section 7.
11. **Important. Confidence high. Location: PROGRAM "goal", and the brief's list of behaviours.**
    - What is wrong: dimension 4. The goal uses "تعرف" and "تحترم". The brief's verbs are observable but have no conditions, and the goal does not match the brief.
    - What would satisfy the rubric: every objective is an observable action with its condition, stated the same way in the brief and in the course.
12. **Important. Confidence high. Location: M1 L2 el 2, M3 L2 el 2, Q1, Q4 and Q5.**
    - What is wrong: dimension 11. Most activities ask for recall; only M2 L1 el 3 and M2 L2 el 3 ask the learner to apply a rule.
    - What would satisfy the rubric: activities that ask the learner to apply the rule to a new case.
13. **Important. Confidence low. Location: the brief, "سبب عدم حدوثها اليوم".**
    - What is wrong: ب7 passes only narrowly. The cause is asserted and "لم يُحلل سبب آخر". Behaviours 5 and 6 may depend on access to messaging tools, to cost and revenue data, and to a company policy the brief says does not exist, rather than on knowledge alone.
    - What would satisfy the rubric: a needs analysis that shows the knowledge gap is the cause, or part of it. The owner should confirm.
14. **Important. Confidence medium. Location: the end of the course (M4 L1 el 7), and M3 L1 el 1.**
    - What is wrong: dimension 14. Nothing returns the employee to work, and the stated policy gap is not turned into a question the employee raises with the manager.
    - What would satisfy the rubric: a work tool, a specific first step, or a question for the manager.

---

## Strengths to keep

1. M2 L1 el 3: the situation "كتب زميل في منشور أن خدمتكم الأسرع في المدينة" is realistic and asks the learner to apply the rule. Its wrong options are real mistakes: "أنشره وأبحث عن الدليل إن سأل أحد" and "أكتفي بثناء عميل راض".
2. M2 L2 el 3: the wrong option "أوصي بها دون ذكر عملي لأن رأيي صادق" is a genuine misconception, and its feedback names why it is wrong: "الصدق لا يغني عن الإفصاح عن العلاقة".
3. M3 L1 el 1: "وما تسمح به الشركة في رسائلها التسويقية قرار تحدده سياستها" keeps company policy out of the course, as the brief's non-training item requires.

---

## Outside this pass (observed only, not decided)

- **ب1 (source verifier):**
  - M3 L2 el 1 says "ويجب مراجعة خطة التسويق كل ثلاثة أشهر وإلا تراجعت المبيعات بمقدار الثلث". This looks like a claim that goes beyond its only source, SBA_PLAN.
  - M1 L1 el 2 gives the 1477 printed-advertisement fact, but the lesson's sources (the two SBA pages) do not appear to cover it.
  - The keyed answer in M3 L1 el 3 contradicts ASA_DATA as the lesson itself presents it.
- **ب6 (pass B):** if an employee followed the keyed answer in M3 L1 el 3 and sent an offer after an unsubscribe request, it could harm the company.
- **ب5 (lint):** the lint reports no errors, only warnings. On the four axes the design looks like the registered courses: every lesson opens with text, the core activity is explanation then a practice question, there is no thread, and the course ends with a final lesson of scored questions with three options, two attempts and a pass mark of 75. The difference from other courses is for the lint to judge.
