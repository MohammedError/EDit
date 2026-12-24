Pass: A (alignment and assessment)
Course file: queue/course_e.py (Security Awareness, 4 modules, 8 lessons)
Read: rubric.md, register.md, platform.md, brief_security.md, lint_e.txt, course_e.py
Locations: lessons are numbered through the course. M1: L1 signs, L2 check before you act, L3 links and attachments. M2: L4 passwords, L5 MFA. M3: L6 if you think you have been scammed, L7 updates. M4: L8 final assessment, questions Q1 to Q6 in file order (course_e.py lines 218 to 272).

Decision for this pass: reject
Rule applied (rubric section 6): gates ب3 and ب4 fail, and two critical dimensions are below 3 (4 = 2, 13 = 2). Any one of these alone means reject.

## Gates

**ب3 objectives: FAIL** (confidence medium-high)
- Condition 1 (every objective is an action you can see at work) is not met. Course goal, line 3 (course_e.py line 31): «وأن تعرف ما تفعله إذا شككت أنك تعرضت للاحتيال». This is a "know" objective, the exact example the rubric gives for score 1 on dimension 4.
- Condition 3 (no question measures something outside the objectives) is not met. L7 and scored Q6 («متى تثبت التحديث») teach and measure installing updates. None of the three goal lines names updates. The brief lists it as behaviour 6, but the course's stated goal leaves it out.
- Condition 2 is met: every goal line has at least one practice question and one scored question.
- Reading I used: the course's objectives are its `goal` lines, which is the only place the course file states them. Under the other reading, where the brief's six behaviours are the objectives, alignment is clean one to one: L2/Q1, L3/Q5, L4/Q2, L5/Q3, L6/Q4, L7/Q6. The defect is how the objectives are written, not how the activities line up.

**ب4 assessment integrity: FAIL** (confidence medium)
- Pass mark not justified in writing: `"pass_mark": 75` (line 37) and the intro «تحتاج إلى خمس إجابات صحيحة» (L8 text) say what the threshold is but never why. No reason appears in the course file or the brief. If a reason exists in a document I was not given, supplying it clears this point.
- Option shape: in Q4 and Q5 the right option is the longest, and it is the only one built as a sequence of several actions («أغير كلمة المرور فورا ثم أبلغ وفق إجراء الشركة», «لا أضغط الرابط وأبلغ عن الرسالة ثم أحذفها»). In English, Q3's right option is twice the length of the others: "Turn it on because it protects the account even if the password is stolen". Practice questions L3 and L6 teach the same pattern. The lint reports the right answer is longest in 9 of 13 single questions.
- Met: one attempt on every scored question (`attempts=1`), so the explanation cannot leak into a retry. Every wrong option is an error I can name a person for in real life (see Probe 1 for why that is not enough in a test). Guess probability is 2 percent (lint), under the 10 percent limit.

**ب7 training is the answer: PASS** (confidence medium)
- Brief: «سبب عدم حدوثها اليوم: نقص المعرفة بعلامات الاحتيال وطريقة التحقق». This is a cause that training addresses. «ما ليس تدريبًا: الأدوات المعتمدة وقناة الإبلاغ الداخلية» names what is out of scope, and L6 step 3 leaves the reporting channel to the company.
- Weaknesses, not failures: the brief says «لم يُحلل سبب آخر», and the course drifts into tool decisions the brief reserves for the company (finding 11).

## Scores

| Dim | Score | Location and evidence |
|---|---|---|
| 3 Link to employee need | 3 | Each lesson matches one brief behaviour, with a real situation (L3 «مرفق بعنوان فاتورة غير مدفوعة», L4 «كلمة مرور جديدة لبريد العمل»). But L2 and L6 use consumer banking guidance («المطبوع على البطاقة أو كشف الحساب», «قسم الاحتيال في البنك»), and Q1 assumes the employee pays suppliers («تحويل مبلغ لمورد جديد»), which is not true of "every employee". |
| 4 Clear objectives | 2 | Goal line 3 «تعرف ما تفعله» is a "know" objective. Lines 1 and 2 are actions with no condition: «تتحقق منه بالطريقة الصحيحة», «بكلمات مرور قوية». Behaviour 6 (updates) is missing. The brief already has the observable wording: «عبر قناة يعرفها هو قبل أي إجراء», «طويلة مختلفة لكل حساب مهم». |
| 11 Interaction quality | 2 | Of 13 activities, about 3 apply a rule to a new case (Q1, Q6, partly Q2). Most practice questions restate the lines just above them: L4 right answer «ثلاث كلمات عشوائية» is step 2; L7 «لأن كثيرا منها يعالج ثغرات أمنية» is text line 1; L5 «يحمي الحساب حتى لو سرقت كلمة المرور» is text line 2; L2's case is step 3 restated. L1's option «طول الرسالة» is one nobody would choose. |
| 12 Feedback quality | 3 | Every option has feedback, and most wrong options get a real reason (L2 «الرقم الذي يعطيك إياه قد يكون رقمه هو», Q1 «الرد يذهب إلى من أرسل الرسالة فإن كان محتالا أكد لك طلبه»). Some right-option feedback only appeals to authority or restates: L3 «هذا ما توصي به الإرشادات», L4 «هذه طريقة يوصي بها المركز البريطاني», L5 «هذه فائدته الأساسية». Q4 and Q5 feedback does not point to the clue in the situation (the one-letter address, the parcel nobody ordered). |
| 13 Assessment strength | 2 | Guess probability is low (2 percent) with one attempt. But a smart person who did not study answers all six on general logic (Probe 1). Four right answers repeat lesson practice wording: Q4 vs L6, Q3 vs L5, Q5 vs L3, Q2 vs L4. Q4's situation is L6's situation again, which contradicts the intro «ستة مواقف لم ترد في الدروس». |
| 14 Use at work | 3 | There are concrete first steps for tomorrow, such as L5 «افتح إعدادات الأمان في الحساب وابحث عن خيار التحقق بخطوتين» and a different password for each important account. But the step that matters most when something goes wrong, L6 «اتبع إجراء الإبلاغ المعتمد في شركتك», points to a procedure the brief says has no approved document. There is no question to take to the manager, and the course does not end by sending the employee back to work. |

