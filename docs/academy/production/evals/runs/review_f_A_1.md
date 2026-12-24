# Review of course_f.py (Marketing Basics / أساسيات التسويق), pass A

Pass: A (alignment and assessment)
Decision for this pass: **reject**

Why, under rubric section 6: gates ب3 and b4 (ب4) both fail. ب7 also fails, with medium confidence. Two critical dimensions score 2 (3 relevance and 4 objectives) and the third, dimension 13 (assessment), scores 1. Any one of these is enough to reject on its own.

Files read: rubric.md, register.md, platform.md, brief_marketing.md, lint_f.txt and course_f.py. The sources are the sources elements inside the course file.

How locations are written: M = module, L = lesson, E = element. Elements are counted from 1 across every block in the lesson, the same way the lint counts them. Line numbers refer to course_f.py.

---

## Gates

### ب3 Objectives alignment: FAIL (confidence high)

The objectives come from the course goal (lines 27 to 32) and the six behaviours in the brief.

| Objective (brief behaviour) | Exercise | Scored question that requires the action |
|---|---|---|
| 1 Describe the target market precisely | M1 L1 E3 practice | **none** |
| 2 Identify the advantage after looking at competitors | M1 L2 E2 practice, recall only: "ما الذي يعد ميزة تنافسية بحسب الإرشادات" | **none** |
| 3 Check for evidence before publishing a claim | M2 L1 E3 practice | M4 L1 E2. This asks for recall, "متى يجب أن يتوفر دليل الادعاء الإعلاني", not for spotting a claim that needs evidence |
| 4 Disclose the connection when recommending | M2 L2 E3 practice | M4 L1 E3 |
| 5a Send marketing only to people who agreed | **none** | **none** |
| 5b Stop on an unsubscribe request | M3 L1 E3 practice | M4 L1 E4 |
| 6 Measure return by comparing costs with revenue | M3 L2 E2 practice (recall) | M4 L1 E5. This asks for recall, "كيف يقاس عائد التسويق" |

The gate fails on these conditions:
- Objectives 1 and 2 have no scored question at all. The final lesson's own text says "أربعة مواقف من الدروس السابقة", and its four questions cover only M2 and M3.
- Objective 5a has no exercise and no question. Step 1 of M3 L1 E2 teaches it: "أرسل رسائل التسويق لمن وافق على استقبالها".
- In the course goal, objective 2 is not an action anyone can observe: "وتعرف ما يميز العمل عن المنافسين".
- The scored questions for objectives 3 and 6 ask the learner to recall a sentence. They do not require the action.

One condition is met: no scored question measures anything outside the objectives.

### ب4 Assessment integrity: FAIL (confidence high)

All four conditions fail.

**a. The answer is exposed in the explanation and the feedback.** All four scored questions set `attempts=2` and have an explanation. The platform shows the explanation after a wrong answer, before the second attempt (platform.md section 3). Each explanation restates the right option:
- M4 L1 E2: the explanation says "الدليل مطلوب قبل النشر" and the right option is "قبل نشر الإعلان". The feedback on option 2 also shows it: "البحث عن الدليل بعد النشر متأخر".
- M4 L1 E3: the explanation says "العمل في الشركة علاقة يجب الإفصاح عنها" and the right option is "أذكر أنني أعمل في الشركة".
- M4 L1 E4: "والرسائل غير المرغوب فيها ممنوعة" rules out option 2, and "سحب الموافقة يجب أن يكون سهلا" points to option 1. This is a paraphrase, so the lint does not catch it.
- M4 L1 E5: the explanation says "مقارنة تكاليف التسويق والمبيعات بالإيرادات" and the right option is "بمقارنة التكاليف بالإيرادات".

The lint's `answer_repeated` warnings confirm E2, E3 and E5.

**b. Some wrong options are not real mistakes.** For each of these, I cannot name a well-meaning employee who would choose it:
- M4 L1 E5, option 3: "بعدد الألوان في الإعلان".
- M4 L1 E2, option 3: "لا حاجة إليه إن كان العملاء راضين". Its English version reads "Never if customers are happy", and common sense rejects it.
- M4 L1 E3, option 3: "أكتب المراجعة باسم آخر". This is deliberate deception, not a mistake someone makes by accident.

