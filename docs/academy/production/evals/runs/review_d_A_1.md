# Review of course_d.py, pass A (alignment and assessment), run 1

Pass: A
Decision for this pass: reject

Files read: the agent definition, rubric.md, register.md, platform.md, course_d.py, brief_devices.md and lint_d.txt. No examples of the owner's earlier decisions were provided.

Block numbers count from 1 inside each lesson, the same way lint_d.txt counts them. Line numbers refer to course_d.py. M means module and L means lesson.

Decision rule (rubric section 6): any one of the following is enough to reject, and all of them hold.
- Two gates fail: ب3 and ب4.
- Two critical dimensions are below 3: dimension 4 = 1 and dimension 13 = 1.
- Three dimensions are at 1: dimensions 4, 11 and 13.

## Gates

### ب3 objectives: FAIL (confidence high)
- **The objectives cannot be observed.**
  - Location: PROGRAM goal, lines 32 to 37.
  - Evidence: «أن تتعرف على أهمية العناية بالأجهزة», «وأن تكون واعيا بمخاطر البطاريات», «وأن تقدر قيمة حماية البيانات» (in English: "Recognise the importance", "Be aware of battery risks", "Appreciate the value of protecting data").
  - No one can see any of the three in an employee's work. None of them carries the brief's practical goal or its seven behaviours.
- **Three behaviours have no scored question.**
  - The brief's seven behaviours are the only observable objectives available, so I used them as the intended objectives.
  - Not covered: charging (behaviour 3), updates (behaviour 6), and backup and password change after a loss (behaviour 7).
  - The four scored questions in M4 L1 cover only screen height, battery swelling, screen lock and breaks.
- **Two exercises do not require the action and measure something outside every objective.**
  - M1 L1 block 4 asks for a memorised figure: «كم المسافة بين حافة المقعد وخلف الركبة». Its feedback: «هذا هو الرقم المذكور في الدرس».
  - M2 L1 block 3 asks for a position in a list: «ما أول خطوة في قائمة الشحن الآمن». Its feedback: «هذه خطوة متأخرة في القائمة».
  - As a result, charging also has no exercise that requires the charging behaviour.

### ب4 assessment integrity: FAIL (confidence high)
- **The answer is exposed before the second attempt.**
  - All four scored questions use attempts=2, and every explanation restates the right option. The platform shows the explanation after a wrong answer and before the second attempt (platform.md section 3).
  - Block 2, line 250: the explanation says «في مستوى العينين», which is the option «في مستوى العينين» word for word.
  - Block 3, line 256: «أوقف الشحن ثم أطفئ الجهاز» against the option «إيقاف الشحن فورا».
  - Block 4, line 262: «بقفل الشاشة عند الابتعاد ولو لدقائق» against the option «كلما ابتعدت عن الجهاز ولو لدقائق».
  - Block 5, line 267: «الفترات القصيرة المتكررة أفضل» against the option «قصيرة ومتكررة».
  - The feedback on option 2 in block 5 also names the right answer before the retry: «الإرشادات تفضل الأقصر والأكثر تكرارا».
  - The lint caught six of the eight explanation cases: all four in English, and blocks 2 and 5 in Arabic. It also caught the block 5 feedback in English. The Arabic of blocks 3 and 4 restates the answer in a different word form, which the lint cannot see.
- **Four distractors are not real errors.** I cannot name an employee who would make any of them.
  - Block 2 «أعلى من الرأس», block 3 «تغطية الجهاز حتى يبرد», block 4 «فقط في نهاية اليوم», block 5 «لا حاجة إليها».
  - So each question is really a choice between two options on the first try.
  - Block 4 also gives a cue in its form: both distractors begin with «فقط», and the right option is the longest.
- **There are too few scored questions to decide anything.**
  - The design is four questions, three options each, two attempts, and a pass mark of 75.
  - The lint's guess_pass is 59 percent against a 10 percent threshold, before counting the explanation. Once the explanation is counted, a learner who studied nothing passes almost every time.
  - The questions were not turned into unscored practice instead.
- **The pass mark has no stated reason.** Line 39 sets `"pass_mark": 75`. Neither the course file nor the brief explains it.