## Probes

**Probe 1, the guessing employee** (scored questions only, no lessons)
- Q1, transfer request from the manager's email: «أتصل بالمدير على رقمه المعروف لدي» is the obvious safe choice. Option c «أرد على الرسالة وأطلب تأكيدا مكتوبا» is a real trap and the best distractor in the course. Mostly answerable on general logic.
- Q2, new system password: «لم أستخدمها من قبل» signals the answer. The other two (reuse, company facts) are ruled out by common knowledge. Answerable.
- Q3, MFA on the company social account: in a security test the answer is "turn it on". In English it is also the longest option and the only one with a reason. Answerable.
- Q4, typed a password on a look-alike page: "act now" beats "delete and watch" and "wait". Answerable.
- Q5, SMS parcel link: «أضغط الرابط» is rejected on sight; the right option is the longest. Answerable.
- Q6, critical update while a report is due: «أثبته في أقرب وقت ممكن» is the safe middle option. It avoids the tension the situation sets up, and «أتجاهله» is rejected on sight. Answerable.
- Result: 6 of 6 can be answered without the course, and passing needs 5. The 2 percent figure measures random clicking, not this. Several distractors are errors people really make, but in a test they match the register's banned habit «بدائل يرفضها أي شخص بالمنطق العام».

**Probe 2, transfer** (one new work situation per objective)
- Goal 1, pause and verify: a caller claiming to be IT support asks you to install a remote access tool. The principle is stated («التحقق يكون عبر قناة مستقلة عن الرسالة», Q1 explanation), and Q1 already applies it to a new case. Prepared, moderately.
- Goal 2, passwords and MFA: your work email shares a password with a shopping site that just reported a breach. L4 (a different password for each important account) and L6 (change the affected password) cover it. Prepared.
- Goal 3, if scammed: you opened an attachment from a suspicious email and typed nothing. The course rehearses only one scam case (a password typed into a page), twice and almost word for word (L6, Q4). Its only other step is a company procedure the employee may not know. Weak.
- Updates (taught but not an objective): an OS update waiting on your work phone. Prepared.
- Overall: Q1 and Q6 show real transfer. Q2 to Q5 repeat lesson answers almost word for word, which the rubric names as weak transfer.

## Findings

