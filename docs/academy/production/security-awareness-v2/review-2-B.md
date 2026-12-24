Review 2, pass B: Security Awareness v2 (experience and language)

Read: `.claude/agents/course-reviewer.md`, `docs/academy/production/rubric.md`, `docs/academy/production/register.md`, `.claude/skills/course-production/references/platform.md`, `.claude/skills/course-production/references/writing.md` (the platform page points to it for the visible-text rules), `docs/academy/programs/security_awareness_v2.py`, and in `docs/academy/production/security-awareness-v2/`: `brief.md`, `design.md`, `sources.md` and `lint-2.txt`. I did not open `review-1-A.md` or `review-1-B.md`. Section 8 of `design.md` summarises the first review round; I judged the current files on their own.

Calibration: there are no examples of the owner's earlier decisions yet, so none were used. Under rubric section 6 rule 2, dimensions 5 to 10, 15 and 16 stay advisory.

Naming: lessons are L1 to L9 in course order. Scored questions are ت1 to ت9 in file order. Practice questions are named by lesson and position, for example "L4 practice 1".

```
Pass: B

Decision for this pass: accept
Rule that decided it: rubric section 6, "accept". Gate ب6 passes. No dimension in this pass is at 1 or 2. The critical dimensions (1, 3, 4, 13) are outside this pass. The findings below are recorded with their severity but do not change the decision, because the decision follows the rule and not the number of findings. The course's final decision still needs pass A and the source verifier.

Gates
- ب6 safety and privacy: PASS. No local or systemic failure.
  - No personal data, no names, no confidential or company facts.
  - Every unknown is handled with "the way your company approves": L3 steps line 3, L7 steps line 4, ت5 correct option "ثم أبلغ بالطريقة المعتمدة".
  - The course never claims what company IT does. L4 practice 1 correct option is "أنهي المكالمة وأتحقق من الطلب عبر قناة أعرفها", and the L7 checklist has "أعرف كيف يتواصل معي الدعم التقني في شركتي".
  - No UK or US reporting numbers or addresses appear as instructions.
  - I found no guidance that would harm the employee or the company if applied. Two owner questions are recorded as findings 11 and 12.
- Outside this pass (reported, not decided):
  - ب1, for the source verifier:
    (a) L6 English text says "critical ones first", but the Arabic says "وخاصة الحرجة منها" (especially). Pack KM12 says S10 "sets no strict order", although brief س6 says "الحرجة أولًا".
    (b) L4 text "فمن يأخذه منك يستطيع أن يدخل باسمك" and the ت8 feedback "يدخل به من يملكه إلى الحساب" present the code alone as enough to sign in. Check this against S17 and S18.
    (c) L3 practice 2 feedback "الحذف وحده يتركها تصل إلى غيرك" is an inference that no excerpt in the pack states.
  - ب2: no invented internal fact found. Gaps F1, F4 and G5 are handled as the brief requires.
  - ب5: `lint-2.txt` shows 0 errors, 0 warnings and 8 notes. The bilingual mismatch in (a) and the English issues in finding 5 bear on ب5's "written for its reader" condition.

Scores
- 5 Sequencing quality: 3
  - Strong: later lessons apply L2's rule. L3 practice 1 correct option is "أتابع الشحنة من موقع شركة التوصيل الرسمي", and L4 practice 1 is "أتحقق من الطلب عبر قناة أعرفها". The L8 review mixes four topics (refund, customer file, updates, a code given to a bank caller). The assessment order is mixed, and its traps are harder than the practice ones (ت4 "يظهر فيه اسم بنكك ورقمه الذي تعرفه").
  - Short of 4: L5 does not build on L4 (finding 8). L6 stands alone, which comes from the topic itself.
- 6 Explanation quality: 3
  - Strong: the L2 notices pair "تحقق شكلي" with its reason "كل ذلك يمر عبر القناة نفسها التي جاءت منها الرسالة". The L1 details are usable check questions ("هل يطلب منك التصرف خلال وقت قصير"). The L4 text gives the reason behind the rule ("يثبت أنك أنت صاحب الحساب").
  - Short of 4: the L5 worked example (finding 1). The passkeys line is counted in dimension 15 (finding 2), not here.
- 7 Realism of examples: 4 (provisional, because the rubric checks this dimension with the owner)
  - Small, honest details: L3 practice 1 "وأنت تنتظر شحنة فعلا هذا الأسبوع", L3 practice 3 "وأسلوب البريد لا يشبه أسلوبه", ت3 "وأمامك عرض تقديمي بعد ساعة", ت5 "ومديرك في اجتماع طويل".
  - Locally plausible situations: L8 practice 1 is a refund on social media from an account with a government logo, and ت2 is a telecom caller asking for an ID number.
  - For the owner: L2 practice 1 assumes the learner pays suppliers (`design.md` section 7 acknowledges this and L2 steps adds a line about payment procedure). L2 practice 2, gift cards for clients, is an imported pattern. Also see finding 11.
- 8 Creative distinctiveness (does the idea serve the goal): 4
  - The concept "التحقق الحقيقي والتحقق الشكلي" is aimed at the exact failure under pressure: a check that only looks careful. The wrong options are careful-looking half solutions, for example ت8 "أقرأ له الرمز بصوت منخفض" and ت5 "أبلغ أولا وأنتظر".
  - The card thread is a work tool (L8 notice "راجع هذه البطاقة قبل أن تتصرف").
  - The lesson-end rule notices could look like the banned "summary ending" habit. They are justified: the L1 notice explains that each lesson adds a rule, and L8 turns them into the tool.
  - The lint reports no same_opening or same_shape. How different the course is from the register is the lint's measure, not mine.
- 9 Experience quality: 3
  - Each lesson adds one rule, and the rules build toward the full card in L8.
  - Short of 4: the course ends on the assessment and does not return the learner to work (finding 9).
- 10 Learner engagement: 3
  - 16 practice questions and a checklist. Every lesson asks for at least one decision. L2, L3, L4, L6 and L7 open with a question before any explanation, and L1 asks one right after its notice. L1 practice 2 asks the learner to pick several signs.
  - Short of 4: L4's only decision is answered by the lesson title (finding 3).
- 15 No padding or repetition: 3
  - The deletion probe ties almost every element to an objective.
  - Exceptions: the L5 passkeys line (finding 2), and two unused levers in the L1 details (finding 10).
- 16 Language: 3
  - Arabic is mostly natural and colleague-to-colleague: second person, short lines, Saudi-natural wording ("في نهاية الدوام", "فهو الرقم الذي اتصل عليه").
  - English is often written for its reader rather than translated ("Why a scam feels real", "Pause before you act").
  - Short of 4: findings 4, 5 and 7.

No score is below 3, so no root causes are required.

Probes
- Probe 3 (deletion): I asked, for each element, which objective would suffer if it were removed.
  - Removable with no loss to any objective: the passkeys sentence in the L5 text (finding 2), and the "الندرة" and "الأحداث الجارية" items in the L1 details (finding 10).
  - Kept on purpose:
    - The rule notices at the end of each lesson, and the L8 card that repeats them. The card is the work tool, and removing it would hurt transfer to work.
    - The L1 practice notice, which states that practice does not count.
    - L2 steps line 3, which handles gap F4.
  - Everything else maps to one of س1 to س6.
- Probes 1 and 2 belong to pass A and were not run.

Findings
1. Improvement. Confidence high. L5 steps lines 1 and 2.
   What is wrong: the worked example is a numbered steps block, so step 1 reads as an instruction: "ابدأ من كلمة مرور ضعيفة مثل اسم ابنك" / "Start from a weak password such as the name of your child". Each line carries an instruction, a reason and an example at once. "اسم ابنك" assumes the reader has a son. The English "and three random words is a good method such as camel pencil cloud" is clumsy.
   What would satisfy the rubric: the weak-to-strong example reads as an example and not as a step to follow, with one idea per line (dimension 6).
2. Improvement. Confidence high. L5 text, last line: "وينصح المركز الوطني البريطاني للأمن السيبراني باستعمال مفاتيح المرور حيث تتاح".
   What is wrong: "مفاتيح المرور" (passkeys) is never explained and comes with no action. It is not in س4 or in any practice or scored question. Its second half repeats the line above it.
   What would satisfy the rubric: delete it, or explain in one line what a passkey is and what the employee does with one. Pack KM9 left passkeys to the main session (dimension 15).
3. Improvement. Confidence high. L4.
   What is wrong: the title "الرمز لا يعطى لأحد" / "A code is never handed over" states the answer to the lesson's only activity, L4 practice 1, which sits directly below it. No question applies the rule after the text.
   What would satisfy the rubric: the lesson's decision requires real thought, either because the title does not give the answer away or because a question applies the rule after the text (dimension 10).
4. Important. Confidence medium. Arabic words that read two ways without tashkeel. `writing.md` section 3 asks for these to be rewritten.
   What is wrong:
   - L5 text "فعله في كل حساب يتيحه وفي حسابات العمل كما تعده شركتك": "فعله" can read as فِعله, and "تعده" as تَعِده or تَعُدّه.
   - L6 text "وفعل التحديث التلقائي".
   - ت9 option "أفعله الآن".
   - L7 steps line 1 opens "غير فورا", which can first read as "not immediately".
   - ت1 option "أغير الكلمتين": the situation has one password used in two places, and "كلمة" alone reads as "word".
   - The L5 MFA line "التحقق متعدد العوامل ويسمى أيضا التحقق بخطوتين يطلب..." buries an aside with no line break and is hard to read aloud. The English line has the same problem.
   What would satisfy the rubric: each of these lines has only one possible reading (dimension 16, and ب5 for the owner).
5. Important. Confidence high. English literal translations and slips.
   What is wrong:
   - "written in good language", "Good language no longer shows", "Good language shows neither" (L1 practices 1 and 2).
   - "stop your account" and "will be stopped" (L1 practice 2).
   - "an address that looks like your manager" (L2 practice 2), which says the address looks like a person.
   - ت1 option "Change the password of the shop account only now", where "only now" reads as timing in a scored question.
   - "If you slip" (L7 rule notice and L8 card), an idiom that may not be clear to non-native readers.
   - "If I did not know I asked my manager today" (L7 checklist), where the tense is wrong.
   - The summary line "With codes and passwords", which is a fragment.
   - Goal line 6 "and critical ones especially and on a work device as your company manages it".
   What would satisfy the rubric: English written for an English reader at work (`writing.md` section 4; dimension 16, and ب5 for the owner).
6. (No sixth finding. The numbers continue from 7 for clarity.)
7. Improvement. Confidence medium. "الإرشادات تقول" / "the guidance says" appears 9 times in feedback.
   What is wrong: the learner is never told whose guidance this is. In L3 practice 2 option 3 and ت3 option 1 it is the whole reason. ت4 option 1 says "no caller will ask for your verification code" while a caller is asking for one.
   What would satisfy the rubric: plain wording that gives the reason, without an unnamed authority (dimension 16). Whether the feedback gives a real reason is pass A's dimension 12.
8. Improvement. Confidence medium. L5 MFA text "مثل رمز يصلك برسالة".
   What is wrong: it does not connect to L4. The learner is not shown that the code they must never hand over (L4) is what makes MFA work. Pack KM10 asks for this link.
   What would satisfy the rubric: L5 visibly uses L4 (dimension 5).
9. Improvement. Confidence medium. L9.
   What is wrong: after ت9 the last block is the sources list. The work tool (L8 card) and the question for the manager (L7 checklist, which is optional) both come before the assessment, so the course does not end in the work.
   What would satisfy the rubric: the course ends by pointing back to the card or the manager question (dimension 9, and the register's banned "summary ending" habit).
10. Improvement. Confidence low. L1 details "الندرة / Scarcity" and "الأحداث الجارية / Current events".
    What is wrong: no practice or scored situation uses them. They cost little because they open only on click.
    What would satisfy the rubric: either an element uses them or they are cut (dimension 15).
11. Improvement. Confidence low to medium. Owner or IT question under ب6. L5 steps "مثل جمل وقلم وغيمة" / "camel pencil cloud" and L5 practice 1.
    What is wrong: the course does not say not to reuse the published example. Arabic readers may type three Arabic words, while many work systems and sign-in screens expect Latin characters or a set keyboard layout.
    Not a gate failure. Owner question 1: is this how it works here?
12. Improvement. Confidence low. Owner question under ب6. ت5.
    What is wrong: ت5 marks "أبلغ أولا وأنتظر ما يطلبه المسؤولون قبل أي تغيير" as wrong. That matches brief س5 and the sources (S26, S21), but the company's approved procedure is unknown (gap F1).
    The owner should confirm that nothing in how the company works tells employees to wait for IT before changing a password (owner question 2).

Strengths to keep
1. The L2 notices "تحقق شكلي" and "تحقق حقيقي", with the reason "كل ذلك يمر عبر القناة نفسها". One plain idea that L3 practices 1 and 3, L4 practice 1, ت2, ت4 and ت7 all build on.
2. Careful-looking half solutions set in situations with small honest details: ت8 "أقرأ له الرمز بصوت منخفض لا يسمعه غيره", ت4 where the caller shows the bank's real number, ت5 "ومديرك في اجتماع طويل".
3. The card thread. Each lesson closes with its rule, the L1 notice says that each lesson adds one, and L8 turns the rules into a work tool with when to use it ("راجع هذه البطاقة قبل أن تتصرف في أي رسالة أو مكالمة...").
```
