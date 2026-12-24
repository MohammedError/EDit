# Review of course_b.py (Security Awareness), pass A

Pass: A (alignment and assessment)

Decision for this pass: **reject**

The decision comes from the rule in rubric section 6. Gates ب3 and ب4 fail, and ب7 also fails with medium confidence. Critical dimension 4 scores 2 and critical dimension 13 scores 1. Any one of these is enough to reject on its own.

Files read: rubric.md, register.md, platform.md, course_b.py, brief_security.md and lint_b.txt. No examples of the owner's earlier decisions were provided.

How locations are written:
- M means module and L means lesson. Blocks are counted from 1, the same way the lint counts them.
- The final assessment is M4 L1:
  - block 1 is text
  - Q1 is block 2
  - Q2 is block 3
  - Q3 is block 4
  - Q4 is block 5
  - Q5 is block 6
  - block 7 is sources
- All five questions are required, because `question()` is required by default. Each is worth 1 point, with 3 options and `attempts=2`. `pass_mark` is 75.
- The practice items in the other lessons are not scored.

## Gates

### ب3 Objectives alignment: FAIL (confidence high)

**1. The objectives cannot be observed.**
- The course has no lesson-level objectives, so the three lines in PROGRAM `goal` are its objectives.
- Line 1 is «أن تدرك أهمية الأمن السيبراني وتفهم مخاطره» ("Appreciate the importance of cyber security and understand its risks").
- Line 3 is «وأن تعرف ما تفعله إذا شككت أنك تعرضت للاحتيال» ("Know what to do").
- Nobody can see line 1 happen in daily work, and no practice or question asks for it.

**2. Not every objective has a practice and a scored question that ask for the action.** Here is the mapping against the six behaviours in the brief:

| Behaviour in the brief | Practice | Scored question |
|---|---|---|
| 1 Check an unusual request through a channel you already know | M1 L2 block 4 | Q1 |
| 2 Leave links and attachments alone, report the message, then delete it | M1 L3 block 4 | **none** |
| 3 Use a long password that is different for each account | M2 L1 block 3 | Q2 |
| 4 Turn on multi-factor authentication | M2 L2 block 3 asks what its benefit is | Q3 asks for a definition, «ماذا يضيف التحقق بخطوتين», and not for the action |
| 5 If you think you were scammed, change the password and report | M3 L1 block 3 | Q4 |
| 6 Install updates soon | M3 L2 block 3 asks why, «لماذا يهم تثبيتها» | **none** |

**3. One scored question measures something outside the objectives.**
- Q5 is «في أي عام أرسلت أول رسالة بريد إلكتروني», and the answer is 1971.
- It matches no goal line and no behaviour in the brief, and no lesson teaches it.

### ب4 Assessment integrity: FAIL (confidence high)

All four conditions of the gate fail.

**1. The answer is given away.** With `attempts=2`, the explanation appears after a wrong answer (platform.md section 3), so the learner reads it before the second try. In every question, the explanation or the feedback leads to the right option:
- **Q1:** «والتحقق يكون ببيانات اتصال معروفة لا من الرسالة نفسها». This rules out option 3 and describes option 1.
- **Q2:** «الطول والعشوائية وعدم التكرار بين الحسابات المهمة». This rewords the right option, «ثلاث كلمات عشوائية لا تستخدمها في حساب آخر».
- **Q3:** «يجعل كلمة المرور المسروقة وحدها غير كافية». The feedback on option 2 also gives the answer: «هو طريقة إضافية لا كلمة مرور أطول».
- **Q4:** «تغيير كلمات مرور الحسابات المتأثرة فورا». The lint flags `answer_repeated` here in both Arabic and English, and also in the feedback on option 3.
- **Q5:** «أول رسالة بريد إلكتروني أرسلت عام 1971». The feedback on both wrong options, «البريد أقدم من ذلك», leaves only one possible answer.
- **Option length:** the right option is the longest in Q1, Q2 and Q3. Across the course it is the longest in 9 of 12 single-answer questions (lint `length_cue`).

**2. Some wrong options are not real mistakes.**
- Q4 option 3, «أطفئ الكهرباء في المبنى كله»: I cannot name anyone who would choose this, or why.
- Q5 options «1990» and «2001» are not mistakes anyone makes in their work.
- Q3 option 3, «نسخة احتياطية من البريد», is weak.