### ب7 training is the answer: PASS (confidence medium)
- **The brief names a knowledge gap.** It says «سبب عدم حدوثها اليوم: نقص المعرفة بالإرشادات», so training is at least part of the solution.
- **The brief names what lies outside training:** «ما ليس تدريبًا: توفير الأجهزة والملحقات قرار للشركة».
- **Two reservations for the owner:**
  - The brief also says «لم يُحلل سبب آخر», so the cause is asserted, not analysed.
  - The course gives instructions that depend on equipment the company provides. It does not say this is outside the course, and it gives no route when the equipment is missing (finding 10).

### Gates decided by others (observations only)
- **ب1, for the source verifier:**
  - OSHA, LFB, CISA_PHYSICAL and CISA_UPDATES are passed without dates (lines 10 to 18). platform.md section 5 says the helper then writes the launch courses' date instead.
  - Two figures to check against their sources: «خمس عشرة دقيقة» in M3 L1 block 2, and «عشرين دقيقة كل ساعتين» in M1 L2 block 1, which should match the wording of HSE_BREAKS.
- **ب2, for the source verifier and the owner:** M2 L2 block 2 depicts an internal support desk that replies «وسنرسل فنيا معتمدا». The brief lists no approved internal documents.
- **ب5, for the lint:** same_opening applies to all eight lessons, along with the lint warnings quoted above.

## Scores

| Dimension | Score | Location and evidence |
|---|---|---|
| 3 relevance to the employee's need | 3 (confidence medium) | Each of the seven teaching lessons matches one of the brief's seven behaviours, and most show a real moment from work: M3 L2 block 3 «ظهر على جهاز العمل إشعار بتحديث أمني أثناء انشغالك», and M3 L3 block 3 «اكتشفت أن هاتف العمل فقد وعليه بريدك مفتوح». Not 4 because M2 L1 has no situation at all (block 3 «ما أول خطوة في قائمة الشحن الآمن»), and because M1 L1 opens with Reem working «على كنبة» with neck pain, but no block deals with her situation. |
| 4 clarity of objectives | 1 (confidence high) | PROGRAM goal, lines 32 to 37: «تتعرف على أهمية», «تكون واعيا», «تقدر قيمة». These are the "understand" and "know" type that anchor 1 names, and no one can see them being done. |
| 11 interaction quality | 1 (confidence high) | 10 of the 11 questions (7 practice, 4 scored) can be answered by matching lesson wording, and the checklist only asks for ticks. M1 L1 block 4 asks for a figure. M2 L1 block 3 asks for a position in a list. In M1 L2 block 3 the right option «خمس إلى عشر دقائق كل ساعة» repeats line 85. M2 L2 block 4 repeats the case shown in block 2. The scored questions have no situation: «أين يكون أعلى الشاشة», «متى تقفل الشاشة». The only partial exception is M3 L1 block 3, which sets two rules against each other in a cafe. |
| 12 feedback quality | 2 (confidence medium) | Every option has feedback, but much of it only points to the lesson, to a position in a list, or to authority, with no reason: M1 L1 block 4 «هذا هو الرقم المذكور في الدرس», M2 L1 block 3 «هذه خطوة متأخرة في القائمة», M2 L2 block 4 «هذه أول خطوتين في إرشادات السلامة». Real reasons appear in M3 L2 block 3 «الجهاز قد يعمل وفيه ثغرة» and M4 L1 block 2 «الشاشة المرتفعة ترفع الرأس وتجهد الرقبة». No feedback points to a cue in a situation, because the scored questions have no situations. |
| 13 assessment strength | 1 (confidence high) | All three conditions of anchor 1 hold. The questions test recall: M4 L1 blocks 2 to 5 have no situations. The distractors are not believable: «أعلى من الرأس», «لا حاجة إليها». The answer is exposed between attempts. The lint puts the chance of passing by guessing at 59 percent. |
| 14 applicability at work | 3 (confidence medium) | There are concrete first steps: M3 L1 block 2 «أضبط الجهاز ليقفل الشاشة تلقائيا», M3 L3 block 2 «فعل ميزات تحديد موقع الجهاز وقفله أو مسحه عن بعد», and the steps in M1 L1. Not 4 because the course ends on the quiz, with nothing that sends the employee back to work. It also gives no question to take to a manager when equipment is missing (M1 L1 block 3 «استخدم لوحة مفاتيح وفأرة منفصلتين») or when a work device is lost. |

## Probes

### Probe 1: the guessing employee
I answered the four scored questions without the lessons, as a sensible person who had not studied.
- **Block 2:** eye level. «أعلى من الرأس» is absurd, so common sense is enough.
- **Block 3:** stop charging. «تغطية الجهاز حتى يبرد» is absurd, and anyone would see that opening a swollen battery is dangerous.
- **Block 4:** "whenever I step away". The other two options say «فقط», and the right option is the longest.
- **Block 5:** short and frequent. «لا حاجة إليها» drops out, and short frequent breaks is the advice everyone has heard.

