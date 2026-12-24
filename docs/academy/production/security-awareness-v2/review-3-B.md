Review 3, pass B: Security Awareness v2 (experience and language)

Read: `.claude/agents/course-reviewer.md`, `docs/academy/production/rubric.md`, `docs/academy/production/register.md`, `.claude/skills/course-production/references/platform.md`, `.claude/skills/course-production/references/writing.md` (for the language rules that platform.md points to), `docs/academy/programs/security_awareness_v2.py`, and in `docs/academy/production/security-awareness-v2/`: `brief.md`, `design.md`, `sources.md`, `lint-3.txt`. I did not open any `review-*.md`, `claims-2.md`, `.env*`, `build/*access*` or `campaign/` file.

Calibration: there are no recorded owner decisions yet, so none could be used to calibrate. Every score below comes from the rubric anchors alone. Dimensions 5 to 10, 15 and 16 stay advisory under rubric section 6, rule 2.

Lessons in course order: L1 لماذا تبدو الرسالة مقنعة, L2 التحقق الحقيقي والتحقق الشكلي, L3 الرابط والمرفق, L4 حين يطلب أحد الرمز, L5 حساب لا تفتحه كلمة مرور وحدها, L6 التحديثات, L7 الدقائق الأولى, L8 البطاقة كاملة, L9 التقييم. Scored questions in file order (all in L9): ت1 leaked shop password, ت2 phone company caller, ت3 critical update before a presentation, ت4 caller ID shows the bank, ت5 HR survey password, ت6 mailbox almost full, ت7 finance form, ت8 colleague asks for a code, ت9 optional two step verification.

---

Pass: B

Decision for this pass: **accept**. Rubric section 6, accept rule: gate ب6 passes, no dimension in this pass is at 1 or 2, and none of the critical dimensions (1, 3, 4, 13) belongs to this pass. The improvement findings and the one important finding go to the author and owner as notes, not conditions. This is the pass B decision only. The course decision also needs pass A and the source verifier.

Gates:
- **ب6 safety and privacy: pass, at no location.**
  - No personal data and no confidential company information.
  - No UK or US reporting numbers or addresses. A grep for 7726, report@, ReportFraud and Report Fraud found only the IC3 source link.
  - Every company-specific step is conditional or sent to the manager. Examples: «بالطريقة التي تعتمدها شركتك» (L3 steps, L7 steps, ت5), «إن كانت شركتك تعتمد مدير كلمات مرور» (L5), «إن كانت شركتك تدير تحديثات جهاز العمل» (L6), «ويحل أمر دخوله مع المسؤول عن النظام» (ت8), and the L7 checklist «إن لم أعرف أسأل مديري اليوم».
  - Every correct option, if applied, is safe: hang up and call the official number, never give a code or password, contact the bank on its official number.
  - One low-risk gap, which does not fail the gate: finding 9.

Outside this pass (seen, not decided):
- ب1: in L5, «الأقوى كلمة مرور طويلة من ثلاث كلمات عشوائية» can read as "the strongest", while the English says "A stronger one". The evidence pack (KM9) supports only "a good method to consider" and notes that CISA's guidance differs. Verifier to check (finding 4).
- ب2: I found no invented internal fact.
- ب5: the lint shows 0 errors, 0 warnings and 8 notes. Its guessing figure is 1 percent. Its overlap notes include 99 Arabic and 152 English shared six-word phrases with v1. Both languages are complete and parallel: steps 3/3, 5/5, 4/4, 7/7, checklist 4/4. The clause that each language is written for its reader is touched by findings 2 to 4.

Scores:
- **5 Sequence: 3.**
  - Most lessons visibly use the earlier ones. The right answers in L3 and L4 apply rule 2: «أتابع الشحنة من موقع شركة التوصيل الرسمي» (L3) and «أنهي المكالمة وأتحقق من الطلب عبر قناة أعرفها» (L4). L5 links back to L4 explicitly: «والرمز الذي يصلك برسالة هو الرمز الذي تعلمت في الدرس السابق ألا تعطيه لأحد».
  - Difficulty ramps from spotting signs (L1) to real versus false checks (L2), to half-solution decisions (L3 to L5), to a mixed review (L8).
  - It is short of 4 for three reasons. L6 stands on its own (finding 7). The L8 review mixes only three of the six behaviours (finding 6). L1 and L3 reuse the same parcel scenario without building on it (finding 5).
- **6 Explanation: 3.**
  - One idea per part, with a reason and a usable example. L2 sets two notices side by side: «تحقق شكلي» and «تحقق حقيقي». L4 gives the reason before the rule: «فمن يأخذه منك يستطيع أن يدخل باسمك». L5 gives a usable example: «مثل جمل قلم غيمة ولا تستعمل هذا المثال نفسه».
  - It is short of 4 because rule 3 on the card the employee keeps is unclear on its own (finding 1).
