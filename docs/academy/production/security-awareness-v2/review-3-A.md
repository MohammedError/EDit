Review 3, pass A: Security Awareness v2 (alignment and assessment)

Read: .claude/agents/course-reviewer.md, docs/academy/production/rubric.md, docs/academy/production/register.md, .claude/skills/course-production/references/platform.md, docs/academy/programs/security_awareness_v2.py, docs/academy/production/security-awareness-v2/brief.md, design.md, sources.md, lint-3.txt. I also grepped docs/academy/programs/lint.py to see which checks "clean" covers, and read workplace_devices.py lines 196 to 211 to check the lint's shared-phrase note against ت3. I did not open any review-*.md, claims-2.md, .env*, build/*access* file or anything under campaign/.

Calibration: there are no examples of the owner's earlier decisions yet, so none were used. These scores are not calibrated against a human.

Naming: L1 to L9 in course order (L8 is "البطاقة كاملة", L9 is "التقييم"). ت1 to ت9 are the L9 questions in file order: ت1 shop leak, ت2 phone-company caller, ت3 critical update, ت4 bank caller ID, ت5 fake HR survey, ت6 mailbox full, ت7 finance form, ت8 colleague asks for a code, ت9 optional 2SV. I did not judge answer position.

```
Pass: A

Decision for this pass: ACCEPT
Rule (rubric section 6, accept): all gates in this pass pass (ب3, ب4, ب7). The critical dimensions in this pass are 3 = 3, 4 = 4 and 13 = 3, all at 3 or above. No dimension is at 1 and none is at 2. This covers pass A only. Dimension 1, ب1, ب2, ب5, ب6 and the pass B dimensions are decided elsewhere. Findings 1 to 3 are "important" and belong on the owner sheet, but they do not change the decision under the rule.

Gates
- ب3 objectives: PASS.
  - The goal field has six lines, and each is one of brief behaviours س1 to س6 written as an observable act with its condition. Examples: س3 "ولو كان زميلا تعرفه"; س4 "في حدود ما تعتمده شركتك"; س5 "وأن تسأل عن تلك الطريقة قبل أن تحتاجها"; س6 "وخاصة الحرجة".
  - Every objective has at least one practice and at least one scored question that needs the act: س1 L2 (2 practices) and L8, scored ت2 and ت7. س2 L3 (3), scored ت6. س3 L4 (2), scored ت4 and ت8. س4 L5 (2), scored ت1 and ت9. س5 L7 and L8, scored ت5. س6 L6 and L8, scored ت3.
  - No scored question measures anything outside the objectives. The file matches the matrix in design.md section 3.
  - One small wording drift in goal line 1 (finding 6). It is not a failure.
- ب4 assessment integrity: PASS.
  - Nine single-answer questions, three options each, attempts=1. The pass mark is 75, which means 7 of 9 (77 passes, 66 fails). Blind-guess chance is 163/19683, about 0.8%; the lint reports 1%. Both are under 10%.
  - The pass mark is justified in writing in design.md section 4.
  - The L9 intro says "تحتاج إلى سبع إجابات صحيحة للنجاح في الدورة", i.e. right answers are needed to pass, not to complete.
  - All stems are a neutral "ماذا تفعل".
  - With one attempt, the explanation and feedback appear only after the answer, so nothing leaks inside the designed flow.
  - For every distractor I can name who falls for it and why (see probe 1).
  - Two caveats that are not gate failures: the retry path (finding 1) and option-shape regularity (findings 2 and 4).
- ب7 training is the answer: PASS. In brief.md, "لماذا لا تحدث اليوم" separates knowledge and skill (training), pressure (partly training) and environment (not training). "ما ليس تدريبًا ويبقى خارج الدورة" lists tools, the reporting channel, update management and the finance procedure. The course sends these to the manager as questions: the L7 checklist "إن لم أعرف أسأل مديري اليوم" and the L9 closing notice.
- Observations for gates owned by others (not decided here):
  - ب5: lint-3 shows 0 errors and 0 warnings. Shared-phrase notes with v1 (99 Arabic, 152 English) are expected for a next version.
  - ب2: ت5 marks "wait for instructions" as wrong while the company procedure is unknown (finding 3).
  - ب1: the ت9 explanation's wording may overstate what MFA does (finding 8).

Scores
- 3 Link to employee need: 3.
  - Evidence: every lesson opens on a situation tied to a brief behaviour. L3 "وأنت تنتظر شحنة فعلا هذا الأسبوع"; L4 "يقول إنه من الدعم التقني في شركتك"; L7 "أدخلت كلمة مرور حسابك في الصفحة". The pressure situations match the need analysis's "ضغط الموقف": "قبل الظهر", "في المطار", "بعد ساعة".
  - Why not 4: L2's opening case, "مورد تتعامل معه منذ سنوات ... تحويل دفعة هذا الشهر", assumes a payment role that "كل موظف" does not have. design.md section 7 admits this. Whether these situations really happen in this company is owner question 1.
- 4 Clarity of objectives: 4. All six goal lines pass the "how would I see them do it" test, e.g. "أن تغير كلمة مرور الحساب المتأثر فورا وتبلغ فورا بالطريقة المعتمدة في شركتك". Minor drift noted in finding 6.
- 11 Quality of interactions: 4.
  - 17 practice questions, almost all decisions in new cases: L3 practice 1 (you are really expecting a parcel), L4 practice 2 ("رقم يحمل اسم مديرك وصورته"), and L8's mixed review across four objectives.
  - Weakest: L1 practice 2 classifies signs right after the details element that lists them. L6 has only a pre-explanation question, and its application comes later in L8.
- 12 Quality of feedback: 4.
  - Every option has a reason, and many point at the cue in the situation. ت7a "إعلان المدير عن نموذج لا يثبت أن هذا البريد منه"; ت4a "الرقم الظاهر في المكالمة قد يزيف فتطابقه لا يثبت شيئا"; L1 practice 1 option 2 "لكنك تنتظر هذا الملف وهو لا يطلب مالا".
  - A few are generic, e.g. the L6 key "كثير من التحديثات يسد ثغرات أمنية".
- 13 Strength of assessment: 3.
  - Evidence: all nine situations are new surfaces, and several add traps the lessons did not rehearse. ت4a "أطابق الرقم الظاهر مع رقم البنك في بطاقتي" turns L2's card step against the learner. ت5a "أبلغ أولا وأنتظر ما يطلبه المسؤولون". ت7a, the announced form. ت8b "بعد أن أتأكد من مديره". Every distractor is a real error. Blind guess is about 1%.
  - Why not 4: the guessing-employee probe finds the right answer is the most cautious option in all nine. In ت1 and ت9 it works in practice (finding 2). ت4 and ت2 have an odd-one-out shape (finding 4). ت6 is near transfer (finding 5).
- 14 Applicability at work: 4.
  - A work tool: the L8 card "انسخها واحتفظ بها حيث تراها في عملك".
  - A manager question: the L7 checklist and the L9 notice "فاسأل مديرك اليوم".
  - Concrete first steps: L5 "ابدأ ببريدك", 2SV where offered, automatic updates.
  - "Tomorrow morning" has a clear answer.

Probes
1. Guessing employee. I answered ت1 to ت9 with no lessons, as a careful person who has not studied.
   - In all nine, general caution ("give nothing, act now, do the most") points to the right answer.
   - The rubric's exception (distractors are careful-looking half-solutions that break a course rule) is met in all nine, so no item counts as exposed under the rubric.
   - By item:
     - ت5 is the most discriminating. "Report and wait" can look more proper than the right answer.
     - ت8b, ت4a and ت7a/b carry the course's own rules well.
     - ت2b and ت6a are moderate.
     - ت3a ("حتى أتأكد أن التحديث لا يسبب مشكلات") is moderate.
     - ت1 and ت9 are weak. Their half-solutions state the gap outright ("وأبقي كلمة بريد العمل كما هي", "وأؤجل التحقق بخطوتين", "أتركه"), so caution alone answers them.
   - Shape: in ت4 both distractors end "ثم أقرأ (له) الرمز", and in ت2 both distractors give data ("أؤكد"), so the right answer is the odd one out.
   - My rough estimate is that a careful non-learner could get close to 7 of 9. This can only be confirmed with learner data (the rubric section 9 check on which distractors anyone picks).
2. Transfer. One new situation per objective, not in the course:
   - س1 (a WhatsApp message from a "new CEO number" asking for a client price list): prepared by L2 practice 2, L4 practice 2 and L8 practice 2.
   - س2 (an unexpected external calendar invite with an attachment): prepared by rule 3 and L3. Calendar invites are not named, but the rule carries over.
   - س3 (a manager asks in person for your password to cover your inbox): prepared by the L4 text "ولو كان مديرك أو زميلك". In-person requests are only practised in the assessment (ت8).
   - س4 (a new HR portal; you are tempted to reuse the email password): prepared by L5.
   - س5 (you notice at the weekend that you entered card details on a fake courier page): prepared by the L7 steps and L8 practice 4.
   - س6 (a phone that holds work email has had an update waiting for a week): prepared by L6, ت3 and L8.
   - Transfer is good overall. The weak spots are ت6, which recombines L3's practice moves, and ت3, whose surface repeats a workplace_devices practice (finding 5).

Findings
1. IMPORTANT. Confidence: high on the mechanism, medium on the impact. Where: L9 explanations; design.md section 4, "أثر تشغيلي".
   - Problem: design.md makes a per-question retry granted by an administrator the route for anyone who fails. Before that retry the learner has already seen the explanation and the feedback for the option they chose. Most explanations restate or closely paraphrase the right answer:
     - ت5 explanation "فغيرها فورا وأبلغ فورا بالطريقة التي تعتمدها شركتك" against its answer "أغير كلمة المرور الآن وأبلغ فورا بالطريقة المعتمدة".
     - ت8 explanation "ولا يعطى لأحد ولو كان زميلا تعرفه".
     - ت1 explanation "فغيرها في كل حساب استعملتها فيه".
     - ت4, ت7 and ت9 are the same.
   - Effect: the 1% figure and the pass-mark justification hold only for the first sitting. A pass after a granted retry is not evidence.
   - This does not fail ب4, because the course itself uses the single attempt that platform.md approves.
   - What would satisfy: either the nine explanations state the principle without restating the right action (platform.md's rule for scored questions with a retry), or design.md tells the owner plainly that a pass after a granted retry does not measure anything, so the owner sets the retry policy knowingly.
2. IMPORTANT. Confidence: medium. Where: L9, ت1 and ت9 in particular, and the pattern across all nine.
   - Problem: the right answer is always the most cautious option. In ت1 and ت9 the distractors spell out what they leave undone, so general caution is enough in practice. This keeps dimension 13 at 3.
   - What would satisfy: in at least ت1 and ت9, one distractor that looks at least as cautious as the right answer but breaks a course rule. For example, in ت1, changing both accounts to one new shared password, which breaks "مختلفة لكل حساب".
3. IMPORTANT. Owner question in the direction of ب2, not decided here. Confidence: low to medium. Where: ت5, option a.
   - Problem: "أبلغ أولا وأنتظر ما يطلبه المسؤولون قبل أي تغيير" is marked wrong, but the company's incident procedure is unknown (gap ف1). If the approved procedure tells staff to wait for instructions, this scored question penalises following it. The external sources (S26 "right away") and the brief ("يغير فورًا ويبلغ فورًا") do support the right answer.
   - What would satisfy: the owner confirms that no company practice asks staff to wait before changing a password.
4. IMPROVEMENT. Confidence: medium. Where: ت4, and more weakly ت2 and ت8.
   - Problem: the right answer is the only option that holds back, and both distractors hand over ("ثم أقرأ الرمز" / "ثم أقرأ له الرمز"; in ت2 "أؤكد"). design.md section 4 bans exactly this ("ولا يكون الصحيح ... الرفض الوحيد بين خيارين يعطيان"). The rubric is still met, because the distractors are careful-looking half-solutions.
   - What would satisfy: one distractor per item that holds back but is still wrong, for example a check through the caller's own channel.
5. IMPROVEMENT. Confidence: medium. Where: ت6 and ت3.
   - ت6 has a new surface, but its options recombine L3's moves: ت6a matches L3 practice 1's "أضغط الرابط لأرى", ت6c matches L3 practice 3's "أرد على البريد نفسه وأسأله", and the right answer matches L3 practice 2's.
   - ت3's situation repeats a practice in workplace_devices.py line 208, "ظهر على جهاز العمل إشعار بتحديث أمني أثناء انشغالك".
   - What would satisfy: one trap in ت6 that L3 did not rehearse, as ت4 and ت7 have.
6. IMPROVEMENT. Confidence: medium on the drift, low on the tension. Where: PROGRAM goal, line 1.
   - The line drops part of the brief's condition for س1: "غير المعتاد" and "ولو بدت من مدير أو جهة رسمية".
   - It also lists "رمز أو كلمة مرور" among requests to check before acting, which sits uneasily with line 3 ("never give"). ت8b, "check with his manager then give", exploits exactly that reading. The L4 text "مهما كانت صفته" does carry the absolute rule.
   - What would satisfy: goal line 1 carries the brief's condition as written.
7. IMPROVEMENT. Confidence: high. Where: the assessment design.
   - س2, س5 and س6 each have one scored question (ت6, ت5, ت3). With 7 of 9 needed, a learner can miss two of these and still pass with no evidence on two behaviours.
   - The rubric does not require per-objective mastery. This is for the owner to know.
8. IMPROVEMENT. For the source verifier, ب1 direction. Confidence: low. Where: ت9 explanation.
   - "الطريقة الثانية تحمي الحساب ... حتى إن سرقت كلمة مروره" reads as absolute. sources.md KM10 asks for "much harder" wording, never "impossible".
   - The L5 feedback, "يجعل الدخول أصعب بكثير", already has the safe form.

Strengths to keep
- L9 traps that test the course's own rules, not general caution: ت4a, which turns L2's card step against a spoofed caller ID; ت5a, report and wait; ت8b, a check that breaks rule 4; ت7a, the expected form.
- A sound assessment design that is justified in writing: L9 intro and design.md section 4. Nine new situations, one attempt, 7 of 9, about 1% blind guess, and "للنجاح في الدورة".
- Company gaps are handled without inventing procedure: the L7 checklist "اعرف قبل أن تحتاج", the repeated "بالطريقة التي تعتمدها شركتك", and the L9 closing notice that sends the employee to the manager.
```
