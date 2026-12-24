# Review 1, pass A: Security Awareness v2 (alignment and assessment)

Reviewed: `docs/academy/programs/security_awareness_v2.py`
Read before judging: `rubric.md`, `register.md`, `platform.md`, `brief.md`, `design.md`, `lint-1.txt`. No examples of the owner's earlier decisions were provided, so none were used for calibration.
Names used here: L1 to L9 are the lessons in course order. ت1 to ت9 are the scored questions in the Assessment lesson in file order (lines 385 to 505), matching the numbering in design.md.

```
Pass: A
Decision for this pass: revise
```

**Rule that decided it.** Rubric section 6, «تعديل». Gates ب3 and ب4 fail in specific places, and critical dimension 13 is at 2.

**Why this is not reject.** ب7 passes. No critical dimension is at 1. Neither gate fails across most of the assessment. The concept stays sound: real check against false check, nine new situations, one attempt each, and distractors written as real errors. Every fix below is a change in place.

---

## Gates

### ب3 objectives alignment: FAIL, local

What passes:
- The goal field (lines 35 to 46) names all six brief behaviours as acts you can observe, with their conditions. Examples: «عبر قناة تعرفها أنت لا ببيانات الرسالة» and «مهما كانت الجهة التي يدعيها».
- Every objective has at least one practice question and at least one scored question.

What fails:
- **s5 has no scored question that requires its act (F1).** The goal field promises «وأن تغير كلمة مرور الحساب المتأثر فورا ثم تبلغ بالطريقة المعتمدة في شركتك إن وقع الخطأ». The only s5 scored item is ت8 (line 480), and it rewards «أتصل بقسم الاحتيال في البنك على رقمه الذي أعرفه». No scored item asks the learner to change the affected password at once or to report the company's approved way.
- **The design.md matrix does not match the build (F1, F2).**
  - The matrix gives ت8 as «المدير في اجتماع وكلمة المرور تسربت». The built ت8 is a bank code given to a caller.
  - The matrix gives ت5 as «الدعم التقني وبرنامج التحكم عن بعد» for s3. The built ت5 is an in-person technician who asks you to unlock your computer.
  - The matrix says s5 is practised «والمراجعة». None of the three L8 practice questions is about s5.

### ب4 assessment integrity: FAIL, local

What passes:
- Every scored item has `attempts=1`, so no explanation can feed a retry.
- There are nine items with three options each. Lint reports a 1 percent chance of passing by uniform guessing, under the 10 percent limit.
- design.md section 4 justifies the pass mark in writing. The arithmetic matches platform.md section 4: 7 of 9 gives 77, which passes, and 6 of 9 gives 66, which fails.
- The intro says «تحتاج إلى سبع إجابات صحيحة للنجاح في الدورة», which is a condition for passing, not for completion.
- I can name who makes each wrong choice and why. Examples: ت4 «لأنني أنا من اتصل به» trusts a number because they dialled it themselves; ت6 is reuse; ت7 «لأن النظام داخلي» believes internal systems are safe; ت9 «مع بقية التحديثات» batches updates.

What fails: **the wording of options and stems shows the answer (F3).**
- **A reason clause appears only in wrong options.** 11 of the 18 scored distractors carry a reason or purpose clause («لأن», «لأتأكد», «حتى أتأكد», «لأرى», «لأسأل», «حتى لا»). None of the nine correct options carries one.
  - In ت2 and ت4 both distractors carry the clause and the correct option does not, so the shape alone picks the answer. ت8 has the same pattern, but weaker.
- **ت7's correct option stands out by length.** It is «أفعله الآن» (2 words) against «أفعله لاحقا إن لاحظت شيئا غريبا في حسابي» and «لا أفعله لأن النظام داخلي ولا يصله أحد من الخارج».
- **Stems point to the answer.**
  - ت1 asks «ما الذي تفعله قبل أي تحويل» and the correct option repeats it: «قبل أي تغيير». Option a, which is the transfer itself, contradicts the stem.
  - ت5 asks «ماذا تفعل قبل أن تفتح له الجهاز», which rules out «أفتح الجهاز وأبقى بجانبه».
  - ت9 asks «متى تثبت التحديث», and «أوقف التحديث التلقائي» does not answer "when".