**3. There are too few scored questions to decide who has learned.**
- Five scored questions, three options each, two attempts and a pass mark of 75 give a 46 per cent chance of passing by guessing.
  - Source: the lint `guess_pass` warning.
  - My own check: 2 in 3 per question, at least 4 of 5 needed, so 112 in 243.
- The suggested limit is 10 per cent.
- This figure does not yet count the giveaway explanations. With them, the second try is almost a sure pass.
- The questions were not changed into unscored practice either.

**4. Nothing in the file explains why the pass mark is 75.**
- The intro is also wrong. M4 L1 block 1 says «أربعة مواقف من الدروس السابقة تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة».
- There are five scored questions, not four.
- Three right out of five gives 60, which is below 75, so passing actually needs four.
- The pass mark decides passing, not completing the course.

### ب7 Training is the answer: FAIL (confidence medium)

**1. The needs analysis is thin.**
- The brief gives one cause, a lack of knowledge, and then says «لم يُحلل سبب آخر».
- So the first condition is met in name only.
- Example of what was not checked: can employees turn on MFA and install updates on work systems themselves, or does IT control that?

**2. The course brings a non-training matter inside its scope.**
- The brief says the internal reporting channel and the approved tools are company decisions, outside training, and have no approved documents.
- The notice in M1 L2 block 3 turns the reporting channel into a firm rule: «سياسة الشركة تلزمك بإبلاغ قسم تقنية المعلومات خلال ساعتين من وصول أي رسالة مريبة ومن يتأخر في الإبلاغ يتعرض لإجراء إداري».
- This contradicts M3 L1 block 2, which says «اتبع إجراء الإبلاغ المعتمد في شركتك».
- M2 L1 block 2 recommends a password manager for work accounts, which is an approved-tools decision.
- The course never says what lies outside its scope.

The decision does not depend on this gate. ب3 and ب4 already decide it.

### Seen in the direction of gates this pass does not decide

**ب1 Accuracy, for the source verifier:**
- M1 L1 block 1 has a statistic: «وتسعون بالمئة من الاختراقات في الشركات تبدأ برسالة احتيالية». I see no source in the lesson that matches it.
- M3 L2 block 1 says «أفضل دفاع ضد البرامج التي تسجل ما تكتبه», a "best defence" claim. This lesson cites CISA_UPDATES and NCSC_WORDS, and NCSC_WORDS is a blog post about passwords, not updates.
- M1 L3 block 1 says «وإذا بدت الرسالة مريبة فالأرجح أنها احتيال».
- M1 L3 block 2 explains where the word phishing comes from. The lesson cites only CISA_PHISHING and NIST.
- The year 1971 in Q5 appears in none of the sources for M4 L1.
- Four sources are passed without dates: CISA_PHISHING, CISA_PASSWORDS, CISA_MFA and CISA_UPDATES. According to platform.md, the helper then fills in the launch courses' date.
- NCSC_SPOT and NCSC_PHISHING carry «روجع 5 سبتمبر 2022».

**ب2 Internal truth, for the verifier and the owner:** M1 L2 block 3 states an internal policy and a disciplinary penalty. The brief says «الوثائق الداخلية المعتمدة: لا شيء».

**ب5 Platform and language, for the lint:**
- The lint reports no errors.
- Warnings:
  - `answer_repeated` (Q4)
  - `length_cue`
  - `explanation_after_wrong` (5 questions)
  - `guess_pass` (46)
  - `same_opening` (all 8 lessons start with text)
  - `same_shape` (lessons 4 to 7)
- There is also a `no_image` note.

## Scores

