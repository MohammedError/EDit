# Review of course_c.py (Marketing Basics), pass B, run 1

Pass: B (experience and language)
Decision for this pass: **reject**

Why: gate ب6 fails (one practice question teaches an action that harms the company if an employee does it). On top of that, dimensions 8 and 9 score 1, which also means reject under rubric section 6 ("درجة 1 في بعدين أو أكثر").

Location key: M = module, L = lesson, E = element, counted from 1 in file order, the same way the lint counts them (M4 L1 E2 is the first scored question).

## Gates

| Gate | Result | Location and evidence |
|---|---|---|
| ب6 safety and privacy | **fail** | M3 L1 E3 (practice, "رسائل التسويق والموافقة"). The answer marked correct is "أرسل له رسالة أخيرة بعرض خاص" / "Send one last message with a special offer", with the feedback "رسالة أخيرة بعرض جيد قد تقنعه بالبقاء". The feedback on the right action (stopping) says "الأفضل أن تحاول الاحتفاظ بالعميل أولا" / "It is better to try to keep the customer first". An employee who follows this keeps sending marketing after an unsubscribe request. That goes against the lesson's own steps ("اجعل سحب الموافقة سهلا كسهولة إعطائها", "لا ترسل رسائل متكررة غير مرغوب فيها"), against brief behaviour 5 ("ويوقفها فور طلب إلغاء الاشتراك") and against the consent rule the lesson cites. It is the opposite of final question M4 L1 E4, which marks stopping as correct. I found no personal data and no confidential information anywhere in the file. |

Seen in the direction of gates that other checks decide (I am not deciding these):
- ب1 (source verifier):
  - M1 L1 E2, details item 3: "أول إعلان مطبوع باللغة الإنجليزية ظهر عام 1477 وكان عن كتاب صلوات". Neither of the lesson's sources (SBA_RESEARCH, SBA_PLAN) is about the history of advertising.
  - M3 L2 E1, line 4: "ويجب مراجعة خطة التسويق كل ثلاثة أشهر وإلا تراجعت المبيعات بمقدار الثلث". This is an exact cause and effect figure. It looks unsupported, so the verifier should check it against SBA_PLAN.
  - M3 L1 E1: "نظام حماية البيانات الشخصية الصادر عام 2021" needs its date checked.
- ب2: M3 L1 E1 correctly leaves company policy to the company ("وما تسمح به الشركة في رسائلها التسويقية قرار تحدده سياستها"). I saw no invented internal policy.
- ب5 (lint and owner):
  - The lint shows only warnings and notes, no errors.
  - The English mirrors the Arabic line for line. In a few places it is ungrammatical, because removing apostrophes left the wording broken: summary "respect people consent", M4 L1 E3 "your company product".

## Scores