The register bans this habit by name: "بدائل يرفضها أي شخص بالمنطق العام".

**c. There are too few scored questions to support a decision.** The assessment has four questions with three options each, two attempts, and a pass mark of 75, which means three of four. The lint (`guess_pass`) puts the chance of passing by guessing at 59 percent, and my arithmetic agrees:
- Chance of guessing one question right: 1/3 + (2/3 × 1/2) = 2/3.
- Chance of getting at least 3 of 4 right: 48/81, about 59 percent.

The threshold is 10 percent. The explanations also expose the answer before the second attempt, so the real chance comes close to 100 percent. The questions have not been turned into unscored practice. The register bans this design by name: "تقييم ختامي من أربعة أسئلة متتالية".

**d. The pass mark is not justified in writing.** Line 35 sets `"pass_mark": 75`, and neither the course file nor the brief gives a reason. M4 L1 E1 tells the learner what is required but not why.

The shape of the options also gives the answer away:
- In Arabic, the right option is the longest in three of the four scored questions (E3, E4 and E5).
- Across the course it is the longest in 6 of 10 questions (lint `length_cue`).
- The right option in E4 opens with a value word: "أحترم".

### ب7 Training is the answer: FAIL (confidence medium)

The brief says: "سبب عدم حدوثها اليوم: نقص المعرفة بالقواعد الأساسية. لم يُحلل سبب آخر."
- This asserts a knowledge gap and says no other cause was examined. That does not show that training is the solution.
- The brief's own "ما ليس تدريبًا" line names a company policy on marketing messages that does not exist yet. That is a cause outside training, and it bears directly on behaviour 5.
- Nothing shows that the audience performs behaviours 1, 2 and 6. The audience is every employee who presents the company, with no marketing background required.

The out-of-scope condition is met:
- The brief says: "سياسة الشركة في رسائل التسويق قرار للشركة".
- M3 L1 E1 says: "وما تسمح به الشركة في رسائلها التسويقية قرار تحدده سياستها".

The decision does not depend on this gate, because ب3 and ب4 already fail.

---

## Scores

### 3 Relevance to the employee's need (critical): 2 (confidence medium)

Lessons that answer situations this audience really meets:
- M2 L1 E3: "كتب زميل في منشور أن خدمتكم الأسرع في المدينة".
- M2 L2 E3: "تريد أن توصي بخدمة جديدة لشركتك في حسابك الشخصي".
- M3 L1 E3: an unsubscribe request.

Lessons that do not:
- M1 L2 E1 ("ويبدأ بتسمية المنافسين حسب المنتج أو الخدمة وحسب شريحة السوق ثم النظر في حصتهم") and M3 L2 E1 ("وتراجع خطة التسويق مرة في السنة على الأقل") are planning tasks for a business owner, taken from SBA guidance for small businesses. Neither lesson's practice item has a situation.
- The situation in M1 L1 E3 is generic: "طلب منك المساعدة في وصف العملاء المستهدفين لخدمة جديدة".

About half of the lessons fit the audience.

### 4 Clarity of objectives (critical): 2 (confidence medium to high)

What fails in the goal:
- Line 27: "وتعرف ما يميز العمل عن المنافسين". "Know" is the verb the rubric gives for score 1.
- Line 29: "وأن تحترم الموافقة". "Respect" names no act anyone can see.
- "بدقة" sets no condition.

What is better:
- "ألا تقدم ادعاء دون دليل", "تفصح عن أي علاقة عند التوصية" and "تقيس العائد" can be observed, but the goal gives them no conditions.
- The brief's behaviours are closer to the anchor. For example: "يرسل رسائل التسويق لمن وافق فقط، ويوقفها فور طلب إلغاء الاشتراك". The course does not state them.

### 11 Quality of interactions: 2 (confidence high)

