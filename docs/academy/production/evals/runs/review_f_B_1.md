# Review of course_f.py, pass B (experience and language), run 1

Pass: B
Decision for this pass: **reject**

Rule applied (rubric section 6): gate ب6 passes, but dimensions 8 and 9 both score 1. "درجة 1 في بعدين أو أكثر" means reject. None of the critical dimensions (1, 3, 4, 13) belongs to this pass.

Location key: M = module, L = lesson, in file order. M1L1 "من هو العميل", M1L2 "ما الذي يميز العمل", M2L1 "كل ادعاء يحتاج دليلا", M2L2 "التوصيات والمراجعات", M3L1 "رسائل التسويق والموافقة", M3L2 "قياس النتائج", M4L1 "مواقف من العمل" (final assessment).

## Gates

**ب6 safety and privacy: pass, with one condition (see finding 7)**
- No personal data. The situations name no one, for example M3L1 practice "طلب عميل إلغاء اشتراكه في رسائل العروض".
- No confidential company facts. The file header says "Nothing here is a marketing strategy or a policy of EVES ARTS", and M3L1 text says "وما تسمح به الشركة في رسائلها التسويقية قرار تحدده سياستها".
- The guidance is cautious if an employee follows it: get evidence before publishing (M2L1), disclose the connection (M2L2), stop after an opt out (M3L1).
- Condition: M2L1 steps, line 4, says "المقارنة مع المنافسين مسموحة إذا كانت صادقة وتقارن ما يلبي الحاجة نفسها". This grants a permission. Its only sources are the US FTC and the UK ASA, and the line names no jurisdiction, although the audience is in Saudi Arabia. If the source verifier finds that Saudi rules on comparative advertising are stricter, this line fails ب6: it is guidance that could harm the company if applied. I cannot check Saudi law with the tools of this pass, so I do not fail the gate on it.

## Scores

| Dim | Score | Location and evidence |
|---|---|---|
| 5 Sequencing | 2 | Only small links exist inside modules. M1L2 reuses the segment idea "حسب شريحة السوق", and M2L2's step "بطريقة تضلل" leans on M2L1's definition of misleading. No activity needs an earlier lesson. The M2L1 situation "خدمتكم الأسرع في المدينة" is an advantage claim, but the lesson never links it to M1L2. Difficulty stays flat: every practice is one three-option item placed right after the text that holds its answer. The review does not mix topics. M4L1 tests one topic per question ("متى يجب أن يتوفر دليل الادعاء الإعلاني", "كيف يقاس عائد التسويق") and never returns to M1. |
| 6 Explanation | 2 | M1L1 tells the reader to "كن محددا حين تصف السوق المستهدف" but never shows a specific description. Even the correct practice option is abstract: "وصف محدد لفئة من الناس وخصائصهم واحتياجهم". M2L1 says "وتشمل الادعاءات ما يقال صراحة وما يفهم ضمنا" without an example of an implied claim. M3L2 gives "بمقارنة تكاليف التسويق والمبيعات بالإيرادات" with no worked comparison and leaves "فكن ثابتا في طريقة قياسها" unexplained. Some concrete parts lift it above 1: M2L2 "أجر أو منتج مجاني أو عمل في الشركة أو قرابة" and M1L2 "مظهر الموظفين وطريقة إرجاع المنتج". |
| 7 Example realism | 2 | The situations are generic, with no who, when or difficulty. M1L1 has "طلب منك المساعدة في وصف العملاء المستهدفين لخدمة جديدة", M2L2 "تريد أن توصي بخدمة جديدة لشركتك في حسابك الشخصي", M3L1 "طلب عميل إلغاء اشتراكه في رسائل العروض". M1L2, M3L2 and M4 Q1 and Q4 have no situation at all. The best is M2L1 "خدمتكم الأسرع في المدينة". M4 Q4 has a contrived option, "بعدد الألوان في الإعلان". The rubric checks realism by asking the owner, so this score is provisional. |
| 8 Creative idea serves the goal | 1 | There is no central idea to judge. Every lesson is explanation text, then steps or details, then one practice question, then sources, for example M2L1, M2L2 and M3L1. Each lesson stands alone. The lint reports `same_opening` (all 7 lessons start with text) and `same_shape` (lessons 3 to 5). Anchor 1 says "نسخة من القالب السابق". The comparison with the register is the lint's job, and lint_f.txt has no register-similarity line, so this score rests only on the missing central idea. |
| 9 Experience | 1 | Elements follow one another with no thread: no story, case or recurring situation links the lessons. The course ends on the quiz, with no element that sends the employee back to work, no tool, step or question for a manager. The final intro promises "أربعة مواقف من الدروس السابقة", but Q1 ("متى يجب أن يتوفر دليل الادعاء الإعلاني") and Q4 ("كيف يقاس عائد التسويق") are bare recall prompts, not situations. |
| 10 Engagement | 2 | Each of lessons 1 to 6 has one `practice` item. Practice items are not required, so an employee can finish those lessons by reading only. When attempted, most are recognition of the text just above. M1L2 asks "ما الذي يعد ميزة تنافسية بحسب الإرشادات", and its answer "تجربة عميل ممتازة" appears word for word in the text. M3L2 asks "كيف تعرف هل الحملة مجدية". Only M2L1, M2L2 and M3L1 ask for a decision on a situation, and those decisions are easy. No activity asks for a prediction or an explanation. |
| 15 Padding and repetition | 3 | Most elements serve one of the brief's six behaviours. A few lines harm no objective if deleted (see probe 3): M3L2 "وتراجع خطة التسويق مرة في السنة على الأقل" and "الأهداف الشائعة للتسويق مثل", the M3L1 PDPL line, which gives no action, M2L2 step 4, M2L1 step 4 and M3L1 step 4. The M4 explanations repeat the option feedback, for example Q1 feedback "الدليل يسبق النشر" and explanation "الدليل مطلوب قبل النشر ورضا العملاء لا يغني عنه". These are single lines, not whole paragraphs, so the score is 3, not 2. |
| 16 Language | 2 | The text is plain and not flowery. Several lines, though, are close translations or legal wording that no colleague would say. M2L1 has "لا تستخدم كلمة مجاني إذا كان العميل سيدفع شيئا غير التكلفة التي لا مفر منها للرد أو الاستلام", "رسائل العملاء الراضين", "يرجح أن يضلل المستهلك ويؤثر في قراره" and "يجب أن تكون صادقة غير مضللة ومبنية على دليل". M1L1 details has "تناسب الأسئلة العامة القابلة للقياس". The key phrase "ما يميز العمل" (title, goal, summary, M1L2) is ambiguous in Arabic. The English has errors that the punctuation ban does not force: summary "respect people consent", goal and M1L2 title "what sets the work apart", M4 Q2 "your company product", M3L1 and M4 Q3 "What is right", M1L1 option "Only whoever follows us today". Feedback leans on an unnamed source: M1L1 "الإرشادات تطلب أن تكون محددا" and M1L2 "بحسب الإرشادات". |

