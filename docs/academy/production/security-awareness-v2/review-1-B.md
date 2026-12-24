# Review 1, pass B: experience and language

- Course: `docs/academy/programs/security_awareness_v2.py` (Security Awareness, version 2, local draft)
- Pass: **B** (gate ب6; dimensions 5, 6, 7, 8, 9, 10, 15, 16; probe 3)
- What I read: `rubric.md`, `register.md`, `platform.md`, `security-awareness-v2/brief.md`, `security-awareness-v2/design.md`, `security-awareness-v2/lint-1.txt` and the course file. I did not get any examples of the owner's earlier decisions, so nothing here is calibrated against them.
- Date: 24 December 2026

## Decision for this pass

**Accept.** The rule that decides it is the accept rule in rubric section 6:
- The one gate in this pass, ب6, passes.
- No pass B dimension is at 1, and none is at 2.
- So neither revise trigger in this pass is met: "any dimension at 1" and "three or more non-critical dimensions at 2".

The critical dimensions (1, 3, 4 and 13) are not part of pass B. Dimensions 5 to 10, 15 and 16 are advisory until they are calibrated against the owner (section 6, rule 2).

The findings below are improvement notes. None of them is a condition of acceptance. Findings 1 to 4 are the ones worth fixing before the owner reads the preview. The decision for the whole course still depends on pass A and on the source verifier.

## Gates

| Gate | Result | Scope | Location and evidence |
|---|---|---|---|
| ب6 safety and privacy | **pass** | whole course | See below |

**No personal data and no confidential information.**
- Every person in the course is a role: "زميلك", "مديرك", "عميل معروف", "مورد تتعامل معه منذ سنوات".
- There are no names, phone numbers, internal addresses or named company systems.
- The only URLs are the public sources in the `sources` elements.

**No guidance that harms the employee or the company if they apply it.**
- Every correct answer is a cautious action that cannot cause a loss on its own:
  - L2: "أتصل بالمورد على رقمه المحفوظ عندنا"
  - L3: "أتابع الشحنة من موقع شركة التوصيل الرسمي"
  - L6: "أغير كلمة مرور الحساب فورا"
  - Q8: "أتصل بقسم الاحتيال في البنك على رقمه الذي أعرفه"
  - Q9: "أثبته اليوم في أول فرصة بعد العرض"
- Areas the company manages are handed back to the company, not invented:
  - L5 steps: "إن كانت شركتك تعتمد مدير كلمات مرور فاستعمله"
  - L5 text: "وفي حسابات العمل كما تعده شركتك"
  - L7 text: "وإن كانت شركتك تدير تحديثات جهاز العمل فلا تؤجل ما تطلبه منك"
  - L6 steps: "أبلغ الجهة المعنية في شركتك بالطريقة المعتمدة فيها"
- In two places the safe advice could be made safer for the company (findings 3 and 16). Neither is a gate failure, because following the text as written does no harm.

## Scores

None of these scores is below 3, so the root-cause rule (one cause counts once) does not come into play. The last column says what stops each one from being a 4.