- **7 Realism: 3.**
  - Several situations have small, honest details. L4: «من رقم يحمل اسم مديرك وصورته / يقول إنه في المطار». ت7: «قال مديرك في اجتماع الصباح إن المالية سترسل اليوم نموذجا». ت5: «ومديرك في اجتماع طويل». ت3: «وأمامك عرض تقديمي بعد ساعة». ت2 (a phone company caller asking for ID number and date of birth) is very recognisable locally.
  - It is short of 4 because some situations need the owner to confirm them, assume a role, or have no detail at all (finding 8).
- **8 Creative distinction (does the new idea serve the goal): 4.**
  - The real versus false check idea directly targets the knowledge gap the brief names («الفرق بين التحقق الحقيقي والتحقق الشكلي»). It produces the half-solution wrong options throughout: «أطلب منه أن يذكر رقمي الوظيفي» (L4), «أطلب منه أن يذكر رقم خطي أولا» (ت2), «أطابق الرقم الظاهر مع رقم البنك في بطاقتي» (ت4).
  - L2 to L7 open with a question, not an explanation. The L8 card is a summary, but it is framed as a work tool («انسخها واحتفظ بها حيث تراها في عملك») and followed by a notice that sends the employee back to work, so the banned summary ending is justified.
  - How different the course is from earlier courses is the lint's job, not mine.
- **9 Experience: 4.**
  - The card runs from L1 («كل درس يضيف قاعدة إلى بطاقة توقف وتحقق وهذه أولاها») through a rule at the end of every lesson, to the full card in L8.
  - The course ends in the work: «وإن لم تعرف بعد طريقة الإبلاغ في شركتك فاسأل مديرك اليوم» (the notice after the assessment), plus the L7 checklist «اعرف قبل أن تحتاج».
  - The card's rule 3: same cause as finding 1, not lowered here.
- **10 Learner engagement: 4.**
  - There are 17 practice questions and 9 scored questions. Every lesson asks for at least one decision, and 8 practice questions come before the explanation (L1 q1, L2 q1, L3 q1 and q2, L4 q1, L5 q1, L6 q1, L7 q1).
  - There are prediction (L1 q1), discrimination (L1 multiple choice) and decision (L3 «ماذا تفعل بها» before the steps) activities.
  - The thinnest point is noted in finding 7.
- **15 No filler: 4.** Probe 3 found no element whose deletion leaves every objective unharmed (see Probes).
- **16 Language: 3.**
  - The Arabic is plain modern standard Arabic in the second person, with verbs rather than heavy nouns. Example: «الرد يذهب إلى من أرسل البريد نفسه فإن كان مزيفا جاءك التأكيد ممن زيفه».
  - The English is mostly natural, with no contractions or apostrophes. Example: "A reply goes to whoever sent the email so if it is fake the confirmation comes from whoever faked it".
  - None of the phrases banned in writing.md appear.
  - It is short of 4 because of words that read two ways without vowel marks (finding 2), several literal or stiff English lines (finding 3) and one difference in degree between the Arabic and the English (finding 4).

No score is below 3, so no root cause is required.

Probes:
- **Probe 3, deletion.** I went element by element through L1 to L9. Every block serves at least one of س1 to س6 or a platform requirement (sources, and the line «للنجاح في الدورة»). Three cases were checked and kept:
  - The opening notice of L1 makes the questions before the explanation workable, and the design requires it.
  - The rule notices at the end of each lesson and the full L8 card repeat each other on purpose. The card is the work tool, and deleting it would cost the course its ending in the work.
  - In ت1, ت5 and ت8 the explanation is close to the correct option's feedback, but it is the only statement of the principle a learner who answered wrong sees, so it is not filler.
  - The only partial overlap is the repeated parcel scenario in L1 and L3 (finding 5). L3 q1 still adds something (you really are expecting a parcel, and it asks for an action), so it is not filler.
- Probes 1 and 2 belong to pass A and were not run.

Findings:
1. **Important, medium confidence. Location: L3 closing notice, and line 3 of the L8 card under its introduction.**
   - What is wrong: rule 3, «لا تفتح ولا ترد ولا تضغط بل أبلغ واحذف» / "Do not open or reply or click but report and delete", names neither its object nor its condition (a suspicious message).
   - The card introduction says to use the card before acting on «أي رسالة أو مكالمة تطلب مالا أو رمزا أو كلمة مرور أو بيانات». Read that way, rules 2 and 3 sit side by side with nothing saying which applies when.
   - L3 teaches that decision point, but the card drops it: «إن لم تكن متأكدا فتواصل مع الجهة من موقعها الرسمي» in the steps, and «وأنت متأكد أنها احتيالية» in L3 q2.
   - Taken literally, the card would have the employee in ت7 report and delete the finance form instead of checking it.
   - To satisfy the rubric: rule 3 names its object (the links and attachments of a suspicious message) and its condition, so that rules 2 and 3 read as one decision. Change it in both languages, in L3 and on the card. Primary dimension is 6; dimension 9 has the same cause.