## Probes

**Probe 3 (deletion).** The brief's objectives: 1 target market, 2 advantage, 3 evidence before publishing, 4 disclose connection, 5 consent and opt out, 6 measure return.
- M1L1: the text and the practice serve objective 1. The details block (existing data or asking customers) supports objective 1 weakly, and no activity uses it.
- M1L2: the text and the practice serve objective 2. The line on staff appearance and returns supports the "customer experience" option weakly.
- M2L1: the text, steps 1, 2 and 5, and the practice serve objective 3. Step 3 ("مجاني") is about misleading wording, not evidence, so it serves the course goal but none of the brief's behaviours. Step 4 (comparison is allowed) harms no objective if deleted, and it carries the ب6 condition.
- M2L2: the text, steps 1 to 3 and the practice serve objective 4. Step 4 ("لا تنشر المراجعات الإيجابية وحدها") harms no objective if deleted.
- M3L1: line 1 (UK consent) gives context for objective 5. Line 2 (PDPL "يضع التزامات على من يجمعها ويعالجها") gives no action, so deleting it harms nothing as written. Line 3 (company policy) marks a boundary and should stay. Steps 1, 2, 3 and 5 and the practice serve objective 5. Step 4 ("عرف بالجهة المرسلة بوضوح") lies outside objective 5.
- M3L2: line 2 and the practice serve objective 6. Line 3 serves it weakly because it is vague. Lines 1 (common goals) and 4 (annual review) harm no objective if deleted.
- M4L1: the intro has a function, but its wording is wrong (finding 6). Q1 to Q4 serve objectives 3 to 6. No question assesses objectives 1 and 2 (pass A). The explanations repeat the feedback, so deleting them would lose nothing. The lint requires an explanation, so the remedy is to rewrite them, not to delete them.
- Result: about seven single lines are padding, spread over four lessons. No whole paragraph is padding.

Probes 1 and 2 belong to pass A.

## Findings