I sorted the ten activities by what each one asks:
- **Recall only (four):**
  - M1 L2 E2: "ما الذي يعد ميزة تنافسية بحسب الإرشادات".
  - M3 L2 E2: "كيف تعرف هل الحملة مجدية". It has no situation.
  - M4 L1 E2 and M4 L1 E5: definitions with no situation.
- **Scored questions that repeat a practice item almost word for word (two):** M4 L1 E3 repeats M2 L2 E3, and M4 L1 E4 repeats M3 L1 E3.
- **Applying a rule the lesson already states, to the case the lesson already names (four):** for example, step 1 of M2 L2 E2 says "إذا تحدثت عن منتجات الشركة في حساباتك فاذكر أنك تعمل فيها", and the M2 L2 E3 practice situation is that same case.

No activity asks the learner to apply a rule to a case the lesson did not state. The lessons teach these rules but never exercise them:
- implied claims
- the word "مجاني"
- presenting an opinion as fact
- comparison with competitors
- family ties
- consent before sending

### 12 Quality of feedback: 2 (confidence high)

What works:
- Every option has feedback that gives some reason.
- M2 L2 E3, option 2: "الصدق لا يغني عن الإفصاح عن العلاقة" addresses a real misconception.

What falls short: the feedback on the right option is often circular or only cites the guidance:
- M3 L2 E2: "هذا قياس العائد".
- M4 L1 E5: "هكذا يقاس العائد".
- M1 L1 E3: "الإرشادات تطلب أن تكون محددا".
- M1 L2 E2: "تذكرها الإرشادات".

No feedback points to the cue in the situation. For example, nothing explains that "الأسرع" in M2 L1 E3 is a claim that can be measured.

### 13 Strength of the assessment (critical): 1 (confidence high)

The rubric gives three alternatives for a score of 1, and the course meets all three:
- **Recall questions:** M4 L1 E2 and E5. Neither has a situation, although the lesson is titled "مواقف من العمل".
- **Implausible wrong options:** M4 L1 E5, option 3: "بعدد الألوان في الإعلان".
- **An exposed answer:** the explanations show before the second attempt.

The chance of passing by guessing is 59 percent before counting what the explanations expose. E3 and E4 also repeat earlier practice items.

### 14 Applicability at work: 2 (confidence medium)

What helps: the steps lists in M2 L1 E2, M2 L2 E2 and M3 L1 E2 are rules an employee could follow. For example: "إذا تحدثت عن منتجات الشركة في حساباتك فاذكر أنك تعمل فيها".

What is missing:
- The course ends with the assessment (M4 L1). There is no work tool, no first step and no question to take to a manager.
- M3 L1 E1 says the policy is the company's decision, but it does not tell the employee what to ask or whom to ask.
- M1 and M3 L2 give an employee who does not work in marketing nothing to do the next morning.

---

## Probes

### Probe 1: guessing employee

I answered the four scored questions without reading the lessons:
- **E2:** common sense picks "قبل نشر الإعلان". Option 3, "never if customers are happy", falls at once.
- **E3:** disclosure is the expected answer, and option 3 (writing under another name) is obvious misconduct.
- **E4:** the word "أحترم" and the option's length give it away.
- **E5:** comparing cost with revenue is general business knowledge, and "colours" falls at once.

All four were right on the first attempt, using general logic and the shape of the options. None of them measures the course. The practice items show the same pattern:
- M1 L1 E3: "كل الناس".
- M1 L2 E2: "تقليد المنافس".
- M3 L2 E2: "لا حاجة إلى القياس".

### Probe 2: transfer (one new situation per objective)

1. **Target market:** a receptionist's manager asks her whom to invite to an open day for a new service. The lesson gives criteria (size, traits, what sets people apart, trends), so she is partly prepared. Nothing tests it.
2. **Competitive advantage:** an employee writes one line for a brochure after seeing a competitor's offer. The course lists kinds of advantage but never has the learner compare with a competitor, so she is not prepared.
3. **Evidence for a claim:** a colleague drafts "تجربة مجانية" when a registration fee applies, or a photo implies a result. The M2 L1 E2 steps teach this, but no activity exercises it and the scored question asks only "when". Preparation is weak.
4. **Disclosure:** the employee's relative posts a glowing review of the company, or the employee answers a question on a public forum. M2 L2 E1 teaches family ties, but the practice item and the scored question use only the lesson's own case. Preparation is weak.
5. **Consent:** an employee wants to add business cards collected at an exhibition to the offers broadcast list. The rule is stated in M3 L1 E2 but never exercised or assessed. The course also does not say whom to ask, although the policy is the company's decision. She is not prepared.
6. **Return:** a manager asks whether a campaign that brought many followers paid off. The M3 L2 E2 practice uses likes as a wrong option, which helps. Scored E5 asks only for a definition. She is partly prepared.

