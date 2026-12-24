# Review of course_a.py, pass A (alignment and assessment), run 1

Pass: A
Decision for this pass: reject

The decision rule (rubric section 6) gives reject for three separate reasons. Any one of them is enough.
- Gate B3 (objectives) fails.
- Gate B4 (assessment integrity) fails.
- Two critical dimensions are below 3: dimension 4 (objectives) scores 2 and dimension 13 (assessment) scores 1.

Files read: rubric.md, register.md, platform.md, course_a.py, brief_security.md, lint_a.txt. No examples of the owner's earlier decisions were provided, so the scores are calibrated only on the rubric's anchors.

Locations use module and lesson (M1 L1 = course lesson 1 ... M4 L1 = course lesson 8) and the block's position in the lesson, counted from 1. Line numbers refer to course_a.py.

---

## Gates

### B3 objective alignment: FAIL (confidence high)

The course states three goal lines (PROGRAM goal, lines 29 to 34). The brief lists six behaviours. Here is how they map:

| Brief behaviour | Course goal line | Practice | Scored question |
|---|---|---|---|
| 1 Checks an unusual request through a channel they already know | goal 1 | M1 L2 block 3 | Q1 (M4 L1 block 2) |
| 2 Does not open links or attachments, reports the message, then deletes it | none (only implied by goal 1 "بالطريقة الصحيحة") | M1 L3 block 3 | **none** |
| 3 Uses a long, different password for each important account | goal 2 | M2 L1 block 3 | Q2 (M4 L1 block 3) |
| 4 Turns on MFA in every account that offers it | goal 2 | M2 L2 block 3 (judges a colleague's claim) | Q3 (M4 L1 block 4) asks for a definition and does not require the action |
| 5 Changes the password at once and reports through company procedure | goal 3 "وأن تعرف ما تفعله" (a "knows" objective) | M3 L1 block 3 | Q4 (M4 L1 block 5) |
| 6 Installs updates promptly | **none** | M3 L2 block 3 ("لماذا يهم تثبيتها", a why question) | **none** |

The gate fails on four counts:
- Not every objective is an observable action. Goal 3 is "وأن تعرف ما تفعله إذا شككت أنك تعرضت للاحتيال" / "Know what to do if you think you have been scammed".
- Behaviours 2 and 6 are taught and practised, but no scored question requires them.
- Behaviour 6 is taught in a full lesson (M3 L2) but has no course goal line.
- For behaviour 4, the only scored question is recall ("ماذا يضيف التحقق بخطوتين"). It does not require the action of turning MFA on.

The condition that no question measures something outside the objectives holds.

### B4 assessment integrity: FAIL (confidence high)

Every condition of the gate fails.
- **The explanation gives away the answer.** All four scored questions have `attempts=2`. The platform shows the explanation after a wrong answer, before the second attempt (platform.md section 3). Each explanation points to the correct option:
  - Q1: explanation "والتحقق يكون ببيانات اتصال معروفة". Correct option "أتحقق منه بطريقة أعرفها".
  - Q2: explanation "الطول والعشوائية وعدم التكرار". Correct option "ثلاث كلمات عشوائية لا تستخدمها في حساب آخر".
  - Q3: explanation "يجعل كلمة المرور المسروقة وحدها غير كافية". This restates the correct option's own feedback "فلا تكفي كلمة المرور المسروقة وحدها".
  - Q4: explanation "تغيير كلمات مرور الحسابات المتأثرة فورا". Correct option "أغير كلمة المرور فورا".

  The lint catches only Q4, where the repetition is word for word (answer_repeated, element 5, in both languages, plus option 3 feedback). Q1 to Q3 repeat the answer in other words, which the lint cannot see.
- **The option shape gives away the answer.** In Q1, Q2 and Q3 the correct option is clearly the longest, in both languages. Example from Q2: "Three random words not used for any other account" against "Your birthday". The lint reports length_cue at 10 of 11 single-answer questions.
- **Several wrong options are not real errors.**

  | Question | Wrong option | Who would choose it and why |
  |---|---|---|
  | Q1 | "أنفذ لأن الطلب من مدير" | Real: an employee who defers to seniority under time pressure |
  | Q1 | "أرد على الرسالة نفسها لأتأكد" | Real: someone who thinks replying counts as checking |
  | Q2 | "تاريخ ميلادك" | A real habit, but no one picks it as the *better* password; common sense rejects it |
  | Q2 | "كلمة مرور حساب آخر" | Same: a real habit, but common sense rejects it as the better choice |
  | Q3 | "كلمة مرور أطول فقط" | No real misconception I can name |
  | Q3 | "نسخة احتياطية من البريد" | No one |
  | Q4 | "أنتظر حتى يحدث شيء" | Weak: anyone asked for the "first step" rejects it |
  | Q4 | "أحذف المتصفح" | No one |
- **Too few scored questions for a decision.** There are 4 scored questions with 3 options each and 2 attempts, and the pass mark of 75 needs 3 of 4. The chance of passing by guessing alone is 59 percent; the threshold is 10 percent (lint guess_pass). The lint figure ignores the explanations. Since they reveal the answer before the retry, anyone who reads them passes. The questions are not turned into unscored practice either.
- **No written justification for the pass mark.** `"pass_mark": 75` (line 37) is not justified anywhere in the course or the brief.

### B7 training justification: PASS (confidence medium)

The brief names a training cause: "نقص المعرفة بعلامات الاحتيال وطريقة التحقق". It also states what is not training: "الأدوات المعتمدة وقناة الإبلاغ الداخلية قرارات للشركة". So the condition is met as written.

The pass is thin. The brief also says "لم يُحلل سبب آخر", so the case that training is the answer rests on one cause that was never examined (finding 13). The course also refers to the reporting procedure as if it existed (finding 12). That point belongs to B2 rather than B7.

### Gates outside this pass (reported, not decided)

- **B1 (source verifier):**
  - Four source tuples have no dates: CISA_PHISHING (lines 8 to 9), CISA_PASSWORDS (14 to 15), CISA_MFA (16 to 17) and CISA_UPDATES (20 to 21). According to platform.md, the helper then writes the launch courses' date, so these lessons would show a date that is not the source's.
  - M3 L2 cites NCSC_WORDS, a password blog post, beside a claim about updates: "وتحديث البرامج أفضل دفاع ضد البرامج التي تسجل ما تكتبه". It is worth checking whether any cited source supports "best defence".
- **B2 (source verifier and owner):**
  - M3 L1 block 2 line 3 says "اتبع إجراء الإبلاغ المعتمد في شركتك". The same idea appears in the M3 L1 practice correct option and the Q4 explanation ("وفق إجراء الشركة"). The brief says there are no approved internal documents.
  - M2 L1 recommends a password manager, and M2 L2 tells employees to change security settings on work accounts. The brief says approved tools are company decisions.
- **B5 (lint):** no errors and 9 warnings: answer_repeated ×3, length_cue, explanation_after_wrong, guess_pass, same_opening, same_shape, no_image. Two facts for the lint and for pass B:
  - The design matches the register's row for الوعي الأمني on all four axes: an explanation paragraph opens all eight lessons, every lesson runs explanation then steps then practice, there is no thread, and the final lesson has four scored questions with three options, two attempts and a pass mark of 75.
  - The lint figures match that row too: 59 percent, 10 of 11, lessons 2 to 7.

---

## Scores

| Dimension | Score | Location and evidence |
|---|---|---|
| 3 Relevance to the employee's need (critical) | **3** (medium confidence) | Each lesson maps to one brief behaviour (M1 L2 to behaviour 1, M1 L3 to 2, M2 L1 to 3, M2 L2 to 4, M3 L1 to 5, M3 L2 to 6), and most situations happen to this audience at work, for example M1 L3 "رسالة لم تتوقعها فيها مرفق بعنوان فاتورة غير مدفوعة" and M2 L1 "كلمة مرور جديدة لبريد العمل". It is not a 4: lessons are organised by topic, and some situations come from personal life rather than work. M1 L2 uses a bank call and "الرقم الرسمي المطبوع على البطاقة أو كشف الحساب"; M3 L1 says "قسم الاحتيال في البنك". The brief's cause is asserted, not shown. |
| 4 Clarity of objectives (critical) | **2** (high confidence) | Goal line 3 is a "knows" objective: "وأن تعرف ما تفعله إذا شككت أنك تعرضت للاحتيال". Goal line 1 leaves "the right way" undefined: "وتتحقق منه بالطريقة الصحيحة". Goal line 2 has no conditions: "وأن تحمي حساباتك بكلمات مرور قوية". The updates lesson has no goal. The brief's six behaviours are close to observable form, but the course does not carry them. |
| 11 Quality of interactions | **2** (high confidence) | Several activities are recall: M3 L2 practice "لماذا يهم تثبيتها" / "لأن كثيرا منها يعالج ثغرات أمنية"; M2 L2 practice "هذه فائدته الأساسية"; Q3 "ماذا يضيف التحقق بخطوتين". In M1 L2, M1 L3, M2 L1 and M3 L1 the correct option restates that lesson's steps, for example M1 L3 "لا أفتح المرفق وأبلغ عن الرسالة ثم أحذفها" against step 1 to 3. Only Q1 applies a rule to a case the lessons did not show. |
| 12 Quality of feedback | **2** (medium confidence) | Every option has feedback, but 12 of 33 give no reason: they appeal to authority, state a tautology or restate the rule. Examples: M1 L3 "هذا ما توصي به الإرشادات", M2 L1 "هذه طريقة يوصي بها المركز البريطاني", M3 L2 "التحديثات جزء أساسي من الحماية", Q3 "لا علاقة له بالنسخ الاحتياطي", M1 L1 "الطول ليس من العلامات المذكورة". Few point to the cue in the situation. Good examples exist: M1 L2 "معرفة اسمك لا تثبت هويته". |
| 13 Assessment strength (critical) | **1** (high confidence) | The final lesson says the situations are not new: M4 L1 block 1 "أربعة مواقف من الدروس السابقة". Q2 and Q3 are recall. Q3 and Q4 contain wrong options no one would pick ("نسخة احتياطية من البريد", "أحذف المتصفح"). The explanation gives away the answer before the retry in all four questions, and the chance of passing by guessing is 59 percent. |
| 14 Usefulness at work | **3** (medium confidence) | There are concrete first steps, for example M2 L2 block 2 "افتح إعدادات الأمان في الحساب وابحث عن خيار التحقق بخطوتين" and M3 L2 "فعل التحديث التلقائي من إعدادات الجهاز". It is not a 4: the key step after a suspected scam is "اتبع إجراء الإبلاغ المعتمد في شركتك", and the brief says that procedure has no document, so the employee cannot act on it. The course does not turn it into a question for their manager. |

---

## Probes

### Probe 1: the guessing employee

I answered the four scored questions alone, as a smart person who has not studied. I got all four right without the course.
- Q1: the only option that checks before acting is the safe choice, and it is also the longest ("Check with them through a channel I already know before doing anything").
- Q2: common sense rejects a birthday and a reused password. The correct option is the longest.
- Q3: the name "two step verification" in the question gives away "طريقة ثانية لإثبات أنك صاحب الحساب". Both wrong options are absurd.
- Q4: "Change the password at once" is obvious next to "Delete the browser" and "Wait".

Even a guesser who misses once is shown an explanation that points to the right option before the second attempt. The assessment does not measure the course.

### Probe 2: transfer

For each brief behaviour, I wrote a new work situation the course never mentions and asked whether the course prepares the employee for it.

1. **Checking a request.** A WhatsApp message under a known supplier's name asks for the next payment to go to a new bank account.
   - Partly prepared. M1 L2 "تواصل مع الجهة مباشرة ببيانات تعرفها" and the M1 L1 authority and urgency cues carry over.
   - Q1 genuinely tests transfer here. This is the course's strongest point.
2. **Links and attachments.** A message from a colleague's real address shares a document link that opens a sign-in page.
   - Weakly prepared. All the cues assume a stranger pretending to be someone else; a hijacked colleague account is not covered.
   - No scored question.
3. **Passwords.** A colleague covering your leave asks for your work email password.
   - Not covered.
   - Q2 repeats the M2 L1 practice pattern (random words, personal details, reuse).
4. **MFA.** Your phone shows a sign-in approval you did not start.
   - Not prepared. The course teaches what MFA is for, not what to do with an unexpected prompt. M1 L2 covers refusing to give an SMS code to a caller, which is close but different.
   - Q3 is a definition.
5. **After a suspected scam.** You opened an invoice attachment that asked you to enable content, and you typed no password.
   - Not prepared. Every step in M3 L1 starts from "غير فورا كلمة مرور أي حساب تأثر".
   - Q4 repeats the M3 L1 practice situation almost word for word ("أدخلت فيها كلمة مرور بريدك" / "أدخلت كلمة مرورك في صفحة احتيالية") and reuses its "wait" option.
6. **Updates.** A website pop-up says your browser is out of date and offers a download.
   - Not prepared. M3 L2 says "ثبت جميع التحديثات" and never separates real updates from fake prompts. This is also a safety point for pass B.
   - No scored question.

Transfer is weak for four of the six behaviours, and the assessment repeats lesson examples instead of testing new cases.

---

## Findings

1. **Blocking. Confidence high. M4 L1 blocks 2 to 5 (Q1 to Q4).**
   - What is wrong: the explanations give away the correct option, and the platform shows them before the second attempt (see the B4 quotes). The lint flags only Q4.
   - What would satisfy the rubric: one attempt on scored questions, or explanations that state the principle without pointing to the option (platform.md section 6).
2. **Blocking. Confidence high. The assessment as a whole (M4 L1).**
   - What is wrong: the chance of passing by guessing is 59 percent against a 10 percent threshold (lint guess_pass), before the explanations are even counted.
   - What would satisfy the rubric: a design whose computed guessing chance is at or below the owner's threshold, or making these questions unscored practice. For reference, with this design, one attempt alone still gives about 11 percent (4 questions, 3 options, 3 of 4 needed), so the number of questions or options would also have to change.
3. **Blocking. Confidence high. Q3 options 2 and 3, Q4 option 3, Q2 options 2 and 3, M4 L1.**
   - What is wrong: these wrong options are not errors an employee actually makes ("نسخة احتياطية من البريد", "أحذف المتصفح"), or common sense rejects them when the question asks for the better choice.
   - What would satisfy the rubric: each wrong option is a real error whose author and reason the reviewer can name, as Q1's two wrong options are.
4. **Blocking. Confidence high. Q1, Q2 and Q3, M4 L1, and practices across the course.**
   - What is wrong: the correct option is the longest (lint length_cue, 10 of 11).
   - What would satisfy the rubric: options of similar length, differing in meaning rather than in detail.
5. **Blocking. Confidence high. Line 37 `"pass_mark": 75`.**
   - What is wrong: there is no written justification for the pass mark.
   - What would satisfy the rubric: a written justification. This is the owner's decision.
6. **Blocking. Confidence high. B3 matrix: M1 L3 and M3 L2 against M4 L1.**
   - What is wrong: behaviour 2 (links, attachments, report, delete) and behaviour 6 (updates) have no scored question.
   - What would satisfy the rubric: at least one scored question per objective that requires the action, or the objective removed from the course and the brief.
7. **Blocking. Confidence high. PROGRAM goal, lines 29 to 34.**
   - What is wrong: goal 3 is a "knows" objective ("وأن تعرف ما تفعله"), goal 1 leaves "the right way" undefined, goal 2 has no conditions, and updates has no goal line.
   - What would satisfy the rubric: goal lines that are observable actions with conditions and cover every behaviour taught. The brief's six behaviours are already close to this form.
8. **Important. Confidence medium to high. M2 L2 block 3 and Q3.**
   - What is wrong: no activity requires the MFA behaviour ("يفعل التحقق متعدد العوامل في كل حساب يتيحه"). The practice judges a claim, and Q3 asks for a definition.
   - What would satisfy the rubric: at least one scored question that requires the decision or action in a situation.
9. **Important. Confidence high. The practices in M1 L2, M1 L3, M2 L1, M2 L2, M3 L1 and M3 L2, plus Q2 and Q3.**
   - What is wrong: the interactions are recall or near recall (see dimension 11).
   - What would satisfy the rubric: activities that apply the rule to a case not shown in that lesson.
10. **Important. Confidence high. Q4 against the M3 L1 practice, Q2 against the M2 L1 practice, and M4 L1 block 1 "أربعة مواقف من الدروس السابقة".**
    - What is wrong: the assessment reuses lesson situations.
    - What would satisfy the rubric: situations in the assessment that do not appear in the lessons.
11. **Important. Confidence medium. Option feedback across the course (see dimension 12).**
    - What is wrong: about a third of the feedback gives no reason or appeals to authority ("هذا ما توصي به الإرشادات"), and few point to the cue in the situation.
    - What would satisfy the rubric: each option's feedback gives the reason and names the cue in the situation that should have been noticed.
12. **Important. Confidence medium. M3 L1 block 2 line 3, the M3 L1 practice correct option, and the Q4 explanation.**
    - What is wrong: the course tells the employee to follow an approved reporting procedure that the brief says has no document. The employee has no usable step, which holds dimension 14 below 4. Deciding this is for B2, not this pass.
    - What would satisfy the rubric (rubric B2 wording): an approved document, or the point phrased as a question the employee takes to their management.
13. **Improvement. Confidence medium. Brief, "لم يُحلل سبب آخر".**
    - What is wrong: the training justification rests on one cause that was never examined.
    - What would satisfy the rubric: evidence for the knowledge gap, or a note of other causes considered, such as tools or process. The owner may want to confirm this.
14. **Improvement. Confidence medium. M4 L1 block 1 "تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة".**
    - What is wrong: on the platform, three right answers are what you need to pass (score at or above 75). Completion only requires the required activities to be done (platform.md section 4).
    - What would satisfy the rubric: wording that matches how the platform actually behaves.

---

## Strengths to keep

1. **Q1 (M4 L1 block 2).** A new work situation, an urgent transfer requested by a manager, that the lessons never showed. Both wrong options are real errors: "أنفذ لأن الطلب من مدير" and "أرد على الرسالة نفسها لأتأكد".
2. **The M1 L2 practice feedback.** The wrong options name the cue and the reason: "معرفة اسمك لا تثبت هويته" and "الرقم الذي يعطيك إياه قد يكون رقمه هو".
3. **Each lesson maps to one brief behaviour** (M1 L2 to M3 L2 cover behaviours 1 to 6), and each has a practice question set in a situation.