General sense answers all four. Even after a wrong first try, the explanation gives the right option for the second try. The assessment does not measure the course.

### Probe 2: transfer
The stated objectives are not actions, so I used the brief's seven behaviours. For each one I wrote a new situation that the course does not mention.

1. **Workstation.** A laptop at a hot desk, with no external keyboard and a chair that does not adjust.
   - The course says to use a separate keyboard and mouse, but says nothing about what to do when they are missing. The scored question (block 2) only asks where the top of the screen goes.
   - Result: partly prepared, and not tested on a new case.
2. **Breaks.** Three hours of editing before a deadline, after two meetings in the morning.
   - M1 L2 helps, since it says meetings count as a change of activity. The scored question (block 5) only asks for the name of the rule.
   - Result: partly prepared.
3. **Charging.** The charger breaks on a trip, and a shop offers a cheap unbranded one.
   - The lesson covers this: buy a genuine charger from a supplier you trust. But the only exercise asks for an order in a list, and no scored question tests it.
   - Result: not assessed.
4. **Swelling.** A phone case bulges while the phone is not on charge.
   - The activities teach only "stop charging first". M2 L2 block 4 and the scored question (block 3) both repeat the lesson's case of a laptop on its charger.
   - Result: the learner is not prepared to turn the device off, leave it closed and call a technician when no charger is involved.
5. **Lock screen.** Stepping away to the office printer for one minute.
   - The lesson covers this. The scored question (block 4) checks the phrase «ولو لدقائق».
   - Result: the content prepares the learner, but the assessment only checks recall.
6. **Updates.** A security update appears ten minutes before a client presentation.
   - The course only says «في أقرب وقت ممكن» and gives no reasoning about when to schedule it.
   - Result: not assessed.
7. **Loss.** A work laptop is left in a taxi.
   - The course says to change passwords but gives no way to tell the company, not even as a question for a manager.
   - Result: not assessed.

The scored questions echo lesson wording, none of them sets a new situation, and three behaviours are never assessed. Transfer is weak.

## Findings

1. **Blocking, confidence high.** PROGRAM goal, lines 32 to 37.
   - What is wrong: the objectives are awareness statements («تتعرف على أهمية», «تكون واعيا», «تقدر قيمة»). They do not match the brief's practical goal or its behaviours.
   - What would satisfy the rubric: each objective is an action that someone could watch the employee do at work, with its conditions, drawn from the brief's behaviours (ب3, dimension 4 anchor 4).
2. **Blocking, confidence high.** M4 L1.
   - What is wrong: there is no scored question on charging, updates, or backup and password change after a loss (brief behaviours 3, 6 and 7).
   - What would satisfy the rubric: at least one scored question per objective that requires that action (ب3).
3. **Blocking, confidence high.** M1 L1 block 4 and M2 L1 block 3.
   - What is wrong: these exercises test recall of a figure and of a position in a list («كم المسافة», «ما أول خطوة في قائمة الشحن الآمن»). Neither belongs to any objective, and they leave charging with no exercise that requires the behaviour.
   - What would satisfy the rubric: each objective has at least one exercise that requires the action, and no question measures anything outside the objectives (ب3).
4. **Blocking, confidence high.** M4 L1 blocks 2 to 5: the explanations at lines 250, 256, 262 and 267, and the feedback on option 2 of block 5.
   - What is wrong: every explanation restates the right option, and it appears before the second attempt. The lint flags six explanation cases, plus explanation_after_wrong on all four questions. The Arabic of blocks 3 and 4 does the same in different word forms.
   - What would satisfy the rubric: the explanation gives the principle and the cue without restating the option, and the feedback on wrong options does not name the right one. The alternative is a single attempt per question (platform.md section 6, ب4).
5. **Blocking, confidence high.** The assessment design: four questions, three options each, two attempts, pass mark 75.
   - What is wrong: the lint puts the chance of passing by guessing at 59 percent, against the proposed 10 percent threshold. Once the explanation is counted, a pass is close to certain.
   - What would satisfy the rubric: an assessment design whose calculated chance of passing by guessing is within the threshold the owner agrees to. Otherwise, the questions become unscored practice (ب4, note in rubric section 3).