| Dim | Score | Location and quoted evidence | What keeps it below 4 |
|---|---|---|---|
| 5 Sequencing | 3 | Each lesson uses the one before it. L3's correct answer "أتابع الشحنة من موقع شركة التوصيل الرسمي" applies L2's rule "تحقق من قناة تعرفها أنت". L4's correct answer "أنهي المكالمة وأسأل الدعم التقني من رقمه المعروف" uses L2's steps line 3. L6 "غير فورا كلمة مرور أي حساب تأثر" builds on L5 and L3. The L8 review mixes a refund link (L1 to L3), a call asking for customer data (L2 and L4) and updates (L7). | Findings 8 and 9 |
| 6 Explanation | 3 | One clear idea per part, with the example built in. L2 notices: "تحقق شكلي … كل ذلك يمر عبر القناة نفسها التي جاءت منها الرسالة" against "تحقق حقيقي … رقم محفوظ عندك أو الموقع الرسمي للجهة". L4 gives the reason, not only the rule: "رمز التحقق الذي يصلك يثبت أنك أنت صاحب الحساب / فمن يأخذه منك يستطيع أن يدخل باسمك". | Findings 4 and 5 |
| 7 Realism of examples | 3 | Small, honest details make the decisions hard. L3: "وأنت تنتظر شحنة فعلا هذا الأسبوع". L3: "وأسلوب البريد لا يشبه أسلوبه". Q2: "يقول إن هاتفه تعطل وإن هذا رقمه المؤقت". Q9: "وأمامك عرض تقديمي بعد ساعة". L2: "ويقول إنه في اجتماع ولا يستطيع الرد على الهاتف". | Finding 15: whether these fit the company is unconfirmed. It is the owner's question 1 in section 7. |
| 8 Creative distinctiveness | 4 | The concept was chosen for this exact performance. The brief names the knowledge gap: "الفرق بين التحقق الحقيقي والتحقق الشكلي". The core wrong options are false checks rather than reckless choices: L2 "أتصل بالرقم المكتوب في آخر البريد" and "أرد على البريد وأطلب تأكيدا مكتوبا", L4 "أطلب منه أن يذكر رقمي الوظيفي", Q1 "أطلب منه في البريد صورة من خطاب البنك". Banned habits are avoided: no lesson opens with an explanation paragraph. The summary card is justified in design.md §1 as a work tool. How the card is carried out is scored in dimension 9 (finding 2, same cause). Difference from the register is the lint's job, and lint-1.txt has no same_opening or same_shape warning. | Not lowered. Finding 14 notes that design.md does not match the file. |
| 9 Experience | 3 | The parts build toward the performance: recognise, then verify, then do not engage, then codes, then accounts, then the first minutes. Each lesson closes on one card rule. L6's checklist sends the employee back to work with a manager question: "إن لم أكن أعرف سألت مديري اليوم". Practical, with no story, and fittingly so. | Findings 2 and 8 |
| 10 Learner engagement | 3 | Every lesson asks for at least one decision. Six lessons open with a question before the explanation, which L1 announces: "بعضها يأتي قبل الشرح لتفكر في الموقف أولا". L1 asks the learner to pick out the signs (multiple). L5 asks for a judgement on a colleague: "ويقول إنه لا يحتاج التحقق متعدد العوامل". | Finding 10. Also L7's only practice can be answered by general caution ("أثبت منها ما يضيف ميزات جديدة فقط"), and L5's "why" item is recall (finding 11). The main cause of both is interaction quality, which is pass A, dimension 11. |
| 15 No filler | 3 | Almost every element serves an objective (see probe 3). Some text repeats on purpose and is useful. L4's text repeats the feedback on option 1, but learners who chose the right option never see that feedback, because the platform shows only the feedback of the chosen option. | Findings 11, 12 and 13 |
| 16 Language | 3 | The Arabic is plain and sounds like a colleague talking: "أي الرسالتين أحق بأن تتوقف عندها", "الضغط والاستعجال سبب للتوقف لا للسرعة", "حساب لا تفتحه كلمة مرور وحدها". The English is adapted rather than translated: "Why a scam feels real", "You really are expecting a parcel this week", "the email does not sound like them". | Findings 1, 6 and 7 |

## Probes

**Probe 3 (deletion).** I asked of every element: if this were deleted, which objective would suffer?

- **Keep, each serves an objective:**
  - All 14 practice items except the L5 "why" item.
  - All 9 assessment items.
  - The L1 opening notice. It supports the question-before-explanation design and the design.md §5 commitment.
  - The L2 contrast notices (س1), the L3 steps (س2), the L4 text (س3), the L5 MFA text (س4), the L6 steps and checklist (س5) and the L7 text (س6).
  - The rule notices, which carry the card thread.
  - The assessment introduction, which says "للنجاح في الدورة".
- **Could go without harm to any objective:**
  - L2 steps lines 1, 2 and 5 repeat the two notices directly above and rule one (finding 12).
  - L5's practice "لماذا تبدأ بكلمة مرور البريد" tests a point that is not part of س4, and its answer is step 4 just above (finding 11).
  - L1's details items "الندرة", "الأحداث الجارية" and "العاطفة" are never used by any activity. They cost little because they stay folded (finding 13).
- **Repeats, but has a job:** the L8 card repeats the seven rule notices word for word. Deleting it would remove the one thing the employee is meant to carry back to work, so it stays, but it needs framing (finding 2).

Nothing found is a padding paragraph. What could be cut is a few lines.

## Findings

Severity is blocking, important or improvement. None is blocking.

1. **Important, confidence high. Dimension 16.**
   - *Problem:* the punctuation ban removes the English possessive, and the result reads as errors to an English reader. Places:
     - L1 practice 1 situation: "reminding you of tomorrow meeting"
     - L2 practice 1 situation: "asks for this month payment"
     - L5 steps: "such as your child name and birth year"
     - L8 practice 2: "Confirm my manager approval myself" and "Your manager name may be known"
     - Q2 situation: "with your manager picture"
     - Q2 option: "because the picture is my manager"
   - *What would satisfy the rubric:* rephrase without the possessive, for example "the meeting tomorrow", "the payment for this month", "the name of your child", "a picture of your manager".
