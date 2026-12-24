Pass: A
Decision for this pass: reject

Course file: queue/course_b.py (Security Awareness). Brief: queue/brief_security.md. Lint: queue/lint_b.txt.
Locations use module M, lesson L (L1 to L8 counted across the course) and element number inside the lesson. In M4 L8 the elements are: 1 text, 2 Q1, 3 Q2, 4 Q3, 5 Q4, 6 Q5, 7 sources. This matches the lint's "العنصر 5" for Q4.

Why the decision is reject (rubric section 6). Any one of these is enough:
- Gates ب3 and ب4 fail. Gate ب7 also fails, with medium confidence.
- Two critical dimensions are below 3: dimension 4 = 1 and dimension 13 = 1. Dimension 3 = 2 is also below 3.
- Two dimensions are at 1: dimensions 4 and 13.

## Gates

**ب3 Objectives alignment: FAIL** (high confidence)
- The course objectives in PROGRAM "goal" are mostly not observable acts:
  - Line 1 is "أن تدرك أهمية الأمن السيبراني وتفهم مخاطره" / "Appreciate the importance of cyber security and understand its risks".
  - Line 3 is "وأن تعرف ما تفعله إذا شككت" / "Know what to do".
  - Only line 2, "وأن تحمي حساباتك بكلمات مرور قوية والتحقق متعدد العوامل", is an act, and it has no condition.
  - The brief lists six observable behaviors. The course goal does not carry behaviors 1, 2 or 6.
- A scored question measures something outside every objective: M4 L8 element 6 (Q5), "في أي عام أرسلت أول رسالة بريد إلكتروني". No lesson teaches this.
- Not every objective has a scored question that requires the act. Using the brief's behaviors as the intended objectives:
  - Behavior 2 (do not click, report, delete) has a practice question (M1 L3 element 4) but no scored question.
  - Behavior 6 (install updates) has a recall practice question (M3 L7 element 4) but no scored question.
  - Behavior 4 (turn on MFA) is scored only by a definition, Q3 "ماذا يضيف التحقق بخطوتين". No question asks for the decision to turn it on.
- The lint output has no objective-to-question matrix, so this mapping is the reviewer's own.

**ب4 Assessment integrity: FAIL** (high confidence)
- **The explanation or the feedback gives the answer away.** All five scored questions have attempts=2. The platform shows the explanation after a wrong answer, so in each question it is visible before the second attempt:
  - Q4: the explanation "تغيير كلمات مرور الحسابات المتأثرة فورا" restates the correct option "أغير كلمة المرور فورا". The lint flags this.
  - Q5: the explanation states the answer outright, "أرسلت عام 1971". The feedback on both wrong options, "البريد أقدم من ذلك", leaves 1971 as the only older choice.
  - Q1: the explanation "التحقق يكون ببيانات اتصال معروفة" paraphrases the correct option "أتحقق منه بطريقة أعرفها". The lint cannot see paraphrase.
  - Q2: the explanation "الطول والعشوائية وعدم التكرار" describes exactly the correct option "ثلاث كلمات عشوائية لا تستخدمها في حساب آخر".
  - Q3: the explanation "يجعل كلمة المرور المسروقة وحدها غير كافية" points to the correct option. The feedback on wrong option 2, "هو طريقة إضافية لا كلمة مرور أطول", names the correct option almost word for word.
- **Option shape:** the correct option is the longest in 9 of 12 single-answer questions (lint length_cue). In the scored set this holds for Q1, Q2 and Q3.
- **Distractors that are not real errors:**
  - Q4 option 3, "أطفئ الكهرباء في المبنى كله": no employee would choose it.
  - Q3 option 3, "نسخة احتياطية من البريد": rejected from the name of the feature alone.
  - Q4 option 2, "أنتظر حتى يحدث شيء", and Q2 option 2, "تاريخ ميلادك": rejected by common sense once framed as a test question.
- **Guessing:** five scored questions with 3 options and 2 attempts. Guessing gets each one right with probability 2/3, and the course needs 4 of 5 (3/5 = 60 is below 75). That gives 112/243, about 46 percent, matching the lint's guess_pass. The threshold is 10 percent, and the figure is before counting what the explanation gives away.
- **Pass mark:**
  - "pass_mark": 75 has no written justification anywhere.
  - The assessment intro (M4 L8 element 1) is wrong. It says "أربعة مواقف" when there are five questions.
  - It also says "تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة". Three correct answers give 60, below the pass mark. Under platform.md, completion depends on finishing the activities, not on correct answers.

