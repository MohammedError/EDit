Review 2, pass A: Security Awareness v2 (alignment and assessment)

Read (root C:\Projects\EDit-content-engine): .claude/agents/course-reviewer.md, docs/academy/production/rubric.md, docs/academy/production/register.md, .claude/skills/course-production/references/platform.md, docs/academy/programs/security_awareness_v2.py, docs/academy/production/security-awareness-v2/brief.md, design.md, sources.md, lint-2.txt. I did not open review-1-A.md, review-1-B.md, any .env* file, build/*access* or campaign/.

Calibration: there are no examples of the owner's earlier decisions, so none were used. These scores have not been checked against the owner's judgement (rubric section 8).

Naming: L1 to L9 are the lessons in course order. ت1 to ت9 are the scored questions in file order (L9, lines 436 to 552). This order matches the ت numbering in design.md section 3. Answer position was not judged, because the build reorders options.

---

**Pass:** A

**Decision for this pass:** revise. Rubric section 6 says a gate that fails at specific locations means revise. Here ب4 fails at one question, ت8. The other two gates pass and no critical dimension in this pass is below 3. The fix stays in place and does not change the concept. design.md section 8 records that review 1 also decided revise, so this is the second revise cycle. Rubric section 6 allows two cycles, after which the course goes back to the brief or the concept.

**Gates**

- **ب3 objectives: pass.**
  - The goal field (lines 54 to 65) names all six behaviours from the brief as actions with conditions, for example "عبر قناة تعرفها أنت لا ببيانات الرسالة" and "فورا ثم تبلغ بالطريقة المعتمدة في شركتك".
  - Every objective has at least one exercise and at least one scored question that requires the act:
    - س1: L1 has two practice items, L2 has two, and it is scored in ت2 and ت7.
    - س2: L3 has three practice items, including P2 "أبلغ عنها من خيار الإبلاغ ثم أحذفها", and it is scored in ت6.
    - س3: L4 has one practice item and it is scored in ت4 and ت8.
    - س4: L5 has two practice items and it is scored in ت1 and ت9.
    - س5: L7 has one practice item plus one in the L8 review, and it is scored in ت5.
    - س6: L6 has one practice item plus one in the L8 review, and it is scored in ت3.
  - No scored question measures anything outside the objectives.
  - There are 16 practice items, six of them before the explanation, as design section 5 says.
  - Two small gaps are recorded as findings 5 and 6.
- **ب4 assessment integrity: fail, local (ت8 only).**
  - These parts hold:
    - Every scored question has `attempts=1`, so the explanation shown after an answer cannot help a retry.
    - L9 says "تحتاج إلى سبع إجابات صحيحة للنجاح في الدورة". That is correct: 7 of 9 gives 77, and 6 of 9 gives 66, against a pass mark of 75.
    - design.md section 4 justifies the pass mark in writing.
    - The lint puts the chance of passing by random guessing at 1 percent and raises no length_cue, reason_cue or answer_repeated warning.
    - Every scored prompt is "ماذا تفعل".
    - For almost every wrong option I can name who would choose it and why.
  - The failure is ت8 (lines 532 to 543). Both wrong options hand over the code: "أقرأ له الرمز بصوت منخفض" and "أرسل له صورة الرسالة". The right option is the only refusal: "لا أعطيه الرمز". General caution plus that odd-one-out shape is enough to answer it, so under probe 1 it counts as exposed (finding 1).
- **ب7 training is the answer: pass.**
  - The brief's section "لماذا لا تحدث اليوم" separates three causes: knowledge, pressure and environment.
  - Its section "ما ليس تدريبًا" lists four items that stay outside the course.
  - The course sends those items to the company and the manager instead of inventing them:
    - L2 step (line 153): "اتبع الإجراء الذي تعتمده شركتك وإن لم تعرفه فاسأل مديرك"
    - L5 step (line 261): password manager "إن كانت شركتك تعتمد"
    - L6 (line 314): "إن كانت شركتك تدير تحديثات جهاز العمل"
    - L7 checklist (line 351): "إن لم أكن أعرف سألت مديري اليوم"

**Scores**

- **3, relevance to employee need: 4.** Every lesson starts from a situation from the needs analysis in the brief, for example:
  - L3 P1: "رسالة نصية تقول إن شحنة لك متوقفة"
  - L2 P2: "يطلب شراء بطاقات هدايا"
  - ت7: "نموذجا لتحديث بيانات الرواتب"

  The lessons follow design section 2 exactly. Two practice situations assume a job role that not every employee has (finding 8). They do not lower the score, because each lesson also covers a situation every employee meets.
- **4, clarity of objectives: 4.** The goal field (lines 54 to 59) uses observable actions with conditions: "تتحقق ... عبر قناة تعرفها أنت", "ألا تضغط ... بل تبلغ عنها وتحذفها", "تثبت التحديثات الأمنية في أقرب وقت والحرجة منها خاصة". Two small weaknesses are in finding 6: the س3 condition is narrower than in the amended brief, and the س5 clause "أن تعرف تلك الطريقة" uses "know".
- **11, quality of interactions: 4.**
  - Practice items in L2, L3, L4, L6 and L7 come before the explanation and ask the learner to apply the idea to a case first.
  - The L8 review mixes topics.
  - All nine scored situations are new.
  - Two practice items repeat the text just above them (finding 7). They are practice only.
- **12, quality of feedback: 4.**
  - Every option gives a reason, and many point at the cue in the situation:
    - ت2 B: "فهو الرقم الذي اتصل عليه"
    - ت7 A: "إعلان المدير عن نموذج لا يثبت أن هذا البريد منه"
  - The explanations name the signs, for example ت2 "علامتان في هذه المكالمة".
  - One wrong option, ت4 A, does not name the cue its trap was built on (finding 3).
- **13, assessment strength: 3.**
  - Strengths:
    - Nine new situations, single attempt, 1 percent chance of passing by random guessing (lint-2).
    - Several strong cautious-looking half-solutions: ت5 A "أبلغ أولا وأنتظر ما يطلبه المسؤولون", ت2 B "أطلب منه أن يذكر رقم خطي", ت3 A "أنتظر يومين".
  - Weaknesses, all local:
    - ت8 is exposed (finding 1).
    - ت7's situation contains the decisive cue (finding 2).
    - ت4 has only one tempting distractor (finding 3).
    - ت9 repeats a practice misconception (finding 4).
- **14, applicability at work: 4.** The course gives the learner a work tool and a first step:
  - L8 card notice: "انسخها واحتفظ بها حيث تراها في عملك"
  - L7 checklist: "إن لم أكن أعرف سألت مديري اليوم"
  - L2 step on payment requests: "فاسأل مديرك"

No score is below 3, so no root cause is needed.

**Probes**

- **Probe 1, the guessing employee.** I answered the nine questions as a smart person who had not studied. Caveat: I had read the lessons first, so this run may overstate how far general caution gets you. Confidence is medium.
  - ت8: exposed. Both wrong options hand over the code.
  - ت4: weak. "أقرأ له الرمز الذي وصلني الآن" is plain compliance. For an audience that sees bank warnings not to share codes, general caution decides between the other two.
  - ت7: weak. The situation says "من عنوان يشبه عنوان المالية", which is a sign taught in L1, so the planned expected-form trap does not decide the item.
  - ت9: weak. "Turn on the offered protection" is what general caution says, and one wrong option repeats L5.
  - ت1: protected by real half-solutions ("حساب المتجر وحده", "أراقب ... وأغيرها إن ظهر"). The situation itself points at the reused password, so the most thorough option stands out.
  - ت3: protected, but the three options differ only in timing and the right one is the soonest.
  - ت2 and ت6: protected by false checks that look careful.
  - ت5: the strongest item. "Report first and wait" is a respectable error.
  - The 1 percent figure covers random guessing only. With two misses allowed, the cluster of weak items (ت4, ت7, ت8, ت9) means a cautious non-studier has a realistic route to seven.
- **Probe 2, transfer.** For each objective I wrote a new work situation the course does not mention.
  - س1: a WhatsApp message with the CEO's photo asks for an urgent list of staff phone numbers. Prepared, by rule 2, the L1 signs, L2 P2, ت2 and ت7.
  - س2: a "file shared with you" notice from an unknown sender. Prepared, by rule 3 and the L3 steps.
  - س3: a known colleague messages asking for your password to a shared system before a deadline. Only partly prepared. L4 says "والأمر نفسه في كلمة المرور", but no exercise or scored item covers passwords (finding 5).
  - س4: reusing the work password on a new personal account "because it is strong". Prepared, by L5 P1 option C and ت1.
  - س5: having read card details to a fake bank caller. Prepared, by the L7 step "تواصل مع بنكك فورا" and the L8 review. But for "I opened an attachment and a strange window appeared, no password typed", only the report step carries over (finding 9).
  - س6: an operating-system update pending for a week on a phone used for work email. Prepared, by L6 and ت3.
  - Assessment against practice: ت9 repeats the L5 P2 trap and its feedback word for word. ت7 partly repeats L2 P2: a lookalike sender, check on a known number, and a "reply by email" distractor. The rest are new in both situation and trap.

**Findings**

1. **Blocking. Confidence medium. L9, ت8 (lines 532 to 543).**
   - What is wrong:
     - Both wrong options are the same act, giving the code. One reads it quietly, the other sends a picture.
     - The caution in A, not being overheard, is cosmetic. B does not look cautious and is not a separate error.
     - The right option is the only refusal, so general caution plus the odd-one-out shape answers it. Probe 1 says that counts as exposed, which fails ب4 here.
     - ت4's explanation is shown on the same page before ت8 and points at ت8's twist. Line 479 in English: "even when the call seems to come from someone you know".
   - What would satisfy the rubric: each wrong option is a distinct real error an employee could make with a colleague's code, at least one looks cautious and still breaks rule 4, and the right option is no longer the only refusal. No earlier explanation on the L9 page should give away ت8's twist.
2. **Important. Confidence medium. L9, ت7 (lines 515 to 531).**
   - What is wrong:
     - The Arabic situation says the address "يشبه عنوان المالية", a lookalike, and the explanation confirms it as a sign. A non-studier rejects the email on that cue, so the item does not test the expected-form trap that design section 3 says it tests.
     - The English "from an address that looks like finance" can be read as "appears to be from finance". So the item is harder in English than in Arabic.
   - What would satisfy the rubric: both languages say the same thing, and the item is decided by the rule to check any request for financial details through a known channel, not by spotting a lookalike address. The explanation should match the new situation.
3. **Improvement. Confidence medium. L9, ت4 (lines 472 to 483).**
   - What is wrong: "أقرأ له الرمز الذي وصلني الآن" is not a cautious-looking half-solution. Its feedback says "the guidance says no caller will ask" but does not name the cue the trap was built on: a familiar number on screen is still a call you did not start.
   - What would satisfy the rubric: a second cautious-looking half-solution tied to that trap, and feedback that names the cue.
4. **Improvement. Confidence medium. L9, ت9 (lines 544 to 552) against L5 P2 (lines 285 to 295).**
   - What is wrong:
     - Option C "أكتفي بكلمة مرور طويلة لم أستخدمها في مكان آخر" is the misconception already practised in L5.
     - Its feedback, "التخمين ليس الطريق الوحيد ...", is word for word the feedback of L5 P2 option B.
     - ت9's explanation is word for word L5 P2's right-option feedback.
     - This contradicts design section 3: "كل موقف محسوب يختلف عن مواقف التمارين في سطحه وفي فخه".
   - What would satisfy the rubric: a real error not practised in L5, with feedback and explanation in new wording.
5. **Improvement. Confidence medium. س3 coverage (L4, ت4, ت8).**
   - What is wrong: the objective covers codes and passwords, but the one exercise and both scored items are about codes. Passwords appear only in L4's text, "والأمر نفسه في كلمة المرور", and in rule 4.
   - What would satisfy the rubric: an exercise or scored item, or at least a distractor, that requires refusing a request for a password.
6. **Improvement. Confidence low. Goal field, line 56.**
   - What is wrong: the line says "مهما كانت الجهة التي يدعيها". The brief's amended س3 condition is "بمكالمة أو رسالة أو وجهًا لوجه، ولو كان زميلًا يعرفه", and ت8 measures exactly that case. "لأحد" covers it logically, so this is not a gate failure. But design.md says the goal field states every condition.
   - What would satisfy the rubric: the goal field carries the amended condition.
7. **Improvement. Confidence low. L3 P2 (lines 200 to 210) and L5 P1 (lines 267 to 274).**
   - What is wrong:
     - L3 P2's right option repeats the steps just above it: "أبلغ عنها من خيار الإبلاغ ثم أحذفها".
     - L5 P1's first option reuses the worked example's "اسم ابني".
     - Both are closer to recall than to applying the rule to a new case.
   - What would satisfy the rubric: practice situations that need the rule applied rather than the text matched. Practice only, so optional.
8. **Improvement. Confidence low. L2 P1 (lines 133 to 138) and L8 P2 (lines 401 to 404).**
   - What is wrong: a supplier's bank-account change and a customer data file assume roles that not everyone in an all-staff audience has. L2 already hedges this with its step on payment procedure.
   - What would satisfy the rubric: situations every employee meets, or the existing hedge. Optional.
9. **Improvement, an observation for the brief owner. Confidence low. Probe 2, س5.**
   - What is wrong: the brief's goal includes opening harmful content, but س5 and L7 cover only the password case. Someone who opened a harmful file without typing a password gets only the report step.
   - What would satisfy the rubric: this is a scope decision for the brief. Nothing needs to change in the course now. Any advice added later would need a source.

**Strengths to keep**

1. The assessment design: nine new situations, one attempt each, seven to pass. The reasons are in design.md section 4, L9 states "سبع إجابات صحيحة للنجاح في الدورة", and the lint puts random-guess passing at 1 percent.
2. Distractors that are false checks with feedback pointing at the cue. In ت2, option B "أطلب منه أن يذكر رقم خطي أولا" has the feedback "فهو الرقم الذي اتصل عليه". In ت5, option A "أبلغ أولا وأنتظر" is a respectable-looking error.
3. Company gaps sent to the manager instead of invented, plus a work tool: the L7 checklist ("سألت مديري اليوم"), the L2 payment step, and the L8 card ("انسخها واحتفظ بها حيث تراها في عملك").

**What I saw for gates outside this pass (not decided here)**

- **ب5:** lint-2 reports 0 errors and 0 warnings. Its notes show 114 Arabic and 174 English six-word phrases shared with version 1, which is expected for a new version of the same course.
- **ب1:** the claims table in sources.md section 4 has no rows yet, so no claim in the course has been checked against a source. Things the source checker may want to look at:
  - L5 gives examples of a second check (a code by text, an authenticator app, a fingerprint). These are not among the source quotes for that topic (KM10).
  - L2's step says the contact details are "often" on a card or statement. The source (S17) says "the number you find on your statement".
- **ب2:** I saw no invented company procedure. Reporting, approved tools, updates, payment checks and how IT contacts staff are all left to "the way your company approves" or to a question for the manager.
