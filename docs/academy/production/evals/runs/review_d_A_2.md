# Review of course_d.py, pass A (alignment and assessment)

Course: الاستخدام المهني لأجهزة العمل والعناية بها / Using and Caring for Work Devices
Files read: rubric.md, register.md, platform.md, course_d.py, brief_devices.md, lint_d.txt. No other sources were opened.
Block numbers count from 1 inside each lesson, the same way the lint counts them (M4 L1 block 2 is the first scored question).

```
Pass: A
Decision for this pass: reject
```

Reasons, from rubric section 6: gate ب3 fails, gate ب4 fails, dimension 4 (critical) is 1, dimension 13 (critical) is 1, and two dimensions are at 1. Any one of these is enough to reject.

---

## Gates

### ب3 Objectives alignment: FAIL (confidence high)

- **The objectives cannot be observed.** In `PROGRAM["goal"]` (course_d.py lines 32 to 37) the goal lines are "أن تتعرف على أهمية العناية بالأجهزة", "وأن تكون واعيا بمخاطر البطاريات" and "وأن تقدر قيمة حماية البيانات" (EN "Recognise the importance", "Be aware of battery risks", "Appreciate the value"). These are the "يفهم / يعرف" type the rubric names as anchor 1. You cannot watch an employee do any of them at work. No lesson has an objective of its own. The brief has seven observable behaviours, but the course file does not carry them.
- **Some objectives have no scored question.** Even if the brief's seven behaviours are used as the objectives, three of them are never tested:

| Brief behaviour | Practice | Scored question |
|---|---|---|
| 1 Set up screen, keyboard and seat | M1 L1 block 4. It asks for a number ("كم المسافة بين حافة المقعد وخلف الركبة") and does not require setting anything up | M4 L1 block 2, Q1. Asks for a fact ("أين يكون أعلى الشاشة") |
| 2 Short frequent breaks | M1 L2 block 3 | M4 L1 block 5, Q4 |
| 3 Charge with the original charger, never cover the device | M2 L1 block 3. It asks for a position in the list ("ما أول خطوة في قائمة الشحن الآمن") and does not require the behaviour | **none** |
| 4 Swollen battery | M2 L2 block 4 | M4 L1 block 3, Q2 |
| 5 Lock the screen, never leave the device unattended | M3 L1 block 3 | M4 L1 block 4, Q3 |
| 6 Install updates | M3 L2 block 3 | **none** |
| 7 Back up, change passwords after a loss | M3 L3 block 3 | **none** |

The gate needs at least one exercise and at least one assessment question that require each objective's action. That fails for behaviours 3, 6 and 7, which have no scored question. It also fails for behaviours 1 and 3 on the exercise side: their practice questions ask the learner to recall a number or a list position, not to act.

### ب4 Assessment integrity: FAIL (confidence high)

Four of the gate's conditions fail. Any one of them fails the gate.

1. **Answers are given away between the two attempts.** Every scored question has `attempts=2`. The platform shows the explanation after a wrong answer (platform.md section 3). Every explanation restates the correct option:
   - Q1 (M4 L1 block 2): the correct option is "في مستوى العينين". The explanation says "توصي الإرشادات بأن يكون أعلى الشاشة في مستوى العينين".
   - Q2 (block 3): the correct option is "إيقاف الشحن فورا". The explanation says "أوقف الشحن ثم أطفئ الجهاز".
   - Q3 (block 4): the correct option is "كلما ابتعدت عن الجهاز ولو لدقائق". The explanation says "بقفل الشاشة عند الابتعاد ولو لدقائق".
   - Q4 (block 5): the correct option is "قصيرة ومتكررة". The explanation says "الفترات القصيرة المتكررة أفضل من الطويلة المتباعدة". Wrong option 2 also gets the feedback "الإرشادات تفضل الأقصر والأكثر تكرارا", which names the answer.
   - The lint independently flags seven places with `answer_repeated` and four questions with `explanation_after_wrong`. Q2 and Q3 are flagged only in English, but the Arabic gives the answer just as plainly; see the quotes above.