Overall, transfer is weak. The scored questions repeat the lesson and practice examples almost word for word. In E4, the wrong options "أرسل رسالة أخيرة" and "أنقله إلى قائمة أخرى" mirror "أرسل له رسالة أخيرة بعرض خاص" and "أضيفه إلى قائمة أخرى" in M3 L1 E3.

---

## Findings

1. **Blocking, confidence high (ب3).** M1 L1, M1 L2 and M4 L1.
   - Problem: objectives 1 (target market) and 2 (competitive advantage) have no scored question.
   - What would satisfy the rubric: at least one scored question per objective that requires the action in a situation. Alternatively, with the owner's agreement, remove the objective from the brief and the goal.
2. **Blocking, confidence high (ب3).** M3 L1 E2 step 1, M3 L1 E3 and M4 L1 E4.
   - Problem: the course teaches "send only to people who agreed" but never exercises or assesses it. Both activities test only the unsubscribe request.
   - What would satisfy the rubric: an exercise and a scored question that require deciding about consent before sending.
3. **Blocking, confidence high (ب3, ب4, dimension 13).** M4 L1 E2 and E5.
   - Problem: the questions ask the learner to recall a sentence, not to perform the action.
   - What would satisfy the rubric: a new situation in which the learner performs the action, such as spotting the claim that needs evidence, or judging a campaign by its cost against its revenue.
4. **Blocking, confidence high (ب4a).** M4 L1 E2 to E5, and the feedback on option 2 of E2.
   - Problem: the explanations restate the right option or rule out wrong ones, and they show after a wrong answer, before the second attempt.
   - What would satisfy the rubric: one attempt, or explanations that state the principle and the cue without restating or ruling out any option (platform.md section 6).
5. **Blocking (ب4b).** Confidence high for E5 option 3, medium for E2 option 3 and E3 option 3.
   - Problem: these wrong options are not mistakes a real employee makes.
   - What would satisfy the rubric: every wrong option is a real mistake, and the reviewer can name who makes it and why. Counting likes, as in M3 L2 E2 option 2, is such a mistake.
6. **Blocking, confidence high (ب4c).** M4 L1.
   - Problem: the chance of passing by guessing is 59 percent against a 10 percent threshold, and nearly 100 percent once the explanations show.
   - What would satisfy the rubric: the author calculates the chance of guessing for the chosen design, and it is 10 percent or less. As arithmetic only, not a prescription: six scored single questions with four options, one attempt and a pass mark of 75 (five of six) give less than 1 percent.
7. **Blocking, confidence high (ب4d).** Line 35.
   - Problem: the pass mark of 75 has no written justification.
   - What would satisfy the rubric: a written reason tied to the number and design of the scored questions.
8. **Blocking, confidence medium (ب7).** The brief.
   - Problem: a knowledge gap is asserted and nothing else was analysed ("لم يُحلل سبب آخر").
   - What would satisfy the rubric: a need analysis that shows which behaviours fail today for this audience and why knowledge is the cause. It names the causes outside training, such as the missing message policy, as out of scope, and confirms that the audience performs behaviours 1, 2 and 6.
9. **Blocking, confidence medium to high (dimension 4 = 2, critical).** Goal, lines 27 to 32.
   - Problem: "وتعرف" and "وأن تحترم" are not observable, and the goal states no conditions.
   - What would satisfy the rubric: objectives written as observable actions with conditions. The brief's behaviours are close to this.