2. **Important, confidence medium. Dimension 9 (dimension 8: same cause).**
   - *Problem:* L8 "البطاقة كاملة" shows the seven rules as a plain steps list. Nothing says when to use it or how to keep it, and the course then ends on the assessment. Read as written, it is the banned habit "خاتمة تلخص ما قيل". design.md justifies the card only as a work tool ("أداة عمل"). Also, L1's "القاعدة الأولى في بطاقة توقف وتحقق" names a card the learner has never been told about.
   - *What would satisfy the rubric:* one line in L8 that says when to run through the card (before acting on any message or call that asks for money, a code, a password, data or urgent action) and how to keep it at hand. Plus one line at the first rule saying that each lesson adds a rule to it.
3. **Important, confidence medium. Toward ب6 and ب2 (not a failure).**
   - *Problem:* L3 steps say "أبلغ عنها من خيار الإبلاغ … / احذف الرسالة بعد الإبلاغ", and Q3's correct answer says the same. The course never adds that work email also goes the way the company approves. Only L6 does that, through its checklist. If someone deletes a targeted message at work after pressing a spam button, the person responsible may never hear of it.
   - *What would satisfy the rubric:* add "and in work email also the way your company approves" to L3 step 2, or point to L6's checklist. Do not invent the channel (gap ف1).
4. **Important, confidence high. Dimension 6.**
   - *Problem:* L5's MFA text, "يطلب طريقة ثانية لإثبات أنك صاحب الحساب", gives no concrete example of a second way, such as a code sent to the phone or an approval in an app. It also never says the same thing is often called two-step verification, and that is the term Q7 uses: "يتيح نظام جديد في العمل التحقق بخطوتين". A non-technical employee may not connect the two.
   - *What would satisfy the rubric:* one example and one line naming the other common names.
5. **Improvement, confidence high. Dimension 6.**
   - *Problem:* design.md says L5 opens with a worked example "من كلمة مرور ضعيفة إلى ثلاث كلمات عشوائية". The file gives instructions but never shows three random words.
   - *What would satisfy the rubric:* one concrete example of three random words (plain words, so the no-punctuation rule still holds).
6. **Improvement, confidence high. Dimension 16.**
   - *Problem:* L2 steps line 3 reads "في المكالمة المريبة أنه المكالمة". Without tashkeel, "أنه" reads as "أنّه" ("that he"), and the reader stumbles.
   - *What would satisfy the rubric:* "اقطع المكالمة" or "أغلق الخط".
7. **Improvement, confidence medium. Dimension 16. Other awkward lines:**
   - EN L6 steps: "Tell the people your company names in the way it approves". "names" reads as a noun. Something like "Report it inside your company the way your company approves" would work.
   - Q9 correct-option feedback: "الحرج أولى بالتثبيت السريع وأقرب فرصة هي أقرب وقت ممكن" / "the first chance is as soon as you can". It is circular.
   - EN summary line 2: "messages and calls and codes and passwords and in the first minutes", a long chain of "and". Splitting it into lines would read better within the ban.
8. **Improvement, confidence high. Dimensions 5 and 9.**
   - *Problem:* L7 "التحديثات" sits under the module "إذا حدث شيء" / "If something happens". Updates are prevention, not response, so the module title misleads.
   - *What would satisfy the rubric:* move L7 into module 2 or retitle module 3.
9. **Improvement, confidence medium. Dimension 5.**
   - *Problem:* the L8 review mixes س1, س2 and س6, but has nothing from س4 or س5. design.md §3 nonetheless lists "والمراجعة" as practice for س5.
   - *What would satisfy the rubric:* one review item on accounts or the first minutes, or correct the matrix. Pass A should check the matrix.
10. **Improvement, confidence medium. Dimension 10.**
    - *Problem:* L1's opening question sets a meeting reminder that "ولا تطلب شيئا" against a fee-by-link message. That is not the ambiguous situation design.md promises ("الموقف الغامض أولًا"), and it takes almost no thought.
    - *What would satisfy the rubric:* make the colleague message plausible as a scam too, for example an unexpected shared file.
11. **Improvement, confidence medium. Dimension 15 (pass A, dimension 11, for the recall aspect).**
    - *Problem:* in L5's "لماذا تبدأ بكلمة مرور البريد", the answer is step 4 just above it. Its own feedback, "ليست السبب المذكور", points back to the text. Starting with email is not part of س4.
    - *What would satisfy the rubric:* replace it with an item that applies س4, such as a decision about reusing a password, or cut it.