**ب7 Justification for training: FAIL** (medium confidence)
- The brief gives one cause: "نقص المعرفة بعلامات الاحتيال وطريقة التحقق. لم يُحلل سبب آخر".
  - That cause covers behaviors 1, 2 and 5. It does not explain why employees do not use long unique passwords, turn on MFA or install updates (behaviors 3, 4 and 6).
  - On work accounts and devices, those three can depend on IT settings. The analysis does not show that training is the answer for half the behaviors.
- The brief puts "قناة الإبلاغ الداخلية" outside training: it is a company decision with no approved document. The course brings it inside at M1 L2 element 3 (notice):
  - "سياسة الشركة تلزمك بإبلاغ قسم تقنية المعلومات خلال ساعتين"
  - "ومن يتأخر في الإبلاغ يتعرض لإجراء إداري"
- The same notice is also a ب2 matter, which belongs to the source verifier. The decision does not depend on ب7, because ب3 and ب4 already fail.

## Scores

**3 Relevance to the employee's need: 2** (critical, below 3; medium-high confidence)
- The lessons map to the brief's behaviors. Most situations, though, are personal or generic rather than from the audience's work:
  - M1 L1 element 4: "حسابك سيغلق خلال ساعة".
  - M1 L2 element 4: a bank caller.
  - M1 L2 element 2: "رقمها الرسمي المطبوع على البطاقة أو كشف الحساب".
  - M3 L7 element 4: piled-up browser updates.
- Some content answers no need:
  - M1 L3 element 2: the word origin, "كلمة التصيد بالإنجليزية ظهرت في منتديات القراصنة".
  - Q5: the year of the first email.
- The one clearly work-based verification case (a manager asking for an urgent transfer) appears only in the assessment, Q1. No lesson practices it.
- Work situations do appear in places: M2 L4 "بريد العمل", M2 L5 "زميلك", M1 L3 "فاتورة غير مدفوعة".

**4 Clarity of objectives: 1** (critical, below 3; high confidence)
- PROGRAM "goal": "أن تدرك أهمية الأمن السيبراني وتفهم مخاطره" and "وأن تعرف ما تفعله". These are the rubric's anchor-1 verbs (understand, know).
- The only act, "تحمي حساباتك", has no condition.
- The lessons have no objectives of their own.
- The brief's observable behaviors, for example "يتحقق من الطلب غير المعتاد عبر قناة يعرفها هو قبل أي إجراء", were not carried into the course.

**11 Quality of interactions: 2** (high confidence)
- Most activities are recall, or copy the lesson text:
  - M2 L4 element 3, "أي اختيار أقوى": the steps say "ثلاث كلمات عشوائية".
  - M2 L5 element 3, "ما الصحيح": the text says "فلا تكفي كلمة المرور وحدها".
  - M3 L7 element 3, "لماذا يهم تثبيتها": restates text line 1.
  - Q3 is a definition. Q5 is trivia.
  - Q2 nearly repeats M2 L4's practice (random words, a birth date, a reused password).
  - Q4 nearly repeats M3 L6's practice (password typed into a scam page).