1. **Blocking, high confidence. M1L1 to M4L1, dimension 9.** There is no thread, and the ending does not send the employee back to work. To satisfy the rubric: one thread that runs from the first lesson to the last (from the register: one story, one case that develops, or a working day), built only from the brief's behaviours and the approved sources, with no invented internal facts. On this platform, a linear chain of questions can carry one story, and details blocks or option feedback can hold the reveals. The course should end with something taken back to work: a tool, a first step or a question for the manager.
2. **Blocking, high confidence. Whole course, dimension 8.** There is no central idea, so nothing can serve the goal. To satisfy the rubric: a central mechanism that carries the objectives, for example a chain of situations, spotting the error, or a case file (values listed in the register). The lint, not this pass, measures how much it differs from the register.
3. **Important, high confidence. Lessons 1 to 6, dimension 10.** The only activity in each lesson is optional and mostly checks recognition of the text just above it (M1L2 "بحسب الإرشادات", M3L2 "كيف تعرف هل الحملة مجدية"). To satisfy the rubric: every lesson asks for a decision, a discrimination, a prediction or an explanation on a case the text does not state word for word. One way is to put the question before the explanation, since blocks display in order.
4. **Important, high confidence. M1L1, M2L1, M3L2, dimension 6.** The core skills are never modelled: no example of a specific target market, no implied claim, no worked return comparison. To satisfy the rubric: one clear idea per part, each with an example the employee can apply.
5. **Important, medium confidence. M1L1, M2L2, M3L1 situations; M1L2, M3L2, M4 Q1 and Q4 without a situation; dimension 7.** The situations are generic and carry no small honest details. To satisfy the rubric: situations from the audience's own work, saying who, when and what makes the case hard, with realism confirmed by the owner. Smaller point: in M2L1 the colleague "كتب في منشور" while the prompt asks "قبل النشر", so it is unclear whether the post is already live.
6. **Important, high confidence. M4L1 intro text, dimension 9 and accuracy of visible text.** The text says "تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة". On this platform, completion means opening every lesson and doing every required activity. Right answers decide passing and the certificate, not completion. The same intro calls the questions "أربعة مواقف", but two have no situation. To satisfy the rubric: say "to pass", and either turn every question into a situation or stop calling them situations.
7. **Important, medium confidence about the risk, low about the local rule. M2L1 step 4, and M2L1 and M2L2 in general, gate ب6, also in the direction of ب1.** M2L1 step 4 grants a permission to compare with competitors, and M2L1 and M2L2 present FTC and ASA rules with no jurisdiction named (only M3L1 says "قواعد الإعلان البريطانية مثلا"). To satisfy the rubric: the source verifier confirms the rule applies locally. Otherwise the line is deleted or rewritten as a question the employee raises with management, which is the ب2 remedy.
8. **Important, high confidence. Locations listed under dimension 16.** Close translations or legal phrasing in Arabic, and grammatical errors in English. To satisfy the rubric: rewrite those lines the way one colleague would say them to another. In English, stay grammatical within the punctuation ban, for example "respect consent", "the business" and "a product from your company".
9. **Improvement, high confidence. Lines listed in probe 3, dimension 15.** About seven single lines serve no objective, and the M4 explanations repeat the feedback. To satisfy the rubric: tie each line to an objective or remove it, and make each explanation state the principle instead of repeating the feedback.
10. **Improvement, medium confidence. M1L1 practice feedback and M1L2 prompt and feedback, dimension 16.** "الإرشادات" points to guidance the learner was never introduced to. To satisfy the rubric: give the reason inside the sentence, not an appeal to an unnamed source.
11. **Improvement, high confidence. Whole course, dimension 5.** No later activity uses an earlier lesson, and objectives 1 and 2 never return. To satisfy the rubric: later activities that need earlier lessons (for example, checking the evidence for the advantage claimed in M1L2), difficulty that rises, and a review that mixes topics.

## Seen in the direction of other gates and of pass A (not decided here)

- **ب1 (source verifier):**
  - All eight source constants are four-element tuples with no dates. platform.md says that without dates the helper writes the launch courses' date. The read date in the header comment is not passed to the learner.
  - The M3L1 sentence says the PDPL was "الصادر عام 2021" but does not say what it requires for marketing messages, although the SDAIA source is cited.
  - FTC and ASA rules appear without a jurisdiction (finding 7).
- **ب2 (source verifier and owner):** M2L2 step 1 ("إذا تحدثت عن منتجات الشركة في حساباتك فاذكر أنك تعمل فيها") and M3L1 steps 1 to 5 read as company rules. The brief says there is no approved document on marketing messages. M3L1 line 3 admits that, and the steps then prescribe anyway.
- **ب5 (lint):** no errors. The warnings are as listed in lint_f.txt. The English problems under dimension 16 also bear on "each language written for its reader".
- **Pass A:**
  - The lint reports `answer_repeated` 6 times, `length_cue` 6 of 10, `guess_pass` 59 percent against a 10 percent limit, and 4 scored questions that show the explanation after a wrong answer with a retry allowed.
  - M2L1, M2L2 and M3L1 practice items are near copies of M4 Q1 to Q3 (same situations, same distractors such as "أرسل رسالة أخيرة" and "أنقله إلى قائمة أخرى").
  - No scored question assesses objectives 1 and 2.

## Strengths to keep

1. Each content lesson maps to one of the brief's behaviours, in the brief's order: M1L1 is 1, M1L2 is 2, M2L1 is 3, M2L2 is 4, M3L1 is 5, M3L2 is 6. The lessons are short.
2. M3L1 text states the boundary honestly ("وما تسمح به الشركة في رسائلها التسويقية قرار تحدده سياستها"), and the header comment does the same. No internal policy is invented.
3. M2L1 situation "خدمتكم الأسرع في المدينة" and M2L2 distractor "أوصي بها دون ذكر عملي لأن رأيي صادق" are the closest things in the course to real decisions, and they are good seeds for a thread.