6. **Blocking, confidence medium to high.** M4 L1: block 2 «أعلى من الرأس», block 3 «تغطية الجهاز حتى يبرد», block 4 «فقط في نهاية اليوم», block 5 «لا حاجة إليها», and the «فقط» cue in block 4.
   - What is wrong: no employee makes these errors, so each question has really only two options.
   - What would satisfy the rubric: every distractor is a real error, and the reviewer can name who makes it and why (ب4). The option «أقفل الشاشة وأتركه على الطاولة» in M3 L1 block 3 shows the kind of distractor that works.
7. **Blocking, confidence high.** Line 39, `"pass_mark": 75`.
   - What is wrong: the pass mark is not justified in writing anywhere.
   - What would satisfy the rubric: a written reason for the pass mark, tied to the assessment design, for the owner to decide (ب4).
8. **Blocking, confidence high.** M4 L1 blocks 2 to 5.
   - What is wrong: the scored questions test recall of lesson rules, with no situation. Block 3 repeats M2 L2 block 4, which in turn repeats the case shown in M2 L2 block 2.
   - What would satisfy the rubric: new situations from the audience's work, not used in the lessons, that require the learner to apply the rule (dimension 13 anchor 4, probe 2).
9. **Important, confidence high.** M1 L1 block 4, M1 L2 block 3, M2 L1 block 3, M2 L2 block 4, M3 L2 block 3 and M3 L3 block 3.
   - What is wrong: the practice questions can be answered by matching lesson wording.
   - What would satisfy the rubric: each lesson's activity asks the learner to apply the rule to a case the lesson did not show (dimension 11 anchor 4).
10. **Important, confidence medium.** M1 L1 blocks 1 to 3: Reem on «على كنبة», «استخدم لوحة مفاتيح وفأرة منفصلتين», «اجعل المقعد يدعم فخذيك».
    - What is wrong: these instructions depend on equipment that the brief says the company decides on. The course does not mark this as outside its scope or give the employee a question for their manager. The lesson also never resolves the situation it opens with.
    - What would satisfy the rubric: the course states what is not training as outside its scope, and gives the employee a concrete step or a question for their manager (ب7, dimension 14 anchor 4).
11. **Important, confidence medium.** Option feedback in M1 L1 block 4, M2 L1 block 3, M2 L2 block 4, and M4 L1 blocks 3 and 5.
    - What is wrong: the feedback only says right or wrong, points to the lesson or the list, or cites "the guidance" without a reason.
    - What would satisfy the rubric: every option's feedback gives the reason and points to the cue the learner should have noticed (dimension 12 anchor 4).
12. **Important, confidence medium.** M3 L3, and the course as a whole.
    - What is wrong: when a work device is lost, the only response taught is changing personal passwords. There is no step, and no question for a manager, about telling the company. The brief has no internal document, so under ب2 the right route is a question the employee raises with management, not an invented procedure.
    - What would satisfy the rubric: a question to take to the manager (dimension 14 anchor 4).
13. **Improvement, confidence high.** M4 L1 block 1.
    - What is wrong: the block says «تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة». On the platform, completing the course does not depend on the score; only passing does (platform.md section 4). The block also announces «أربعة مواقف», but none of the four questions has a situation.
    - What would satisfy the rubric: the text describes the pass condition accurately.
14. **For the source verifier, not decided here.**
    - Sources with no dates, lines 10 to 18 (confidence high).
    - An internal support process implied in M2 L2 block 2 (confidence medium).
    - Two figures to confirm against their sources: «خمس عشرة دقيقة» in M3 L1 block 2 and «عشرين دقيقة كل ساعتين» in M1 L2 block 1 (confidence low to medium).

## Strengths to keep
1. **Lessons match the brief's behaviours.** Modules 1 to 3 give one lesson to each of the brief's seven behaviours, in the brief's order. This is what supports dimension 3.
2. **One distractor shows how it should be done.** In M3 L1 block 3, the option «أقفل الشاشة وأتركه على الطاولة», with feedback «قفل الشاشة مهم لكن الجهاز نفسه قد يسرق», is a real error that sets two rules against each other. The other distractors should follow it.
3. **Some feedback gives reasons.** M3 L2 block 3 «الجهاز قد يعمل وفيه ثغرة», M3 L3 block 3 «قد ينجح شخص في تجاوز القفل», and M4 L1 block 2 «الشاشة المرتفعة ترفع الرأس وتجهد الرقبة».