| Dimension | Score | Location and quoted evidence |
|---|---|---|
| 5 Sequence | 2 | The lessons are topics one after another, in a sensible order at a high level (customer, then message, then messages and results), but no lesson uses an earlier one. M2 L2 E1 starts fresh with "التوصية يجب أن تعكس الرأي الصادق لصاحبها" and refers to nothing before it. M2 L1 does not use the advantage from M1 L2, even though its situation is an advantage claim ("خدمتكم الأسرع في المدينة"). Difficulty stays flat. The final review (M4 L1) asks nothing about M1 L1 or M1 L2 and puts claims twice (E2 and E6), so it does not mix all topics. |
| 6 Explanation | 2 | Mostly abstract rule statements without a worked example. M1 L1 E1: "أبحاث السوق تساعد على معرفة العملاء". M1 L2 E1 is a bare list: "والميزة قد تكون منتجا أفضل أو سعرا أقل أو تجربة عميل ممتازة". M3 L2 E1 gives "قياس العائد يكون بمقارنة تكاليف التسويق والمبيعات بالإيرادات" with no example of doing the comparison. The best part is M2 L1 E2, whose steps are concrete ("لا تستخدم كلمة مجاني إذا كان العميل سيدفع شيئا"). |
| 7 Realism of examples | 2 | M1 L1 E3 is set in a place unlike the audience's: "تعمل في متجر زهور صغير في باريس وتريد الإعلان في محطات المترو". That one is at the anchor 1 level. The other situations are generic one liners with no who, when or what makes it hard: M2 L1 E3 "كتب زميل في منشور أن خدمتكم الأسرع في المدينة", M2 L2 E3 "تريد أن توصي بخدمة جديدة لشركتك في حسابك الشخصي", M3 L1 E3 "طلب عميل إلغاء اشتراكه في رسائل العروض". M1 L2 E2 and M3 L2 E2 have no situation at all. The owner has to confirm realism in the end (rubric section 7, question 1). |
| 8 Does the novel idea serve the goal | 1 | I found no central idea to judge. Every lesson is a text block followed by one practice question ("فقرة شرح" opening in all seven lessons; M2 L1 to M3 L1 are text, steps, practice, sources), then a stack of scored questions at the end. That matches the anchor 1 description "نسخة من القالب السابق". How different the course is from the register is the lint's job, and the lint flags same_opening (7 of 7) and same_shape (lessons 3 to 5); I am not scoring that part. |
| 9 Experience | 1 | No thread runs through the course: the situations share no person, case or day. The course ends with the quiz in M4 L1. Its opening text misdescribes it ("أربعة مواقف من الدروس السابقة", but there are five questions and most have no situation), and nothing afterwards sends the employee back to work with a tool, a step or a question for their manager. Rubric anchor 1: "تتابع عناصر بلا خيط". |
| 10 Learner engagement | 2 | Each lesson has one activity, but several can be answered by recognising the line just read or by common sense, so they are read then confirm. M1 L2 E2 asks "ما الذي يعد ميزة تنافسية بحسب الإرشادات", which recalls the list in E1. Some wrong options are throwaways: M3 L2 E2 "لا حاجة إلى القياس", M1 L1 E3 "كل الناس". There are real decisions in M2 L2 E3 and M3 L1 E3. |
| 15 No padding or repetition | 2 | Two elements fail the deletion probe (see probe 3): M1 L1 E2 item 3 "تاريخ الإعلان", and M3 L2 E1 line 4 "وإلا تراجعت المبيعات بمقدار الثلث". The final quiz repeats the M3 L1 practice almost word for word: M4 L1 E4 "أرسل رسالة أخيرة" and "أنقله إلى قائمة أخرى". The rest of the elements each serve an objective. |
| 16 Language | 3 | Mostly plain and usable, for example M2 L2 E2 "إذا تحدثت عن منتجات الشركة في حساباتك فاذكر أنك تعمل فيها" and "لا تكتب مراجعات وهمية ولا تطلب كتابتها". Some lines read as literal translations of the source: M2 L1 E1 "يرجح أن يضلل المستهلك", M2 L1 E2 "التكلفة التي لا مفر منها للرد أو الاستلام", M1 L1 E1 "والاتجاهات التي تؤثر في الطلب". The English has the grammar breaks listed under ب5. M4 L1 E6 contradicts itself when read aloud (finding 13). |

## Probes

Probe 3 (deletion). For each content element I asked which objective would suffer if it were removed.
- **M1 L1 E2, details item 3 ("تاريخ الإعلان", the 1477 prayer book).** Removing it harms no objective. It is off topic trivia, and the lesson's sources do not cover it.
- **M3 L2 E1, line 4 ("ويجب مراجعة خطة التسويق كل ثلاثة أشهر وإلا تراجعت المبيعات بمقدار الثلث").** Objective 6 is about comparing costs with revenue, and removing this line does not affect it. It adds a precise consequence that the course gives no basis for.
- **M4 L1 E6 (the "which is not a condition" question).** It covers the same objective as M4 L1 E2 (claims), so removing it leaves claims still covered. Whether the quiz needs it is an assessment question for pass A.
- **Everything else** (all text blocks, steps, the first two details items in M1 L1, the practices, sources) supports one of the six behaviours in the brief.

## Findings

1. **Blocking**, confidence high. M3 L1 E3.
   - What is wrong: the practice marks sending a last offer after an unsubscribe request as correct, and its feedback tells the learner that stopping is second best. An employee who applies it harms the company and breaks the consent rule the lesson itself teaches (gate ب6). It also contradicts M4 L1 E4, so the learner meets two opposite answers.
   - What would satisfy the rubric: stopping the messages is the correct answer. Each wrong option's feedback says why it overrides the customer's request, in line with M3 L1 E2 and M4 L1 E4.
2. **Important**, confidence high. M4 L1 E1.
   - What is wrong: the text says "أربعة مواقف" and "تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة", but the lesson has five scored questions of one point each, and the pass mark is 75. Three right answers is 60, so the text misleads the learner. On this platform completing a course and passing it are also two different things.
   - What would satisfy the rubric: the visible text matches the real number of questions and what is needed to pass. Whether the pass mark is justified is for pass A (ب4).
3. **Important**, confidence high. M1 L1 E2, details item 3.
   - What is wrong: the history of advertising item fails the deletion probe and serves no objective. Its fact also has no source in the lesson (ب1 direction).
   - What would satisfy the rubric: remove it.
4. **Important**, confidence high. M3 L2 E1, line 4.
   - What is wrong: "كل ثلاثة أشهر وإلا تراجعت المبيعات بمقدار الثلث" fails the deletion probe for objective 6. It reads as a precise claim with no visible support (ب1 direction, for the verifier).
   - What would satisfy the rubric: remove it. If the source supports a review interval, state only what the source says.