**Why this is local and not the whole assessment.** The wording decides ت2, ت4 and ت7, and is only partial in ت1, ت5, ت6, ت8 and ت9. ت3 is clean. Each case is removed by rewording options or stems; the items' situations and error types can stay.

### ب7 training is the answer: PASS

- The brief section «لماذا لا تحدث اليوم» separates three causes: knowledge, pressure and environment. Its section «ما ليس تدريبًا» lists what training cannot fix.
- The course turns the gaps into safe wording or a question for the manager:
  - L6 checklist: «اعرف قبل أن تحتاج» and «إن لم أكن أعرف سألت مديري اليوم».
  - L6 steps: «بالطريقة المعتمدة فيها».
  - L5: «إن كانت شركتك تعتمد مدير كلمات مرور».
  - L7: «وإن كانت شركتك تدير تحديثات جهاز العمل فلا تؤجل ما تطلبه منك».

### Gates outside this pass (seen, not decided)

- **ب5:** lint reports no errors, only five notes.
- **ب1 and ب2:** see F10.

---

## Scores

| Dim | Score | Location and quoted evidence | Root cause below 3 |
|---|---|---|---|
| 3 Link to the employee's need | 3 | **Everyday situations for every employee:** L3 «رسالة نصية تقول إن شحنة لك متوقفة», L4 «يقول إنه من الدعم التقني في شركتك», L6 «أدخلت كلمة مرور حسابك في الصفحة». **Situations that assume a finance or data role:** L2 practice 1 «تحويل دفعة هذا الشهر», ت1 «تحول مبلغ استرداده», ت2 «ملف بيانات الموظفين», L8 practice 2 «ملف بيانات العملاء». The stated audience is «كل موظف». The owner should confirm these happen at the company (F9). | n/a |
| 4 Clear objectives | 4 | Goal field lines 35 to 46. All six pass the test "how would I see them do it", for example «أن تتحقق من أي طلب ... عبر قناة تعرفها أنت لا ببيانات الرسالة». A few conditions from the brief were dropped (F7, improvement). | n/a |
| 11 Quality of interactions | 4 | 22 of the 23 activities ask the learner to apply a rule to a case, often before the explanation: L2 practice 1 (supplier bank change), L3 practice 2 «جدول المكافآت», L4 (support caller), L8 practice 1 (refund from a government logo). The one exception is L5 practice 1, a recall item («كثرة الاستخدام ليست السبب المذكور»). The assessment items that copy lesson practice have the same cause as F5 and are not counted here again. | n/a |
| 12 Quality of feedback | 3 | **Most options give the reason and the signal:** ت4 a «اتصلت بالرقم الذي في الرسالة لا برقم البنك الذي تعرفه», ت1 c «الصورة تأتي من القناة نفسها التي جاء منها الطلب». **Gaps:** L5 practice 1 option a gives no reason («ليست السبب المذكور»). Some options cite the guidance instead of the signal in the situation: L3 practice 1 option 2 «الإرشادات تقول», the L6 correct option «هو ما توصي به الإرشادات», ت3 a and b (F8). | n/a |
| 13 Strength of assessment | 2 | Mostly new situations with real-error distractors and a 1 percent chance by uniform guessing. **However:** (1) General caution decides ت7 («أفعله الآن» against "later" or "never") and ت9 («اليوم» against «الأسبوع القادم» or turning off updates). (2) Five of nine items turn on one principle, and the explanations state it after each answer on the same page: «والتحقق يكون عبر قناة مستقلة عن الرسالة» (ت1), «والتحقق يكون من قناة تعرفها أنت» (ت2). (3) s1's two items copy the structure of L2's two practice questions. The wording cues have the same cause as F3 and are not counted here again. | F4, F5 |
| 14 Use at work | 4 | L8 card as steps, for example «تحقق من قناة تعرفها أنت لا من بيانات الرسالة». L6 question for the manager «إن لم أكن أعرف سألت مديري اليوم». L5 first step «ابدأ بالبريد لأنه يستخدم لاستعادة كلمات مرور حساباتك الأخرى». | n/a |

Confidence on dimension 13 is medium. The decision does not depend on it, because the failures of ب3 and ب4 already require revise.

---

## Probes

### Probe 1: the guessing employee (scored items only, read the way a smart person who did not study would read them)