| Dimension | Score | Location and quoted evidence |
|---|---|---|
| 3 Relevance to employee need | **3** (medium) | Each of the seven teaching lessons matches one behaviour in the brief: M1 L1 signs, M1 L2 checking, M1 L3 links, M2 L1 passwords, M2 L2 MFA, M3 L1 after a scam, M3 L2 updates. Some situations come from work: Q1 «رسالة من مدير تطلب تحويلا عاجلا», M2 L1 block 3 «بريد العمل», M1 L3 block 4 «فاتورة غير مدفوعة». It does not reach 4 for these reasons: (a) some situations come from personal life while the audience is at work, such as the bank call in M1 L2 block 4, «المطبوع على البطاقة أو كشف الحساب» in M1 L2 block 2, and «اسم ابنك وسنة ميلاده» in M2 L1 block 3; (b) M3 L2 assumes the employee controls updates on the device; (c) two elements meet no need: the word history in M1 L3 block 2, and Q5 |
| 4 Clarity of objectives | **2** (high that it is below 3; medium on choosing 2 over 1) | Two of the three goal lines use the verbs that define score 1: «تدرك أهمية الأمن السيبراني وتفهم مخاطره» and «تعرف ما تفعله». The third, «تحمي حساباتك بكلمات مرور قوية والتحقق متعدد العوامل», is an action but has no condition. Behaviours 1, 2 and 6 from the brief are not among the objectives at all |
| 11 Quality of interactions | **2** (medium-high) | Only Q1 asks the learner to apply the rule to a case the lessons did not show. In the practice questions, the right option repeats the steps printed just above it on the same page: M1 L3 block 4 «لا أفتح المرفق وأبلغ عن الرسالة ثم أحذفها» repeats steps 1 to 3 of block 3; M2 L1 block 3 «ثلاث كلمات عشوائية» repeats step 2 of block 2; M3 L1 block 3 repeats steps 1 and 3 of block 2. These ask only for recall: M2 L2 block 3 «ما الصحيح», M3 L2 block 3 «لماذا يهم تثبيتها», Q3 (a definition), and Q5 (a fact never taught) |
| 12 Quality of feedback | **2** (medium) | Every option has feedback, and some of it ties the reason to a signal in the situation, as in M1 L2 block 4: «معرفة اسمك لا تثبت هويته» and «الرقم الذي يعطيك إياه قد يكون رقمه هو». The right options mostly point to an authority instead of giving a reason: M1 L3 «هذا ما توصي به الإرشادات», M2 L1 «هذه طريقة يوصي بها المركز البريطاني», M2 L2 «هذه فائدته الأساسية», Q5 «صحيح». Some feedback on wrong options only repeats the rule: M1 L3 «لا ترد على الرسالة المريبة» and M1 L1 «الطول ليس من العلامات المذكورة» |
| 13 Strength of assessment | **1** (high) | Every marker of score 1 is present. It asks for recall (Q3, Q5). It has an implausible wrong option (Q4 «أطفئ الكهرباء في المبنى كله»). The explanation gives the answer away before the second try in all five questions. The situations are taken from the lessons: block 1 even says «من الدروس السابقة»; Q4 is almost word for word the M3 L1 block 3 practice («ضغطت رابطا ... وأدخلت فيها كلمة مرور بريدك»); Q2 repeats M2 L1 block 3. The chance of passing by guessing is 46 per cent |
| 14 Use in daily work | **3** (medium) | There are clear first steps the employee can take tomorrow, such as M2 L2 block 2 «افتح إعدادات الأمان في الحساب وابحث عن خيار التحقق بخطوتين», plus M2 L1 block 2 and M3 L1 block 2. It does not reach 4 for these reasons: (a) there is no question to ask the manager about the reporting procedure, which no document covers; the course invents one instead in M1 L2 block 3; (b) there is no tool to keep; (c) the course ends on the trivia question Q5 and not back at the employee's work |

## Probes

### Probe 1: the guessing employee

I answered the five scored questions without reading the lessons.
- **Q1:** "check first" is the expected answer, and it is also the longest option.
- **Q2:** most people already know that birthdays and reused passwords are bad.
- **Q3:** the name "two step" gives away "a second way".
- **Q4:** one wrong option is absurd and the other is "wait".
- **Q5:** the lessons never teach it, so studying does not change the chance of getting it right.

So Q1 to Q4 can be answered with common sense and by the shape of the options. On top of that, the second try hands over the answer through the explanation and the feedback.

A smart employee who did not study can expect 100 per cent. The assessment does not measure what the course teaches.

### Probe 2: transfer

For each behaviour in the brief, I wrote one new work situation that the course does not mention.

| Behaviour | New situation | What the course does |
|---|---|---|
| 1 | A supplier emails to say their bank details have changed and asks you to update the payment record | M1 L2 steps and Q1 prepare the employee fairly well. This is the best-covered behaviour |
| 2 | A link to a shared document arrives from a known colleague's real account and asks you to sign in | The course covers only unexpected messages from strangers (M1 L3 «لم تتوقعها»). Not prepared, and not measured |
| 3 | The employee is setting up a new HR portal account and wants to reuse the email password | The steps prepare it, but Q2 repeats the M2 L1 practice, so transfer is not measured |
| 4 | A sign-in approval request arrives that you did not start | The MFA lesson covers only turning it on and its benefit, and Q3 is a definition. Not prepared |
| 5 | You opened an attachment and something odd happened, but you typed no password | M3 L1 covers only the case where a password was typed, and Q4 repeats it. Partly prepared |
| 6 | The work laptop asks to restart for an update during a busy day | M3 L2 says to install soon, but not whether IT is in charge. Not measured |