12. **Improvement, confidence high. Dimension 15.**
    - *Problem:* L2 steps lines 1 ("لا تستخدم الأرقام أو العناوين أو الروابط الموجودة في الرسالة نفسها"), 2 and 5 repeat the two notices above them and rule one.
    - *What would satisfy the rubric:* keep lines 3 and 4, which add new actions (hang up; the contact details on a card or statement), and cut the rest.
13. **Improvement, confidence low. Dimension 15.**
    - *Problem:* L1's details items "الندرة", "الأحداث الجارية" and "العاطفة" never appear in an activity.
    - *What would satisfy the rubric:* use one of them in a practice situation, or leave them. They cost little because they stay folded.
14. **Improvement, confidence medium. Note on dimension 8 (documentation).**
    - *Problem:* design.md §2 says seven lessons begin with a question and that L5 begins with a worked example. In the file, six lessons begin with a question (L1, L2, L3, L4, L6, L7). L1 actually opens with a notice, and L5 opens with instruction steps.
    - *What would satisfy the rubric:* correct design.md or the file so the stated design matches what was built.
15. **Improvement, confidence medium. Dimension 7, toward ب2.**
    - *Problem:* several situations assume company structures that may not exist:
      - "زميل من فرع آخر" (L8 practice 2)
      - "قسم التقنية" as the known channel (Q5's correct answer)
      - "الدعم التقني في شركتك" (L4)
      - "الشركة التي تصون أجهزتكم" (Q5)
      - "نظام الرواتب" (L1 practice 2)
      - customer refunds (Q1)

      Q5's correct answer only works if there is an IT department to call.
    - *What would satisfy the rubric:* the owner confirms these, or they become neutral ("the person your company names for devices").
16. **Improvement, confidence medium. Toward ب6 and ب2 (gap ف4).**
    - *Problem:* L2 and Q1 teach checking a bank-detail change through a known number, which is safe. But unlike the other gaps, no line points payment changes to the company's approved procedure, and there is no manager question, even though the brief asks for one ("تعطي الموظف سؤالا يطرحه على مديره").
    - *What would satisfy the rubric:* one line in L2 saying "and in payments follow the procedure your company approves, and ask your manager if you do not know it".

## Strengths to keep

1. **L2's two contrast notices, "تحقق شكلي" against "تحقق حقيقي".** Wrong options built from false checks run through the whole course (L2, L4, Q1, Q2, Q4). This is the centre of the course and goes straight at the gap the brief names.
2. **L6's checklist "اعرف قبل أن تحتاج".** It turns an unknown internal channel (gap ف1) into something the employee does tomorrow ("إن لم أكن أعرف سألت مديري اليوم") without inventing a procedure.
3. **Situations with one small detail that makes the cautious answer costly:** L3 "وأنت تنتظر شحنة فعلا هذا الأسبوع", L3 "وأسلوب البريد لا يشبه أسلوبه" and Q9 "وأمامك عرض تقديمي بعد ساعة".

## Things I noticed that belong to other checks (not decided here)

- **ب1 (source verifier):** these claims need checking against their sources:
  - L1: "والأخطاء الإملائية لم تعد علامة يعتمد عليها لأن الرسائل الاحتيالية أصبحت أكثر إتقانا", which is a causal claim.
  - L3: "ولا حتى رابط إلغاء الاشتراك".
  - L6 feedback: "هو ما توصي به الإرشادات".
  - L2 step 4 about the contact details on cards and statements.
  - Q8's explanation: "من أول الخطوات".
  - Feedback lines that cite "الإرشادات" without saying which guidance.
- **ب2:** finding 15 (Q5 assumes an IT department exists) and finding 16 (gap ف4 has no manager question).
- **ب5 (lint):** lint-1.txt has notes only. Finding 1 bears on "each language written for its reader". The lint shows 10 six-word English phrases shared with `workplace_devices`, all in the updates content. The lint, not me, decides whether that matters.
- **Pass A:**
  - The assessment follows lesson order (Q1 and Q2 test س1, Q3 س2, Q4 and Q5 س3, Q6 and Q7 س4, Q8 س5, Q9 س6), so each question's position hints at which rule applies.
  - Q5 (an unknown technician at the desk asks you to unlock the computer) is not design.md's ت5 ("الدعم التقني وبرنامج التحكم عن بعد"), and it involves no code or password. Pass A should check whether س3 really has two scored items.
  - L5's "why" item is recall (finding 11), and L7's only practice can be answered by general caution.