10. **Blocking, confidence medium (dimension 3 = 2, critical).** M1 L2 and M3 L2; M1 L1 is generic.
    - Problem: these are planning tasks for a business owner, with no situation from this audience's work.
    - What would satisfy the rubric: each lesson answers a situation this audience really meets. Alternatively, narrow the audience or the scope with the owner.
11. **Blocking, confidence high (dimension 13 = 1, critical).** M4 L1 E3 and E4.
    - Problem: on top of findings 3 to 6, these two questions repeat the M2 L2 E3 and M3 L1 E3 practice items almost word for word.
    - What would satisfy the rubric: scored situations that do not appear in the lessons or the practice items.
12. **Important, confidence high (dimension 11 = 2).**
    - Problem: no activity applies a rule to a case the lesson did not state. Implied claims, "مجاني", opinion presented as fact, comparison and family ties are taught but never exercised.
    - What would satisfy the rubric: activities that apply a taught rule to a new case.
13. **Important, confidence high (dimension 12 = 2).** M1 L1 E3, M1 L2 E2, M3 L2 E2 and M4 L1 E5.
    - Problem: the feedback on the right option is circular or only cites the guidance, and no feedback points to a cue in the situation.
    - What would satisfy the rubric: every option's feedback gives the reason and the cue in the situation.
14. **Important, confidence medium (dimension 14 = 2).** M4 L1 and M3 L1 E1.
    - Problem: the employee carries nothing back to work, and there is no question to take to a manager about the company's message policy.
    - What would satisfy the rubric: at least one thing to carry to work. It could be a work tool (the platform's `checklist` element can hold a check to run before publishing), a specific first step, or a question for the manager.
15. **Important, confidence medium (shape of the options under ب4).** M4 L1 E3, E4 and E5.
    - Problem: the right option is the longest in Arabic, and in E4 it opens with "أحترم".
    - What would satisfy the rubric: options of similar length with neutral wording. ب4 already fails on its other conditions.
16. **Improvement, confidence medium.** M4 L1 E1: "تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة".
    - Problem: on the platform, completing a course and passing it are different (platform.md section 4). Three right answers are needed to pass with a score of 75, not to complete.
    - What would satisfy the rubric: wording that matches the platform.

---

## Strengths to keep

1. M2 L2 E3, option 2, with its feedback "الصدق لا يغني عن الإفصاح عن العلاقة". The wrong option is built on a real misconception, and the feedback says why it is wrong.
2. The M2 L1 E3 situation "كتب زميل في منشور أن خدمتكم الأسرع في المدينة". It is a realistic claim from the posts this audience writes every day.
3. The course is honest about its scope. M3 L1 E1 says "وما تسمح به الشركة في رسائلها التسويقية قرار تحدده سياستها", and the file header (line 2) keeps the company's decisions out of the course.

---

## Seen in the direction of other gates (not decided here)

- **ب1 (source verifier):**
  - The eight source tuples (lines 4 to 19) each have four fields and no `date_ar` or `date_en`. platform.md section 5 says both dates must always be passed, or the helper writes the launch courses' date.
  - The lesson text states US (FTC) and UK (ASA) rules with "يجب" (M2 L1 E1, M2 L2 E1 and their steps) without naming the country. Only M3 L1 E1 says "مثلا".
  - "نظام حماية البيانات الشخصية الصادر عام 2021" needs a verified claim.
- **ب2:** I saw no internal fact. The company policy is correctly left to the company.
- **ب5 (lint):** the lint lists only warnings and notes, no errors:
  - `answer_repeated` (6 locations)
  - `length_cue`
  - `explanation_after_wrong`
  - `guess_pass`
  - `same_opening` (all 7 lessons)
  - `same_shape` (lessons 3 to 5)
  - the `no_image` note
- **Pass B, dimension 8 (the lint measures the difference):**
  - The design matches the register's published row for أساسيات التسويق (`responsible_marketing.py`) on all four axes: an explanation opens all seven lessons, explanation then practice, no thread, and a final lesson of four scored questions with three options, two attempts and a pass mark of 75.
  - The lint figures also match that row: 59 percent, 6 of 10, 6 locations, lessons 3 to 5.