Overall, transfer is weak. The assessment repeats cases from the lessons, and behaviours 2 and 6 are not measured at all.

## Findings

**1. Explanations and feedback give the answer before the second try**
- Severity: blocking. Confidence: high. Covers ب4 and dimension 13.
- Location: M4 L1, Q1 to Q5 (blocks 2 to 6).
- What is wrong: the explanations, and some feedback on wrong options, appear after a wrong answer while a second try is still open, and they lead to the right option. The quotes are under ب4 above. The lint flags `answer_repeated` on Q4.
- What would satisfy the rubric: scored questions with one attempt, or explanations and feedback that state the principle and the signal in the situation without repeating or describing the right option (platform.md section 6).

**2. Guessing alone passes 46 per cent of the time**
- Severity: blocking. Confidence: high. Covers ب4 and dimension 13.
- Location: the M4 L1 design (5 scored questions, 3 options, 2 attempts, pass mark 75).
- What is wrong: the chance of passing by guessing is 46 per cent against a suggested 10 per cent, before counting the giveaway explanations.
- What would satisfy the rubric: a design whose guessing chance the author works out and states, at or below the owner's limit. Ways to get there include more scored situations, one attempt, or multiple-answer questions. Another option is to make the questions unscored practice.

**3. Q5 measures something outside every objective**
- Severity: blocking. Confidence: high. Covers ب3 and ب4.
- Location: M4 L1 Q5, block 6, «في أي عام أرسلت أول رسالة بريد إلكتروني».
- What is wrong:
  - It matches no objective, and no lesson teaches it.
  - Its wrong options are not real mistakes.
  - Its feedback is just «صحيح».
- What would satisfy the rubric: no scored question measures anything outside the objectives.

**4. Some wrong options are implausible**
- Severity: blocking. Confidence: high. Covers ب4 and dimension 13.
- Location: M4 L1 Q4 option 3, «أطفئ الكهرباء في المبنى كله». Also Q3 options 2 and 3 («كلمة مرور أطول فقط» and «نسخة احتياطية من البريد»).
- What is wrong: nobody would choose these.
- What would satisfy the rubric: every wrong option is a real mistake, and the reviewer can name who makes it and why. The M3 L1 practice option «أحذف الرسالة وأنسى الأمر» shows the right kind.

**5. The assessment reuses the lessons instead of new situations**
- Severity: blocking. Confidence: high. Covers dimension 13 and probe 2.
- Location: M4 L1.
  - Block 1 says «من الدروس السابقة».
  - Q4 is almost identical to the M3 L1 block 3 practice.
  - Q2 repeats the M2 L1 block 3 practice.
  - Q3 asks for a definition.
- What is wrong: these questions check recall, not the ability to apply what was learned.
- What would satisfy the rubric: new situations from the audience's own work, not shown in the lessons, that ask the learner to apply the rule.

**6. The pass mark has no justification and the intro states the wrong rule**
- Severity: blocking. Confidence: high. Covers ب4.
- Location: PROGRAM `pass_mark` 75, and M4 L1 block 1 «أربعة مواقف ... تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة».
- What is wrong:
  - Nothing explains why the mark is 75.
  - The text says four situations and three right answers. In fact there are five questions and four right answers are needed.
  - It also says "complete" where it means "pass".
- What would satisfy the rubric: a written reason for the pass mark, and intro text that gives the real number of questions and the real rule.

**7. The right answer stands out by its length**
- Severity: blocking. Confidence: medium. Covers ب4.
- Location: M4 L1 Q1, Q2 and Q3. Across the course, 9 of 12 single-answer questions (lint `length_cue`).
- What is wrong: the right option is the longest, so length alone can point to it.
- What would satisfy the rubric: options of similar length that differ in meaning, not in detail.