- Only Q1 (the manager's transfer request) and, partly, the M1 L2 practice ask for a rule to be applied to a case.

**12 Quality of feedback: 2** (medium confidence)
- Many options give a reason, for example M1 L2 "الرقم الذي يعطيك إياه قد يكون رقمه هو" and Q2 "تسرب حساب واحد يفتح الآخر".
- Several are appeals to authority or bare verdicts:
  - M1 L3 correct option: "هذا ما توصي به الإرشادات".
  - M2 L4 correct option: "هذه طريقة يوصي بها المركز البريطاني".
  - M2 L5 correct option: "هذه فائدته الأساسية".
  - Q5 correct option: "صحيح".
  - M1 L1 option 3: "الطول ليس من العلامات المذكورة".
- Few point to the cue in the situation. M1 L1's correct option is the exception: "الضغط بوقت قصير وطلب البيانات".

**13 Strength of assessment: 1** (critical, below 3; high confidence)
- Q2, Q3 and Q5 are recall. Q5 is not even taught.
- Q4 option 3 is implausible.
- The explanations give away the answer in all five scored questions, and attempts=2.
- The guess pass rate is 46 percent against a 10 percent threshold.
- The correct option is longest in Q1 to Q3.
- Only Q1 is a new situation.

**14 Applicability at work: 2** (medium confidence)
- There are concrete steps, for example M2 L5 element 2 "افتح إعدادات الأمان في الحساب وابحث عن خيار التحقق بخطوتين".
- There is no closing that returns the employee to work. The course ends with the test.
- The steps are written for personal banking (M1 L2 "المطبوع على البطاقة أو كشف الحساب").
- The most important work action, reporting, points to an unnamed procedure (M3 L6 element 2, "اتبع إجراء الإبلاغ المعتمد في شركتك"). No question tells the employee to ask their manager which procedure that is, while M1 L2 gives an invented rule instead.

## Probes

**Probe 1, the guessing employee.** The scored questions were answered as a smart person who had not studied.
- Q1: common sense and option length point to "أتحقق منه بطريقة أعرفها". Right.
- Q2: a birth date and a reused password are rejected by common sense. Right.
- Q3: the name "two step" gives the answer. The other options, "كلمة مرور أطول فقط" and "نسخة احتياطية", fall away. Right.
- Q4: "أطفئ الكهرباء" is absurd and "أنتظر" is rejected by sense. Right.
- Q5: not taught. It is general knowledge, and after a miss the explanation and feedback give the answer.
- Result: 4 of 5 without the course, which is 80 and above the 75 pass mark. With the second attempt and the explanations, passing is close to certain. The assessment does not measure the course.

**Probe 2, transfer.** Each case below is new and not in the course.
- Behavior 1: a supplier emails that its bank account has changed and asks for the next invoice to go to the new account.
  - The M1 L2 steps prepare the principle ("لا تستخدم الأرقام أو العناوين أو الروابط الموجودة في الرسالة نفسها").
  - Q1 is a real new work case.
  - The only in-lesson practice is a bank call, so transfer is partial.
- Behavior 2: an SMS about a delivery fee with a short link.
  - The principle is taught, but nothing scored checks it.
- Behavior 3: a colleague asks you to share your password so they can cover your work while you are away.
  - Not prepared. Q2 repeats the lesson's three-random-words practice almost word for word.
- Behavior 4: a sign-in approval prompt you did not start appears on your phone.
  - Not prepared. Q3 is a definition.
- Behavior 5: you opened an "invoice" attachment and something ran.
  - Partly prepared: change passwords, then report. But Q4 repeats the M3 L6 practice almost word for word.
- Behavior 6: a work laptop asks to restart for an update just before a meeting.
  - Not assessed. The M3 L7 practice is recall of why updates matter.
- Overall transfer is weak. Only Q1 tests a new situation.

## Findings

1. Blocking, high confidence, PROGRAM "goal".
   - Wrong: two of three objectives are unobservable ("تدرك" "تفهم" "تعرف"), and the third has no condition. The brief's six behaviors are not carried into the course.
   - To satisfy ب3 and dimension 4: each objective is an act seen at work, with its condition, matching the brief's behaviors 1 to 6.
2. Blocking, high confidence, M4 L8 element 6 (Q5).
   - Wrong: a trivia question outside every objective and not taught anywhere.
   - To satisfy ب3: remove it, or replace it with a scored question that requires an objective's act.
3. Blocking, high confidence, M4 L8.
   - Wrong: behaviors 2 (links, reporting) and 6 (updates) have no scored question. MFA is scored only by a definition (Q3).
   - To satisfy b3: every objective has at least one scored question that requires the act in a situation.
4. Blocking, high confidence, M4 L8 elements 2 to 6.
   - Wrong: with attempts=2, the explanations of Q1 to Q5 restate or paraphrase the correct option, or state it outright (Q5 "1971"). Wrong-option feedback also points to the answer (Q3 option 2 "هو طريقة إضافية", Q5 "البريد أقدم من ذلك").
   - To satisfy ب4: one attempt, or an explanation and feedback that state the principle and the cue in the situation without pointing to the remaining correct option.
5. Blocking, high confidence, M4 L8 Q4 option 3, Q3 option 3, Q4 option 2, Q2 option 2.
   - Wrong: distractors that common sense rejects ("أطفئ الكهرباء في المبنى كله", "نسخة احتياطية من البريد", "أنتظر حتى يحدث شيء", "تاريخ ميلادك").
   - To satisfy ب4: every distractor is a real error. The reviewer can name who makes it and why, for example a step done in the wrong order, or a half-right action.
6. Blocking, high confidence, M4 L8 overall (lint guess_pass).
   - Wrong: a 46 percent chance of passing by guessing, against a 10 percent threshold, before counting what the explanations give away.
   - To satisfy ب4: an assessment design whose computed guess pass rate is at or below the threshold the owner agrees. Otherwise turn the questions into unscored practice.
7. Blocking, high confidence, PROGRAM "pass_mark": 75 and M4 L8 element 1.
   - Wrong: no written justification for the pass mark. The intro says four situations and three correct answers "لإكمال الدورة", but there are five questions, passing needs 4 of 5, and completion does not depend on correct answers.
   - To satisfy ب4: a written justification of the pass mark that fits the question count, and an intro that states the real count and requirement.
8. Blocking, medium confidence, brief "سبب عدم حدوثها اليوم" and M1 L2 element 3.
   - Wrong: the need analysis gives no cause for behaviors 3, 4 and 6 ("لم يُحلل سبب آخر"). The course also puts the reporting channel, which the brief marks out of scope, inside the course with an invented rule.
   - To satisfy ب7: the brief shows for each behavior why it is not happening and that training addresses it, or marks it out of scope. The course keeps the reporting channel out, or turns it into a question for the employee's manager.
9. Blocking, medium-high confidence, M1 L1 element 4, M1 L2 elements 2 and 4, M3 L7 element 4, M1 L3 element 2, Q5.
   - Wrong: most situations are personal or generic (bank, card statement, unnamed account). Some content serves no need (word origin, the year of the first email).
   - To satisfy dimension 3 at 3 or more: each lesson answers a situation that really happens to the audience at work, such as work email, work accounts, or requests from managers, suppliers and colleagues.
10. Important, high confidence, M2 L4, M2 L5 and M3 L7 practices, plus Q2, Q3 and Q5.
    - Wrong: most activities are recall. Q2 and Q4 copy lesson practices.
    - To satisfy dimension 11 at 3 or more: most activities apply a rule to a case not seen before.
11. Important, medium confidence, M1 L3, M2 L4 and M2 L5 correct-option feedback, Q5 feedback, M1 L1 option 3.
    - Wrong: authority-only or bare feedback ("هذا ما توصي به الإرشادات", "صحيح"), and little pointing to the cue in the situation.
    - To satisfy dimension 12 at 3 or more: every option has a reason that names the cue the learner should have caught.
12. Important, medium confidence, end of the course and M3 L6 element 2.
    - Wrong: nothing returns the employee to work. Reporting points to an unknown procedure, with no question to take to the manager.
    - To satisfy dimension 14 at 3 or more: a work tool, a specific first step, or a question the employee takes to their manager (for example, which channel to use to report a suspicious message).
13. Important, high confidence, all single-answer questions (lint length_cue).
    - Wrong: the correct option is the longest in 9 of 12, including scored Q1 to Q3. It adds to Probe 1's result.
    - To satisfy ب4: options of similar length that differ in meaning, not in detail.

## Seen for other gates, not decided here

- **ب2 (source verifier and owner).** M1 L2 element 3 (notice) states an internal policy ("خلال ساعتين" and "إجراء إداري"). The brief says "الوثائق الداخلية المعتمدة: لا شيء". The notice also contradicts M3 L6's "اتبع إجراء الإبلاغ المعتمد في شركتك". It looks blocking in that direction.
- **ب1 (source verifier).** These need checking against the sources:
  - M1 L1 element 1, "وتسعون بالمئة من الاختراقات في الشركات تبدأ برسالة احتيالية": a figure, and I cannot see which listed source supports it.
  - M3 L7 element 1, "أفضل دفاع ضد البرامج التي تسجل ما تكتبه": a superlative. That lesson cites NCSC_WORDS, the three-random-words blog post, for an updates lesson.
  - M1 L3 element 2 (the word origin) and Q5 (1971): no listed source appears to cover them.
  - The four CISA source tuples (CISA_PHISHING, CISA_PASSWORDS, CISA_MFA, CISA_UPDATES) have no dates. platform.md says the helper then writes the launch courses' date, so the date shown would be wrong.
  - NCSC_SPOT and NCSC_PHISHING were reviewed in 2022.
- **ب5 (lint).** The lint shows warnings only, no errors, including same_opening (all 8 lessons start with text) and same_shape (L4 to L7). M1 L2 element 2, step 3, says "أنه المكالمة", which reads as a misspelling of the instruction to end the call.

## Strengths to keep

1. M1 L2 element 4, option 3, "أطلب منه رقما أعاود الاتصال عليه", with the feedback "الرقم الذي يعطيك إياه قد يكون رقمه هو". A real, plausible error with a clear reason.
2. M4 L8 Q1, a manager's urgent transfer request. The only scored item that puts a new work situation in front of the employee and asks them to apply the verify rule. Its distractor "أرد على الرسالة نفسها لأتأكد" ("الرد يصل إلى المحتال نفسه") is a real error.
3. M3 L6 element 2, step 3, "اتبع إجراء الإبلاغ المعتمد في شركتك وأبلغ الجهة المعنية فيها". It defers to the company's procedure instead of inventing one, which fits the brief's scope.