On this platform the explanation of each item shows on the same page right after it is answered (platform.md section 3). The guesser therefore sees earlier explanations before answering later items.

| Item | Answered by caution or shape? | Note |
|---|---|---|
| ت1 | Partly | Caution rules out a («لأن البريد جاء من عنوان العميل المعتاد»). The stem echo «قبل أي» points to b. Option c («صورة من خطاب البنك») is a real half-solution. |
| ت2 | Yes, by shape | Both distractors carry a clause («لأن الصورة», «لأتأكد أنه هو»). Option b repeats L2's distractor (F5). |
| ت3 | No | Both distractors look careful and break the rule: «أضغط الرابط وأتوقف إن طلب مني كلمة المرور» and «أرد عليه لأسأل هل هو حقيقي». This is the cleanest item. |
| ت4 | Yes, by shape | The content is strong: a is a real misconception and c is a half-solution. But both distractors carry a clause. |
| ت5 | Partly | The stem rules out a. Options b («بعد أن يريني بطاقة الشركة») and c need the rule. |
| ت6 | Partly | Option c («اسم مدينتي وسنة تخرجي») is rejected by common knowledge. Option a (reusing a strong password) is a real, careful-looking error, but it carries «لأنها». |
| ت7 | Yes | Caution and shape both decide it. Neither distractor looks careful. |
| ت8 | Mostly | Caution rejects «أنتظر لأرى». «أتصل بالرقم الذي اتصل منه» is a false check but a weak lure. |
| ت9 | Yes | Neither distractor looks careful, and the stem rules out a. |

**My judgement (not a measurement):** a careful employee who did not study, and who reads the explanation of ت1, has a real chance of reaching 7 of 9. Lint's 1 percent assumes uniform guessing and cannot see this. The pass-mark reason in design.md («فلا ينجح من لم يفهم») rests on that 1 percent.

### Probe 2: transfer (a new situation for each objective)