5. **Important**, confidence high. M1 L1 E3.
   - What is wrong: the Paris flower shop and metro situation comes from a setting the audience (employees who present the company in Saudi Arabia) will not recognise.
   - What would satisfy the rubric: a situation from the audience's own work of presenting the company, with small true details, confirmed by the owner.
6. **Important**, confidence medium.
   - Location: M2 L1 E3, M2 L2 E3, M3 L1 E3, M4 L1 E3 and E4. M1 L2 E2 and M3 L2 E2 have no situation.
   - What is wrong: the situations are generic, with no who, when or what makes it hard. This is the register's banned habit "مواقف عامة بلا تفاصيل".
   - What would satisfy the rubric: each situation carries the small true details that make it recognisable and hard to get right.
7. **Important**, confidence high. The whole course, and the ending in M4 L1.
   - What is wrong: there is no thread, and the course ends on the quiz with no close that returns the employee to work. This is the register's banned habit "خاتمة تلخص ما قيل" in its weaker form: here there is no close at all.
   - What would satisfy the rubric: one thread that holds the lessons together, and an ending that hands the employee a tool, a first step or a question for their manager. A text block or checklist after the questions can do this on the platform.
8. **Important**, confidence high. The whole course.
   - What is wrong: there is no central idea. The lesson shape repeats the earlier template (the lint flags same_opening and same_shape).
   - What would satisfy the rubric: a central idea that serves the six behaviours in the brief. Its difference from the register is measured by the lint, not by me.
9. **Important**, confidence medium. M2 L1, M2 L2, M3 L1 and M3 L2, and the final review M4 L1.
   - What is wrong: the lessons do not use what came before, and difficulty does not rise. The final review leaves out M1 L1 and M1 L2 and puts claims in twice.
   - What would satisfy the rubric: each lesson's activity needs something from an earlier one, for example a claim lesson that works on the advantage found in M1 L2. The final review mixes all the topics.
10. **Important**, confidence medium. M1 L1 E1, M1 L2 E1 and M3 L2 E1.
    - What is wrong: these are abstract statements and lists with no example the employee can apply. M3 L2 states the cost versus revenue comparison but never shows it done once.
    - What would satisfy the rubric: one clear idea per part, each with an example that shows how to apply it at work.
11. **Important**, confidence medium. M1 L2 E2 and M3 L2 E2, plus the throwaway option in M1 L1 E3.
    - What is wrong: these activities ask the learner to recognise the line just read, or offer options anyone rejects on sight ("لا حاجة إلى القياس", "كل الناس").
    - What would satisfy the rubric: each lesson asks for a real judgement, such as a prediction, a decision, a distinction or an explanation. The quality of these interactions is dimension 11, which belongs to pass A.
12. **Improvement**, confidence medium.
    - Location: M2 L1 E1, M2 L1 E2, M1 L1 E1, the summary, and M4 L1 E3.
    - What is wrong: some lines are literal translations of the source ("يرجح أن يضلل المستهلك", "التكلفة التي لا مفر منها للرد أو الاستلام", "الاتجاهات التي تؤثر في الطلب"). Some English lines break grammar ("respect people consent", "your company product").
    - What would satisfy the rubric: wording that one colleague would say to another, and English that is grammatical without an apostrophe.
13. **Important**, confidence high. M4 L1 E6.
    - What is wrong: the stem "أي مما يلي ليس من شروط الادعاء الصادق" has "كل ما سبق" marked correct, with the feedback "كل ما سبق شروط". Read aloud, the marked answer says every option is a condition, which is the opposite of what the stem asks, so the learner cannot tell what is being asked.
    - What would satisfy the rubric: a stem and options that say one thing in plain words. Whether the question is a valid test item is for pass A (the lint flags all_of_above and negated_stem).

Seen outside this pass and not judged here, for pass A:
- M4 L1 E3: the feedback on every option is only "إجابة صحيحة" or "إجابة خاطئة".
- No scored question covers behaviours 1 or 2.
- The lint reports a 46 percent chance of passing by guessing.

## Strengths to keep

1. M3 L1 E1: "وما تسمح به الشركة في رسائلها التسويقية قرار تحدده سياستها". It leaves the company's decision with the company and does not invent a policy.
2. M2 L2 E2: "إذا تحدثت عن منتجات الشركة في حساباتك فاذكر أنك تعمل فيها". It is natural, direct and aimed at the employee's own accounts.
3. M2 L1 E2: steps that turn the claim rules into concrete checks ("لا تعرض الرأي على أنه حقيقة موضوعية", the rule on the word free).