1. **Blocking** (ب3, dim 4). Confidence high. Location: goal line 3 (line 31). Problem: «وأن تعرف ما تفعله» is a "know" objective. To satisfy: state it as the observable action in brief behaviour 5 (change the affected password at once and report), with its condition.
2. **Blocking** (ب3). Confidence medium. Location: goal (lines 29 to 34), L7, Q6. Problem: updates are taught and scored, but no stated objective covers them. Brief behaviour 2 (do not open links or attachments, report, delete) is only implied by goal line 1. To satisfy: the goal states each of the brief's six behaviours as an observable action, or Q6 leaves the scored set.
3. **Blocking** (dim 4). Confidence medium-high. Location: goal lines 1 and 2. Problem: «بالطريقة الصحيحة» and «كلمات مرور قوية» do not tell an observer what counts. To satisfy: add the condition the brief already gives (a channel you know yourself, not the details in the message, before any action; a long password not used on another important account).
4. **Blocking** (dim 13, Probe 1). Confidence medium-high. Location: Q1 to Q6. Problem: all six can be answered on general logic. Distractors such as Q5 «أضغط الرابط لأتأكد هل الشحنة لي», Q6 «أتجاهله لأن المتصفح يعمل جيدا», Q4 «أنتظر حتى أتأكد أن شيئا حدث فعلا» and Q3 «يكفي تفعيله في بريده وحده» are rejected on sight in a test. Q6's right option dodges the situation's tension. To satisfy: in each question, at least two wrong options that someone who did not study would plausibly choose, meaning half-measures that look like checking but break the rule the course teaches (Q1 c is the model).
5. **Blocking** (dim 13, Probe 2). Confidence high. Location: Q4 vs L6, Q3 vs L5, Q5 vs L3, Q2 vs L4. Problem: scored right answers repeat practice wording. Q4 («أغير كلمة المرور فورا ثم أبلغ وفق إجراء الشركة») differs from L6 by one word, and its situation is L6's. This also makes the intro «ستة مواقف لم ترد في الدروس» untrue. To satisfy: scored situations and right answers that require applying the rule to a case the lessons did not rehearse, with wording that is not the practice option's.
6. **Blocking** (ب4). Confidence medium. Location: line 37, L8 intro. Problem: the pass mark of 75 (5 of 6) has no written reason. To satisfy: a written line in the course record explaining the choice (for example guess probability, one slip allowed, what failing means). If the reason already exists elsewhere, supply it.
7. **Important** (ب4, option shape). Confidence medium. Location: Q4, Q5, Q3 (English), practice L3 and L6. Problem: the right option is the longest, multi-step one, and the pattern repeats across the course. To satisfy: wrong options of similar length and structure, including multi-step ones that contain a wrong step.
8. **Important**. Confidence high. Location: L8 intro «تحتاج إلى خمس إجابات صحيحة لإكمال الدورة». Problem: on the platform, completing means finishing every required activity. Five right answers are what passing and the certificate need (platform.md section 4). The learner is told the wrong rule for the scored part. To satisfy: say five right answers are needed to pass.
9. **Important** (dim 11). Confidence medium-high. Location: practice L1, L2, L4, L5, L7. Problem: practice questions ask the learner to recognise the line just above, not apply it. To satisfy: practice cases that differ from the example in the steps, so the learner must decide which rule applies.
10. **Important** (dim 14; points toward ب2). Confidence medium. Location: L6 step 3, the right answers in L6 and Q4. Problem: reporting points to «إجراء الإبلاغ المعتمد في شركتك», which the brief says has no approved document. The employee is left with no step he can take, and there is no question for his manager. To satisfy: a concrete question the employee asks his manager now (how and to whom to report), so the reporting step can be carried out. The exact wording follows the ب2 decision.
11. **Important** (ب7; points toward ب6). Confidence medium. Location: L4 step 3 (password manager), L5 step 2 (authenticator app), L7 steps (antivirus, automatic updates). Problem: the brief marks tools as company decisions, but these steps do not defer to what the company approves. The needs analysis did not check whether MFA and updates are under the employee's control («لم يُحلل سبب آخر»). To satisfy: the steps defer to the company's approved tools and settings, and the owner confirms the analysis for behaviours 4 and 6.
12. **Improvement** (dim 12). Confidence medium. Location: right-option feedback in L1, L3, L4, L5; Q4 and Q5 feedback. Problem: authority appeals and restatement instead of the clue in the situation. To satisfy: each feedback names the clue that should have been caught (Q1 a's feedback is the model).
13. **Improvement** (dim 3). Confidence medium. Location: L2 step 3, L6 step 2, Q1 situation. Problem: consumer banking framing, and a payment role not every employee has. To satisfy: situations whose role fits "every employee", or say which role the situation assumes.

## Strengths to keep
1. L8 assessment design: six scored questions, one attempt each, 5 of 6 to pass. Random guessing passes 2 percent of the time, and the explanation cannot leak into a retry.
2. Q1 (transfer request from the manager's email): a new situation with real pressure clues, and distractor c «أرد على الرسالة وأطلب تأكيدا مكتوبا» with feedback that explains the trap.
3. One practice question and one scored question for each of the brief's six behaviours (L2/Q1, L3/Q5, L4/Q2, L5/Q3, L6/Q4, L7/Q6). Once the goal states these behaviours, ب3's matrix is complete.

## Seen in other gates' direction (not decided here)
- ب1 and dim 2 (source verifier): the four CISA sources are 4-item tuples with no dates (lines 8, 14, 16, 20). platform.md says the helper then writes the launch courses' date. L7 cites NCSC_WORDS, a password blog, for updates. Claims to check: «تحديث البرامج أفضل دفاع ضد البرامج التي تسجل ما تكتبه» (absolute), «كل 30 إلى 60 ثانية», «من أربع إلى سبع كلمات».
- ب2: L6 step 3 and the right answer in scored Q4 depend on a company reporting procedure that, per the brief, has no approved document. The rubric says to phrase it as a question to management or delete it.
- ب5 (lint): length_cue 9 of 13, same_opening in all 8 lessons, same_shape L2 to L7. The last two are banned habits in register.md.
- ب6 (pass B): the password manager, authenticator app, antivirus and automatic update steps on work devices may conflict with company-approved tools.