- **s1.** The account of a print shop the team uses asks you to pay today's deposit to a different account "because of an audit".
  - Lessons: they prepare for it (L2's two practice questions and the steps).
  - Assessment: shows only near transfer. ت1 has the same structure as L2 practice 1, and ت2 the same as L2 practice 2 (F5).
- **s2.** A chat message from an unknown number says «photos from yesterday's event» and has a link.
  - Lessons: L3's steps cover not clicking and «زر الإبلاغ عن الرسائل غير المرغوب فيها».
  - Gap: "report then delete" is never practised as a decision (F6).
- **s3.** A colleague at the next desk asks you to read out a code that "came to your phone by mistake".
  - Lessons: card rule 4 «لا يعطيان لأحد» covers it, but L4's text names only «يتصل بك أو يراسلك».
  - Assessment: measured by one item only, the phone-call version (ت4).
- **s4.** A new booking system asks for a password and you are tempted to reuse your email password with one digit changed.
  - Lessons and assessment: L5's steps and ت6 cover it.
  - Gap: no practice question asks the learner to choose or judge a password (F6).
- **s5.** You approved a sign-in prompt on your phone by reflex, then realised you were not signing in.
  - Lessons: card rule 6 applies, and L6 practised the fake-page version.
  - Assessment: never asks for this act (F1).
- **s6.** A website pop-up says your browser is out of date and offers a download button.
  - The course pushes speed («ثبت التحديثات في وقتها») without saying where a real update comes from. A learner could apply rule 7 to a fake prompt.
  - This is a transfer gap. It is passed on to pass B (ب6) and the source verifier (F10).

---

## Findings

**F1: blocking (gate ب3). Confidence high.**
- Location: ت8 (line 480); the design.md section 3 row for s5; the goal field line 39.
- What is wrong:
  - s5's only scored item requires calling the bank's fraud department. The goal field's act («تغير كلمة مرور الحساب المتأثر فورا ثم تبلغ بالطريقة المعتمدة في شركتك») is never required by a scored item.
  - design.md planned ت8 as «المدير في اجتماع وكلمة المرور تسربت», which would have measured it. The build moved away from the plan.
- What satisfies the rubric: at least one scored item in a new situation whose correct option requires changing the affected password at once and then reporting the approved way. Its distractors should be careful-looking half-solutions that break that order, for example reporting first and waiting for instructions, or changing the password later. ت8 can stay as an extra item or be replaced.

**F2: important (ب3, matrix and scope). Confidence medium.**
- Location: ت5 (line 445); the design.md section 3 rows for s3 and s5.
- What is wrong:
  - The matrix assigns ت5 to s3 as «الدعم التقني وبرنامج التحكم عن بعد». The built ت5 is a stranger at your desk asking you to unlock your computer. It measures s1's act (checking through a known channel) in a situation outside s1's stated condition in the brief («حين تطلب رسالة أو مكالمة»).
  - No lesson teaches that situation, and its explanation states a new rule: «من يطلب الوصول إلى جهازك باسم الدعم أو الصيانة يتحقق منه أولا».
  - As built, s3 has one scored item, not the two the design planned.
  - The matrix also lists s5 as practised in the review, which it is not, and leaves out the s6 item that is there (L8 practice 3).
- What satisfies the rubric: either build the designed s3 item, or keep ت5 as s1 and widen s1's condition in the brief and goal to in-person requests, with the lesson covering that situation. Either way, update the matrix to match the built items.

**F3: blocking (gate ب4). Confidence medium to high.**
- Location: options of ت1, ت2, ت4, ت6, ت7 and ت8; stems of ت1, ت5 and ت9.
- What is wrong:
  - 11 of 18 scored distractors carry a reason or purpose clause; no correct option does. This decides ت2 and ت4, and weakly ت8.
  - ت7's correct option is 2 words against two long options that each carry a reason.
  - Stems presuppose the answer:
    - ت1: «قبل أي تحويل» is echoed by «قبل أي تغيير».
    - ت5: «قبل أن تفتح له الجهاز» against «أفتح الجهاز».
    - ت9: «متى» against «أوقف التحديث التلقائي».
- What satisfies the rubric:
  - Options parallel in structure and close in length.
  - Reasons spread across correct and wrong options, or removed from both.
  - Neutral stems ("What do you do") that no option contradicts or echoes.

**F4: important (dimension 13, primary). Confidence medium.**
- Location: ت7, ت9 and ت8; the explanations of ت1 and ت2; design.md section 4.
- What is wrong:
  - ت7 and ت9 have no distractor that looks careful, so general caution decides them. Under probe 1's rule for security topics, they count as exposed. ت8's «أنتظر» is the same kind of weak lure.
  - Five items (ت1, ت2, ت4, ت5, ت8) are decided by one principle. The first explanations state that principle on the same page, so once it is seen the other four follow.
  - With 7 of 9 needed, the pass mark may not separate a careful non-learner from a learner. The written reason for the pass mark leans on the uniform 1 percent.
- What satisfies the rubric:
  - For ت7, ت9 and ت8, distractors that look careful but break the rule taught in L5, L7 and L6.
  - For some of the known-channel items, a half-solution that uses a known channel but still breaks a rule, so that applying the principle is necessary but not enough. One example: calling the known number and then still handing over the code.
  - A sentence in design.md section 4 that takes caution exposure into account, not only uniform guessing.

**F5: important (dimension 13, primary, and probe 2). Confidence high.**
- Location: ت1 against L2 practice 1; ت2 against L2 practice 2.
- What is wrong:
  - ت1 repeats L2 practice 1's structure: a known partner asks to change bank details, and the answer is to call the number on record.
  - ت2 repeats L2 practice 2's structure: an impersonated manager who cannot be reached, with urgency. It also reuses L2's distractor and nearly its feedback: «أسأل المرسل في البريد عن أمر لا يعرفه إلا مديري» with «المحتال قد يجد معلومات ... على الإنترنت والسؤال يمر عبر قناته هو», against «أسأله عن اسم مشروعنا الحالي» with «المحتال قد يعرف ذلك من الإنترنت والسؤال يمر عبر رقمه هو».
  - s1 carries the most weight, yet its scored transfer is near only. Lint's text-similarity check cannot see this.
- What satisfies the rubric: at least one s1 item whose surface and trap differ from both L2 practice questions.

**F6: important (practice coverage under ب3; the gate is still met at the level of each objective). Confidence medium.**
- Location: L3 practice 1 and 2; L5 practice 1 and 2; ت3; ت6.
- What is wrong:
  - Both L3 practice questions reward a known-channel check («أتابع الشحنة من موقع شركة التوصيل الرسمي», «أتصل به على رقمه المعروف»), not "report then delete". Yet ت3 scores exactly «لا أضغطه وأبلغ عنه ثم أحذفه».
  - L5's practice questions ask why to start with email (a recall question) and whether MFA is needed. None asks the learner to choose or judge a password, yet ت6 scores that.
- What satisfies the rubric: one practice decision for report-and-delete and one for choosing or judging a password. L5 practice 1 could become the second.

**F7: improvement (ب3 fidelity, dimension 4). Confidence high.**
- Location: goal field, lines 38 to 40.
- What is wrong: the goal field leaves out conditions that are in the brief:
  - s4: «في حدود ما تعتمده الشركة لحسابات العمل».
  - s5: «ويعرف تلك الطريقة قبل أن يحتاجها».
  - s6: «والحرجة أولًا، في حدود ما تديره الشركة».
  - ت9 scores "critical first", which the goal field does not state.
- What satisfies the rubric: add the short conditions.

**F8: improvement (dimension 12). Confidence high.**
- Location: L5 practice 1 option a; L3 practice 1 option 2; L6 correct option; ت3 a and b.
- What is wrong: «ليست السبب المذكور» gives no reason. Several feedbacks cite «الإرشادات» instead of the signal in the situation.
- What satisfies the rubric: each feedback says why, and points to what in the situation should have been noticed.

**F9: improvement (dimension 3). Confidence medium.**
- Location: L2 practice 1, ت1, ت2, L8 practice 2.
- What is wrong: these situations assume payment-processing or data-holding duties, while the audience is every employee.
- What satisfies the rubric: the owner confirms these tasks happen at the company (rubric section 7, question 1). Alternatively, frame them so a non-finance employee sees their own part in them.

**F10: for the source verifier and pass B, not decided here. Confidence medium.**
- Possible internal facts assumed without an approved document: an IT department that knows about visits (ت5 «مع قسم التقنية»), an internal sender called «قسم تقنية المعلومات» (ت3), «الدعم التقني في شركتك» (L4). The brief records gap ف3.
- ت6 places a password choice inside a work system whose rules the company may set (gap ف2).
- The verifier should confirm that the Assessment lesson's sources support ت5's explanation rule and ت8's «من أول الخطوات».
- Rule 7 is silent on fake update prompts (probe 2, s6). This is for pass B (ب6).

---

## Revision list (by location)

1. **ت8, or a new item:** make s5's act (change the password at once, then report the approved way) required by a scored item (F1).
2. **ت5:** build the designed s3 item, or widen s1 to in-person requests and teach it. Then update the design.md matrix, including the review row (F2).
3. **Options and stems:**
   - Make options parallel in ت1, ت2, ت4, ت6, ت7 and ت8.
   - Make the stems of ت1, ت5 and ت9 neutral (F3).
4. **Distractors in ت7, ت9 and ت8:** give them careful-looking half-solutions. For some known-channel items, add a half-solution that uses a known channel but still breaks a rule (F4).
5. **ت1 or ت2:** give it a new surface and a new trap (F5).
6. **Practice:**
   - Add a report-and-delete decision in L3.
   - Add a password choice decision in L5 (F6).
7. **Improvements:**
   - Add the goal-field conditions (F7).
   - Fix the feedback items listed in F8.
   - Get the owner's confirmation on the role-specific situations (F9).

## Strengths to keep

1. **The assessment design.** Nine situations that are not in the lessons, one attempt each, unlimited practice, and an intro that says «للنجاح» (L9 lines 379 to 384; design.md section 4). This removes version 1's leak between attempts.
2. **ت4's content.** The learner dialled the scam number from the text themselves, and the feedback points to the exact signal: «اتصلت بالرقم الذي في الرسالة لا برقم البنك الذي تعرفه». Keep it, with the wording fixed under F3.
3. **Half-solution distractors and honest handling of internal gaps.**
   - Distractors that look careful and break the rule: ت3 «أضغط الرابط وأتوقف إن طلب مني كلمة المرور», ت5 «أفتحه بعد أن يريني بطاقة الشركة», ت1 «صورة من خطاب البنك».
   - The L6 checklist «اعرف قبل أن تحتاج», in place of an invented reporting channel.