2. **Improvement, medium confidence. Location: L5 second text, L5 practice 2, ت9 explanation, L8 practice 3.**
   - What is wrong: some Arabic words read two ways without vowel marks. writing.md says to rewrite rather than trust context.
   - «إذا سرقت» (L5 second text).
   - «حتى إن سرقت كلمة المرور» (L5 practice 2, feedback on the correct option) and «حتى إن سرقت كلمة مروره» (ت9 explanation). With the verb before the object, these also read "even if you stole the password".
   - «دون أن ينتظر تذكره» (L8 practice 3, correct feedback).
   - «حتى يثبت التحديث» (L8 practice 3, feedback on the second option). Elsewhere the course uses يثبت to mean "proves" (L4, ت4, ت7).
   - To satisfy the rubric: wordings with one reading only, for example a noun form such as «بعد سرقة كلمة المرور».
3. **Improvement, medium confidence; the item on L2 is low confidence. Location: several English lines.** What is wrong: some English lines are literal or stiff.
   - ت3, feedback on the third option: "The end of the week is far from as soon as possible". The Arabic «بعيدة عن أقرب وقت ممكن» is awkward too.
   - ت3, correct feedback: "You kept your presentation".
   - L8 practice 1: "the secret code" for «الرمز السري». An English reader expects PIN. In Arabic it also sits close to «الرمز», which the course uses for the verification code.
   - L8 practice 3, correct feedback: "without waiting for them to remember". "Them" reads as the updates.
   - L4 rule and the card: "A code or a password is never handed over". It is passive and drops "to anyone", which is the point of the rule; the Arabic says «لا يعطيان لأحد».
   - L8 practice 3: "Makers".
   - ت6 explanation: "A claim to be an internal department with urgency and a link to open".
   - Low confidence: the L2 label "A false check" can read as "a check that came out wrong". The summary's own wording, "one that only looks careful", is clearer.
   - To satisfy the rubric: lines a colleague would say, carrying the same meaning as the Arabic.
4. **Improvement, medium confidence. Location: L5 first text.**
   - What is wrong: «الأقوى كلمة مرور طويلة...» can read as "the strongest", while the English says "A stronger one is long...". The two languages state different degrees.
   - To satisfy the rubric: the same degree in both, within what the evidence pack supports. This also concerns ب1.
5. **Improvement, high confidence. Location: L1 practice 1 and L3 practice 1.**
   - What is wrong: both use the same scenario: a delivery company, a held parcel, a fee and a link. L3 neither refers back to L1 nor changes the scenario, so the repetition reads as reuse rather than building.
   - To satisfy the rubric: either a different scenario in L3, or an explicit link back to L1 that turns it into a step up (same message, and now you are expecting a parcel). Primary dimension is 5; dimension 15 has the same cause.
6. **Improvement, medium confidence. Location: L8.**
   - What is wrong: the four mixed review questions cover س1 twice, س6 and س5. Rules 3, 4 and 5 (س2, س3, س4) are not reviewed before the assessment.
   - To satisfy the rubric: the mixed review touches more of the behaviours. Dimension 5.
7. **Improvement, low confidence. Location: L6.**
   - What is wrong: L6 has a single decision, and its right answer («أثبتها في أقرب وقت ممكن») can be reached by common sense. The harder cases appear only in L8 practice 3 and ت3: a bad moment, a device the company manages, automatic updates switched off. L6 also builds on nothing before it.
   - To satisfy the rubric: the L6 decision carries one real tension. Dimension 10; it is also noted under 5.
8. **Improvement, low confidence; questions for the owner. Location: L2, L8, L5, L6, ت8, ت9.**
   - Gift cards for clients before noon (L2 practice 2): does this pattern happen here?
   - Two situations assume a role not every employee has: paying a supplier (L2 practice 1, kept on purpose with the payment procedure line) and access to the customer data file (L8 practice 2).
   - The Arabic-script password example «جمل قلم غيمة» sits next to an option built on «حرف كبير» (L5 practice 1). Would employees type Arabic words at work login screens? The owner or IT should confirm.
   - ت8: a colleague at the next desk asks for a code that «وصل إلى هاتفك بالخطأ». Is this plausible here?
   - L6 practice, L5 practice 1 and ت9 have no small detail.
   - Dimension 7.
9. **Improvement, low confidence. Location: L7 steps and L7 practice.**
   - What is wrong: «سارع إلى تغيير كلمة مرور أي حساب تأثر» does not say where to change it. The situation is a password typed into a fake page reached from an email. The course's rule 2 makes it unlikely the employee goes back through the link, so this is not a ب6 failure.
   - To satisfy the rubric: a few words tying the change to a site or app the employee already knows. Dimension 6, in the direction of ب6.

Strengths to keep:
1. The real versus false check idea and the wrong options it produces: L2's paired notices, L4 practice 1 «أطلب منه أن يذكر رقمي الوظيفي», ت2 «أطلب منه أن يذكر رقم خطي أولا», ت4 «أطابق الرقم الظاهر مع رقم البنك في بطاقتي».
2. A visible build that ends in the work: the rule added at the end of each lesson, L5's link back to L4, the mixed L8 review, the L7 checklist «اعرف قبل أن تحتاج», and the notice after the assessment «فاسأل مديرك اليوم».
3. Small, honest details in the situations: L4 practice 2 (the manager's name and picture, at the airport), ت7 (the form announced at the morning meeting), ت5 (the manager in a long meeting), ت3 (a presentation in an hour).