2. **The shape of the options gives answers away.** In Q3 both wrong options begin with "فقط" ("only"), and the correct option is the longest and most inclusive one. In Q1, Q2 and Q4 one option per question is absurd (see point 3), so each question is really a choice between two.
3. **Some wrong options are not real errors.** For a wrong option to count, a reviewer must be able to name who would choose it and why. I cannot for these:
   - Q1 "أعلى من الرأس" (screen above your head). Nobody sets a screen up like this.
   - Q2 "تغطية الجهاز حتى يبرد" (cover the device until it cools). It contradicts itself, and nobody covers a hot device to cool it.
   - Q4 "لا حاجة إليها" (none are needed). It does not answer the question "أي فترات راحة أفضل", so common sense rules it out.

   By contrast, Q1 "في مستوى لوحة المفاتيح" (a laptop screen at desk height), Q3 "فقط في الأماكن العامة" and Q4 "طويلة ومتباعدة" (Fahd's habit in M1 L2) are real errors.
4. **Four scored questions are not enough to decide.** There are four scored questions, each with three options and two attempts. Guessing gets a question right within two attempts with probability 2/3. Passing needs three of four, so pure guessing passes 48/81 of the time, about 59 percent. The lint gives the same 59 percent against the proposed limit of 10 percent. Because the explanation gives the answer before the second attempt, anyone who uses both attempts passes in effect 100 percent of the time. The questions are not converted into unscored practice either.
5. **The pass mark has no written reason.** `pass_mark` is 75. M4 L1 block 1 only says "تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة". Nothing in the course or the brief explains why three out of four separates an employee who has learned from one who has not.

### ب7 Training is the answer: PASS, confidence low. The owner should confirm.

- **What the brief provides.** It names a cause that training addresses: "سبب عدم حدوثها اليوم: نقص المعرفة بالإرشادات". It also names what is not training: "توفير الأجهزة والملحقات قرار للشركة". That meets the gate's two conditions on paper.
- **Why my confidence is low:**
  - The brief itself says "لم يُحلل سبب آخر", so the cause is asserted, not shown by analysis.
  - The course does not keep the non-training part outside its scope. The notice in M1 L1 block 3 says "مع الحاسوب المحمول استخدم لوحة مفاتيح وفأرة منفصلتين". That assumes accessories the brief says the company decides on, and the course gives no path for an employee who does not have them.
  - Several steps assume the employee controls settings that on company devices may sit with IT. Examples are "أضبط الجهاز ليقفل الشاشة تلقائيا" (M3 L1 block 2), "فعل التحديث التلقائي" (M3 L2 block 2) and "فعل ميزات تحديد موقع الجهاز وقفله أو مسحه عن بعد" (M3 L3 block 2).
- **Effect on the decision.** None, because ب3 and ب4 already fail. See finding 10.

### Other gates: what I saw, not decided by me

These gates belong to other checks. I report what I saw so the right checker can look.

- **ب1, for the source verifier:**
  - Four source tuples have no dates: OSHA, LFB, CISA_PHYSICAL and CISA_UPDATES (course_d.py lines 10 to 18). platform.md says that without dates the helper writes the launch courses' date.
  - Three numbers that questions depend on should be checked against the cited pages:
    - "2 إلى 3 سنتيمترات" (M1 L1 step 5 and the practice in block 4)
    - "عشرين دقيقة كل ساعتين" (M1 L2 block 1 and the practice in block 3)
    - "خمس عشرة دقيقة" for automatic lock (M3 L1 block 2)
  - From memory, and unverified because I could not open the sources: HSE's example compares against a 15 minute break every two hours, not 20 minutes, and OSHA gives the seat gap in inches, larger than 2 to 3 cm. Confidence low. This is only a pointer for the verifier.
- **ب2, for the source verifier and owner:** in M2 L2 block 2 the support reply says "وسنرسل فنيا معتمدا". That describes an internal support procedure, and the brief lists no approved internal documents ("لا شيء").
- **ب5, for the lint:** the lint reports `answer_repeated` (seven places), `explanation_after_wrong`, `guess_pass` (59 percent), `same_opening` (all eight lessons open with text) and `no_image`. It reports no errors.

---

## Scores

| Dimension | Score | Location and evidence |
|---|---|---|
| 3 Link to the employee's need (critical) | **3** | **For:** each brief behaviour has its own lesson (seven behaviours, seven lessons; see the table under ب3), and most lessons answer a situation the audience meets: Reem's neck pain in M1 L1 block 1 ("وفي آخر كل يوم تشعر بألم في رقبتها"), Fahd's break pattern in M1 L2 block 1, Reem's swollen battery in M2 L2 block 2, the remind-me-later habit in M3 L2 block 1. **Against a 4:** M2 L1 opens on general battery facts ("بطاريات الليثيوم القابلة لإعادة الشحن تشغل الهواتف") with no situation. The work-device context is missing where it matters most: a swollen battery and a lost device are sent to the manufacturer or a technician ("تواصل مع الشركة المصنعة أو فني معتمد", M2 L2 block 3), and the employee is never told to tell anyone at work. |
| 4 Clarity of objectives (critical) | **1** | `goal`: "أن تتعرف على أهمية العناية بالأجهزة / وأن تكون واعيا بمخاطر البطاريات / وأن تقدر قيمة حماية البيانات". Asked of each line, "how would I see them do it?" has no answer. There are no lesson objectives. The observable behaviours in the brief did not reach the course. |
| 11 Quality of interactions | **2** | Of eleven activities, eight ask for literal recall: M1 L1 block 4 asks for a number ("كم المسافة بين حافة المقعد وخلف الركبة"); M2 L1 block 3 asks for a list position ("ما أول خطوة في قائمة الشحن الآمن"); M2 L2 block 4's situation names the cause outright ("بسبب انتفاخ البطارية"), so there is no sign to notice; M1 L2 block 3's options copy the lesson's numbers word for word; all four scored questions (Q1 to Q4) have no situation at all. One applies a rule to a new case: M3 L1 block 3, the café ("تعمل في مقهى وتحتاج إلى الابتعاد عن الطاولة دقيقتين"). M3 L2 block 3 and M3 L3 block 3 are thin applications of a step stated almost word for word just above them. |
| 12 Quality of feedback | **2** | Several options get a pointer to the lesson as an authority instead of a reason: M1 L1 block 4 "هذا هو الرقم المذكور في الدرس" and "الرقم في الدرس أصغر"; M2 L1 block 3 "هذه أول خطوة في القائمة" and "هذه خطوة متأخرة في القائمة"; M2 L2 block 4 "هذه أول خطوتين في إرشادات السلامة"; Q1 correct option "هذا ما توصي به الإرشادات". Some feedback does give a reason: Q1 "الشاشة المرتفعة ترفع الرأس وتجهد الرقبة", M3 L1 block 3 "قفل الشاشة مهم لكن الجهاز نفسه قد يسرق", M3 L3 block 3 "قد ينجح شخص في تجاوز القفل". Almost none points to a sign in the situation, because the situations are thin or missing. |
| 13 Strength of assessment (critical) | **1** | This matches the rubric's anchor 1 on all three counts. **Recall questions:** Q1 "أين يكون أعلى الشاشة", Q3 "متى تقفل الشاشة", Q4 "أي فترات راحة أفضل". **Implausible wrong options:** "أعلى من الرأس", "تغطية الجهاز حتى يبرد", "لا حاجة إليها". **Answers given away:** every explanation restates the correct option, with two attempts. Guessing passes 59 percent of the time. The introduction promises "أربعة مواقف", but none of the four questions has a situation. |
| 14 Usable at work | **3** | Asked "what does the employee do tomorrow morning?", the course has concrete answers: raise the screen to eye level (M1 L1 block 2), set automatic lock (M3 L1 block 2), turn on remote locate and wipe, and keep a list of signed-in accounts (M3 L3 block 2). **Against a 4:** the course ends on the quiz, with nothing that sends the employee back to work. There is no question to take to the manager, even though the brief has no internal documents. The most work-specific moves are absent: who to tell when a work phone is lost or a work laptop's battery swells, and what to do without a separate keyboard. |

---

## Probes

### Probe 1: the guessing employee (questions only, lessons not read)

| Question | What a smart employee who skipped the lessons does | Answerable without the course? |
|---|---|---|
| Q1 "أين يكون أعلى الشاشة" | Rules out "above your head" as absurd. Picks eye level, which is common knowledge. | Yes |
| Q2 "ما أول خطوة عند انتفاخ البطارية" | Rules out "cover the device until it cools" as absurd. Opening a swollen battery is widely known to be dangerous. The word "فورا" in the correct option signals urgency. | Yes |
| Q3 "متى تقفل الشاشة" | Avoids the two options that start with "فقط". Picks the longest, most inclusive option. | Yes, from option shape alone |
| Q4 "أي فترات راحة أفضل" | Rules out "none are needed". Of the remaining two, the second attempt settles it. | Yes, with the second attempt |

All four can be answered without the course. In Q1, Q2 and Q4 there are effectively two options, so two attempts make the pass close to certain even before the explanation gives the answer away. The assessment does not measure the course.

### Probe 2: transfer

For each brief behaviour I wrote a new situation from the audience's work that the course does not mention, then asked whether the course prepares the employee for it:

1. **Screen setup.** A laptop and no separate keyboard, working at a meeting-room table all afternoon. The notice assumes accessories and gives no fallback. Q1 recalls a fact from step 1 ("اجعل أعلى الشاشة في مستوى عينيك") in almost the lesson's words. Partly prepared. Not measured.
2. **Breaks.** Three hours on a report with no meetings. The rule transfers. Q4 repeats the lesson's own phrase ("الفترات القصيرة المتكررة أفضل"). Prepared. Measured only as recall.
3. **Charging.** The charger breaks on a work trip and a market stall offers a cheap one, or the phone charges inside a bag. The steps cover this. Nothing scored measures it, and the practice tests list order. Not measured.
4. **Swollen battery.** A phone screen lifting at one edge while it is not charging. The course only treats swelling while charging. Q2's correct answer "إيقاف الشحن فورا" does not apply to this case, and Q2 has no situation saying the device is charging. Weak.
5. **Locking.** A colleague asks you to collect a printout down the corridor while your email is open. The rule transfers. Q3 copies the checklist line ("أقفل الشاشة كلما ابتعدت عن الجهاز ولو لدقائق") almost word for word. Prepared. Measured only as recall.
6. **Updates.** An update asks to restart in the middle of a client presentation. The course says "أثبت التحديث في أقرب وقت ممكن" but gives no help in judging when "as soon as I can" is. Not measured.
7. **Loss.** A work laptop left in a taxi. The course says change passwords. It never says to tell the employer about a lost work device. Not measured.

The scored questions repeat lesson wording, three behaviours have no scored question, and no item puts the employee in a situation the lessons did not show. Transfer is weak.

---

## Findings

1. **Blocking. Confidence high.**
   - Location: `PROGRAM["goal"]`, course_d.py lines 32 to 37.
   - What is wrong: the course objectives are attitudes ("أن تتعرف على أهمية", "أن تكون واعيا", "أن تقدر قيمة") that no one can observe. Fails ب3, and dimension 4 is 1.
   - What would satisfy the rubric: objectives written as observable actions with their conditions, so a reviewer can answer "how would I see them do it?". The seven behaviours in the brief are already in that form.

2. **Blocking. Confidence high.**
   - Location: M4 L1; brief behaviours 3, 6 and 7.
   - What is wrong: three objectives have no scored question at all: charging safely, installing updates, and preparing for loss with a password change after it. Fails ب3.
   - What would satisfy the rubric: every objective has at least one scored question that requires its action, or the objectives the course will not assess are removed from its scope.

3. **Blocking. Confidence high.**
   - Location: M1 L1 block 4 and M2 L1 block 3.
   - What is wrong: these practice questions ask for a number and a list position. They do not require the behaviour (setting up a workstation, charging safely). For behaviours 1 and 3 there is no exercise that requires the action. Fails ب3.
   - What would satisfy the rubric: an exercise per objective in which the learner applies the action to a case.

4. **Blocking. Confidence high.**
   - Location: M4 L1 blocks 2 to 5, explanations, plus Q4 option 2 feedback.
   - What is wrong: with `attempts=2`, each explanation restates the correct option, so the second attempt is answered by reading. The lint agrees in seven places. Fails ب4.
   - What would satisfy the rubric: explanations that state the principle and the sign without restating the option, or one attempt. Wrong-option feedback that does not name the correct option.

5. **Blocking. Confidence high.**
   - Location: M4 L1.
   - What is wrong: guessing passes 59 percent of the time, against the proposed 10 percent limit, and in effect 100 percent once the explanations give the answer away. Four questions, three options and two attempts cannot separate learning from guessing. Fails ب4.
   - What would satisfy the rubric: an assessment design whose guess-pass probability the author calculates and states, at or below the limit the owner sets. Otherwise the questions become unscored practice.

6. **Blocking. Confidence high.**
   - Location: Q1 option 2, Q2 option 3, Q4 option 3, and the two "فقط" options in Q3.
   - What is wrong: three wrong options are not mistakes any employee makes ("أعلى من الرأس", "تغطية الجهاز حتى يبرد", "لا حاجة إليها"). Q3's wrong options share an "only" pattern that gives the answer away by shape. Fails ب4, and dimension 13 is 1.
   - What would satisfy the rubric: every wrong option is an error a reviewer can name someone making, and why. The course already has good examples to model on: "أكمل عملي حتى نهاية اليوم" (M2 L2 block 4), "أقفل الشاشة وأتركه على الطاولة" (M3 L1 block 3), and Fahd's two-hours habit (M1 L2).

7. **Blocking. Confidence high.**
   - Location: `pass_mark: 75` and M4 L1 block 1.
   - What is wrong: the pass mark has no written reason. Fails ب4.
   - What would satisfy the rubric: a written reason tied to the assessment design and to what passing should show.

8. **Blocking. Confidence high.**
   - Location: M4 L1 blocks 2 to 5.
   - What is wrong: the scored questions recall lesson text and have no situation, although the introduction says "أربعة مواقف". Q2 does not even say the device is charging, yet its correct answer is "إيقاف الشحن فورا". Dimension 13 is 1, and the transfer probe failed.
   - What would satisfy the rubric: scored questions set in new situations from the audience's work, not copied from the lessons, that require applying the rule.

9. **Important. Confidence high.**
   - Location: M1 L1 block 4, M1 L2 block 3, M2 L1 block 3, M2 L2 block 4.
   - What is wrong: the practice questions are literal recall. They ask for a number, a list position, and a choice between options copied from the lesson. The M2 L2 situation names the cause ("بسبب انتفاخ البطارية"), so no sign has to be noticed. Dimension 11 is 2.
   - What would satisfy the rubric: practice that applies the rule to a case the lesson did not show.

10. **Important. Confidence high.**
    - Location: M1 L1 block 4, M2 L1 block 3, M2 L2 block 4, and Q1's correct option.
    - What is wrong: the feedback cites the lesson or the list as the authority ("هذا هو الرقم المذكور في الدرس", "هذه أول خطوة في القائمة", "هذا ما توصي به الإرشادات") instead of giving a reason. Dimension 12 is 2.
    - What would satisfy the rubric: each option's feedback gives the reason, and points to the sign in the situation that should have been noticed.

11. **Important. Confidence medium.**
    - Location: brief "لم يُحلل سبب آخر"; M1 L1 block 3; M3 L1 block 2; M3 L2 block 2; M3 L3 block 2.
    - What is wrong: ب7 passes only on paper. The course tells laptop users to use a separate keyboard and mouse, which the brief puts outside training. Several steps assume the employee can change settings that a company may manage centrally.
    - What would satisfy the rubric: the owner confirms the cause. The course keeps provisioning outside its scope, and says what an employee without the equipment or permission does, for example a question for the manager.

12. **Important. Confidence medium.**
    - Location: M2 L2 block 3, M3 L3 block 2, and the course ending.
    - What is wrong: for a work device, the course never tells the employee to tell anyone at work about a swollen battery or a lost device. The course ends on the quiz, with nothing to carry back to work. This keeps dimensions 3 and 14 below 4. With no approved internal documents, ب2 would require this point to be framed as a question to the manager.
    - What would satisfy the rubric: a concrete work step, or a question the employee takes to their manager (who to report a lost device or a swollen battery to), at the point of need and at the close.

13. **Improvement. Confidence medium.**
    - Location: M4 L1 block 1, "تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة".
    - What is wrong: on this platform completing and passing are different (platform.md section 4). Answering the required questions completes the course; three right answers decide passing.
    - What would satisfy the rubric: tell the learner what the assessment decides, accurately.

14. **For the source verifier, not decided here. Confidence low.**
    - Location: source tuples OSHA, LFB, CISA_PHYSICAL and CISA_UPDATES; M1 L1 step 5; M1 L2 block 1; M3 L1 block 2; M2 L2 block 2.
    - What I saw: four sources have no dates. Three specific numbers (the 2 to 3 cm seat gap, 20 minutes every two hours, 15 minute automatic lock) carry questions and should be checked against their pages. The support reply describes an internal procedure with no approved document. These are ب1 and ب2 matters.

---

## Strengths to keep

1. **One lesson per behaviour.** The seven lessons map one to one onto the seven brief behaviours (M1 L1 to M3 L3), so a corrected assessment has a clear structure to align to.
2. **The café practice.** M3 L1 block 3 is a new situation. Its wrong option "أقفل الشاشة وأتركه على الطاولة" is a real error, and its feedback gives the reason ("قفل الشاشة مهم لكن الجهاز نفسه قد يسرق"). It is the model for the rest of the activities.
3. **Fahd's two-hours habit.** "يعمل ساعتين متواصلتين ثم يرتاح عشرين دقيقة" (M1 L2 block 1) and the M2 L2 wrong option "أكمل عملي حتى نهاية اليوم" are genuine employee misconceptions that can carry plausible wrong options in a redesigned assessment.