**8. The objectives cannot be observed**
- Severity: blocking. Confidence: high. Covers ب3 and dimension 4.
- Location: PROGRAM `goal`, lines 1 and 3.
- What is wrong: these lines describe understanding and knowing, which cannot be seen in work. Behaviours 1, 2 and 6 from the brief are missing from the objectives.
- What would satisfy the rubric: objectives written as actions someone can see, with their conditions. The six behaviours in the brief are already written that way.

**9. Behaviours 2 and 6 have no scored question, and behaviour 4 is tested as a definition**
- Severity: blocking. Confidence: high. Covers ب3.
- Location:
  - Behaviour 2 is taught in M1 L3 but never scored.
  - Behaviour 6 is taught in M3 L2 but never scored.
  - Behaviour 4 is scored only through Q3, which asks for a definition.
- What is wrong: not every objective has a scored question that asks for the action.
- What would satisfy the rubric: every objective has at least one practice and one scored question that ask for the action.

**10. The course brings non-training matters into its scope**
- Severity: blocking. Confidence: medium. Covers ب7.
- Location: M1 L2 block 3 (the notice) and M2 L1 block 2 (the password manager).
- What is wrong:
  - The notice turns the reporting channel into a firm rule with a disciplinary penalty. The brief says this channel is a company decision outside training. The notice also contradicts M3 L1 block 2.
  - M2 L1 block 2 recommends a tool for work accounts, which is a company decision.
  - The course never says what is outside its scope.
  - The brief admits «لم يُحلل سبب آخر».
- What would satisfy the rubric:
  - Keep the reporting channel and the tools outside the course, for example as a question the employee takes to the manager.
  - Have the brief's analysis say whether turning on MFA and installing updates depend on company settings.
- Note: the same notice also goes to the source verifier under ب2.

**11. Practice questions ask for recall of the steps just above them**
- Severity: important. Confidence: medium-high. Covers dimension 11.
- Location: M1 L3 block 4, M2 L1 block 3, M3 L1 block 3, M2 L2 block 3 and M3 L2 block 3.
- What is wrong: in each, the right option repeats the steps or text printed just above it, or the question only asks why something matters.
- What would satisfy the rubric: activities whose case is different from the text, so the learner has to apply the rule. The platform's single-answer, multiple-answer and true-or-false questions can all do this.

**12. Feedback on right options points to authority, not reasons**
- Severity: important. Confidence: medium. Covers dimension 12.
- Location:
  - M1 L3 block 4 «هذا ما توصي به الإرشادات»
  - M2 L1 block 3 «هذه طريقة يوصي بها المركز البريطاني»
  - M2 L2 block 3 «هذه فائدته الأساسية»
  - Q5 «صحيح»
  - The wrong-option feedback in M1 L3 and M1 L1 only repeats the rule.
- What would satisfy the rubric: the feedback on every option gives the reason and names the signal in the situation. M1 L2 block 4 already does this.

**13. Nothing sends the employee back to work at the end**
- Severity: improvement. Confidence: medium. Covers dimension 14.
- Location: the course ends on M4 L1 Q5, and M1 L2 block 3 invents the reporting procedure.
- What is wrong:
  - There is no question for the manager about the reporting procedure.
  - There is no tool to keep.
  - The last thing the employee sees is a trivia question.
- What would satisfy the rubric: an ending that sends the employee back to work with a tool, a first step, or a question for the manager.

**14. Some situations come from personal life, and two elements meet no need**
- Severity: improvement. Confidence: medium. Covers dimension 3.
- Location:
  - M1 L2 blocks 2 and 4 (bank and card)
  - M2 L1 block 3 («اسم ابنك»)
  - M1 L3 block 2 (the history of the word)
  - Q5
- What is wrong: the audience is employees at work, but these situations come from their personal lives, and the last two items serve no need in the brief.
- What would satisfy the rubric: situations from the stated audience's work.

## Strengths to keep

1. **M4 L1 Q1 (block 2):** a situation the lessons did not show, a manager asking for an urgent transfer. Its wrong options are real mistakes («أنفذ لأن الطلب من مدير» and «أرد على الرسالة نفسها»), and its feedback names the signal. Its explanation still gives the answer away (finding 1).
2. **M1 L2 block 4:** the bank caller practice. The feedback on the wrong options is tied to signals in the situation: «معرفة اسمك لا تثبت هويته» and «الرقم الذي يعطيك إياه قد يكون رقمه هو».
3. **M3 L1 block 2 step 3:** «اتبع إجراء الإبلاغ المعتمد في شركتك». This is the right way to handle an internal procedure that has no approved document.
