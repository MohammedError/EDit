# Review 1, pass B (experience and language): AI at Work, version 3

Independent course reviewer, 25 December 2026, read only on the course. Course file
`docs/academy/programs/ai_at_work_v3.py`. I applied the rubric, the editor's checklist in
`../../refoundation/research/learning-and-editorial.md` (E3, with C6 and Part D), and the machine tells in
`../../refoundation/research/content-audit.md` appendix 2. I read the Arabic and the English separately. I also read the
platform code that decides what a learner sees: `apps/courses/views.py`, functions `mark_reveals` and `mark_shape`.
The writer's notes in this folder were not opened before both passes were finished.

How locations are written: lesson 1 to 7 in course order, and B is the block within the lesson, counted from 1 with
sources included, as in `review-1-A.md`.

Pass: B
Decision for this pass: **accept**
Rule: rubric section 6, accept. Gate ب6 passes and no dimension of this pass is below 3. These dimensions are advisory
in any case (rule 2). Findings 1 and 2 are the ones worth fixing before the owner reads the course.

## Gate

| Gate | Result | Location and evidence |
|---|---|---|
| ب6 safety and privacy | pass | There is no real personal data. The one customer name is fictional and carries no numbers: lesson 2 B2 «لخص شكوى العميل محمد العتيبي مع رقم هويته ورقم جواله». Vendor data statements carry the vendor and the page date (lesson 2 B5, and ت7 C). The guidance is safe if applied: careful-looking half-measures are wrong answers (lesson 2 B7 B, ت7 C, the temporary chat), and so is over-caution (ت2 B, ت8 A). One point for the owner, not a failure. Lesson 2 B1 to B3 model a colleague who sends an anonymised complaint to «أداة مجانية على الإنترنت لم تعتمدها الشركة». That is consistent with ذ4, whose rule is about restricted data, and lesson 2 B5 item 3 sends the tool question to management. Whether the company allows any unapproved tool at all is gaps F1 and G5. |

## Scores

| Dim | Score | Location and quoted evidence |
|---|---|---|
| 5 Sequencing | 4 | Each lesson uses what came before it. Lesson 1 B7 applies the B5 questions: «فبقي السؤال الأول». Lesson 3 B3 Source «إن كان مسموحا بإدخاله فيها» uses lesson 2. Lesson 5's own scene «والرقم القادم سيمر على جدول المبيعات قبل أن يخرج» uses lesson 4. Support fades inside lessons: lesson 3 goes from the worked request (B2) to the missing part (B4) to your own page alone (B5). Lesson 6 interleaves ذ6 and ذ4, ذ3 and ذ5, and says why in B1: «في العمل لا يأتي الموقف ومعه اسم الدرس». |
| 6 Quality of explanation | 3 | Most parts carry one idea with a worked case. Lesson 2 B2 and B3 show the rewrite. Lesson 3 B2 and B3 show the request and its four parts. Lesson 4 B4 packs four ideas into six long lines: invented references, the 2023 figures, over-trust with time pressure, and bias and language. Lesson 5 B4 and B5 go back to exposition after the scenario (finding 2). |
| 7 Realism of examples | 3 | Small, believable details: «قبل نهاية الدوام», «تأخرت شحنته ثلاثة أيام بسبب الجمارك», «كان الرقم على بعد ساعة من عرض أمام الإدارة», «فتحت جدول المبيعات لعمل آخر», «مديرك وثلاثة من زملائك». None comes from the owner. A 4 needs the owner to confirm that they ring true. |
| 8 Creative distinction (serves the goal) | 4 | Each lesson has a personality chosen for its objective, as in learning-and-editorial E2: discovery sequence (lesson 1, replace a belief), workshop (lesson 2, produce a safe request), working model (lesson 3), investigation (lesson 4), decision path with a branching scenario (lesson 5, the right move against a tempting one), and mixed review (lesson 6). The banned habits are absent. No lesson opens on exposition, no shape repeats (lint silent), and the right option is not the longest (lint silent). The novelty serves the goal: predictions come before reveals in lessons 1, 2 and 4, and consequences come before coaching in lesson 5. |
| 9 Quality of experience | 3 | Each part builds toward the work, and lesson 6 closes on the questions for management: «فاسأل عنه قبل أن تحتاجه / لا بعد أن يخرج الطلب أو التقرير». Lessons 2 and 4 come back to their opening case: «ولم يحتج أن تعرف لمن حدث», «الرقم لم يدخل العرض». Two weaknesses lower this to 3. Four closings wait behind optional practices, two of them behind an unrelated one (finding 1). Lesson 5 ends on a research line and a moral (finding 2). |
| 10 Learner engagement | 4 | Thinking is asked for in every lesson, often before the explanation. Lesson 1 B2 asks «لماذا أصاب من معه الأداة أقل في رأيك» before the reason. In lesson 2 B2 the learner takes the identifiers out. Lesson 4 B2 asks for the first step before the ending. Lesson 5 is a two-step scenario with five endings. |
| 15 No filler or repetition | 3 | Most blocks pass deletion. About six lines do not (probe 3 and finding 3). |
| 16 Fitness of language | 3 | The Arabic mostly reads as a colleague talking, for example «فقد يأتيه اعتذار أطول أو أجف من أن يرسله» and «ويصد من لا تستبعدهم الوظيفة». The English is mostly natural, for example "wants a polite reply out before she goes home" and "too long or too stiff to send". Stiff spots and calques remain in both languages (findings 4 to 6). |

## Probe 3, deletion

I asked of each element: if it went, which objective would suffer?
- **Lesson 1.** These stay: B1, B2, B5 to B8, and B3 lines 1 to 3.
  - B3 line 4 (the 60 percent) repeats B2 option C's feedback. It stays, because only someone who chose C saw that
    feedback.
  - **B4 line 1 fails:** it is B2's right-option feedback again, almost word for word.
  - B9 is the fourth statement that the consultants followed the tool, after B2, B4 and B8 C. It is acceptable as a
    return to the opening, if B4 line 1 goes.
- **Lesson 2.** Everything stays. B5 is depth that belongs in details, and it is in details.
- **Lesson 3.** Everything stays.
- **Lesson 4.** B4 line 4 stays for over-trust. Its time-pressure half is repeated in lesson 5, so keep it once.
- **Lesson 5.**
  - **B4 line 1 (the judges) fails:** it is an appeal to authority that changes nothing the employee does. Lines 2 and 3
    stay, because they carry the disclosure question.
  - B5 lines 1 and 2 give a reason, but a weak one.
  - **B5 line 3 fails:** «ومعرفتك بأن اسمك على العمل تحميك قبل أن تحاسبك» is a moral.
  - **The deflect scene's line 3 fails:** it repeats lesson 4 B4.
- **Lesson 6.** Everything stays. B1 earns its place by naming why the cases are mixed.
- **Lesson 7.** The intro stays.

## Does this version fix the complaint that the course read as mechanical and machine written?

**Mostly yes in lessons 1 to 6. Not yet in the second half of lesson 5, and only partly in the assessment.**

What changed for the better:
- **Every teaching lesson now opens on a moment, not a definition:**
  - Lesson 1: «مع الأداة نفسها صار المستشارون أسرع وأجود في نوع من المهام وأكثر خطأ في نوع آخر».
  - Lesson 2: «ثم توقفت قبل أن ترسله».
  - Lesson 3: «فجاءتك صفحة رسمية تصلح لأي موظف في أي شركة».
  - Lesson 4: «كان الرقم على بعد ساعة من عرض أمام الإدارة».
  - Lesson 5: «التقرير خرج أمس باسمك».
- **The lines carry action and turn on connectives:** «فتحت التقرير فلم تجد الرقم وبحثت عن الدراسة فلم تجد لها أثرا /
  فحذفت الرقم والمرجع ... / ودخلت العرض بما تستطيع أن تدافع عنه».
- **Practice prompts are specific instead of «ماذا تفعل»:** «ما مصير هذا الإعلان», «أي أجزاء الطلب تحذفها», «ما الذي
  ينقص طلبه».
- **Vendor citations moved out of the reading line** into details (lesson 2 B5, lesson 3 B3).
- **The scenario puts the consequence first:** «يمر يومان ولا يسأل أحد», then «وقد بناها على رقم المبيعات الذي في
  تقريرك».

Read as a native Arabic reader, lessons 1 to 4 sound written by a person. The English reads as its own text rather
than a translation, apart from the spots in findings 4 and 6.

What still reads as machine made:
- **Lesson 5 after the scenario** reverts to authority-first lines and a closing moral (finding 2).
- **Verbatim echoes** sit inside one page and across lessons (finding 3).
- **A trailing "and not Y"** appears about eleven times in the English (finding 4).
- **The assessment** keeps six «ماذا تفعل» stems and terse "X does not Y" feedback (finding 7). That is accepted for
  integrity, but the owner should know the rhythm is still there.

## Findings

1. **Important. Confidence high. Dimension 9.** Four lesson closings are reveals: lesson 1 B9, lesson 2 B8, lesson 3 B6
   and lesson 4 B6.
   - **What the platform does with them:**
     - A reveal waits, hidden, for the practice question just before it (`mark_reveals`).
     - Practice questions are optional, and the page shows no sign that something is waiting.
     - `mark_shape` gives the closing emphasis ("the idea to keep") only to text that is always shown. So lessons 1 to 4
       have no closing set apart, while lesson 5's closing emphasis falls on B5, the research line and the moral.
   - **Two closings wait on an unrelated practice:**
     - Lesson 1 B9 («فقبل أي مهمة اسأل هل أستطيع أن أتحقق مما سيأتيني») closes B7's theme but waits for B8, the
       contract view.
     - Lesson 4 B6 («الرقم لم يدخل العرض») closes the figure story of B1 to B3 but waits for B5, the job ad. It
       appears under the ad's feedback as a non sequitur.
   - These closings pay off no prediction. Editor's checklist 8 says no interaction exists only to reveal text that
     could simply be shown.
   - **Fix:** make lesson 1 B9, lesson 2 B8, lesson 3 B6 and lesson 4 B6 plain text (`reveal=False`). Keep the reveals
     that pay off a prediction: lesson 1 B3 and B4, lesson 2 B3, lesson 4 B3.

2. **Important. Confidence medium. Dimensions 6 and 9.** Lesson 5 falls back into citation-led exposition after its
   scenario, and it ends on a moral.
   - B4 opens «حتى القضاة في إنجلترا وويلز تذكرهم إرشاداتهم» / "Even judges in England and Wales are reminded by their
     AI guidance".
   - B5 opens «راجع باحثون 74 دراسة» and ends «ومعرفتك بأن اسمك على العمل تحميك قبل أن تحاسبك» / "Knowing your name is
     on the work protects you before it ever holds you to account".
   - These are the tells of authority-first sentences (content audit, appendix 2) and of a moral line closing a block
     (editorial C6, end pass). Because of finding 1's code path, this is also the closing the page sets apart.
   - **Fix:**
     - Cut B5 line 3.
     - Move the judges line and the 74 studies into a details item.
     - End the lesson on B3's action, or on the disclosure question for management (B4 lines 2 and 3).

3. **Improvement. Confidence high. Dimension 15.** Verbatim echoes.
   - **Lesson 1 B2 to B4:**
     - B4 line 1 «فالذي أوقعهم الاعتماد الزائد على ناتج الأداة لا الجهل بالمهمة» follows B2's right-option feedback
       «السبب الاعتماد الزائد على ناتج الأداة لا الجهل بالمهمة».
     - B4's last line «ولهذا تبدأ كل مهمة بثلاثة أسئلة» runs straight into B5 «ثلاثة أسئلة قبل أن تعطي الأداة أي
       مهمة».
   - **Lesson 4 and lesson 5:** the time-pressure qualifier appears in lesson 4 B4 line 4 and again in lesson 5's
     deflect scene.
   - **Fix:**
     - Open lesson 1 B4 on its new point («والاعتماد عليها سهل»).
     - Make B5's first line carry no repeat, or cut it.
     - Keep the time-pressure point once, in the deflect scene where the story earns it.

4. **Improvement. Confidence medium. Dimension 16, English.** Negative parallelism. A trailing "and not Y" appears
   about eleven times in the English:
   - "and not a lack of knowledge" (twice)
   - "and not where it ends"
   - "and not from someone else"
   - "and not in the name of the tool"
   - "and not for whoever uses it"
   - "and not one to guess"
   - "And not only when someone asks"
   - "And not after the request or the report has gone out"
   - "and not errors in the content"

   In Arabic the «X لا Y» form is natural, and «فأول ناتج بداية الحوار لا نهايته» is the course's best line. In English
   the repeated trailing form reads as translated.
   - **Fix:** keep it where it carries the point, for example "where the conversation starts and not where it ends".
     Elsewhere state the positive alone, for example "Your manager heard about the mistake from you first", or
     "Approving a tool is a decision for the company".

5. **Improvement. Confidence medium. Dimension 16, Arabic.**
   - (a) «يعرف بالعميل» and «ما يعرف بالعميل يخرج» (lesson 2 B2 feedback and explanation), and «يعرف بالشخص» (B4
     line 2). Without tashkeel these read first as «ما يُعرف بـ», "what is known as". Editor's checklist 10 says no word
     should be ambiguous without tashkeel. Use «يدل على», as option B's feedback in the same block already does.
   - (b) «القاعدة في هذا الافتراض» in lesson 6 B4 options A and B is stiff. Write «وهذا ما تطلبه القاعدة هنا».
   - (c) The person switches in lesson 4 B2. The situation says «والتقرير نفسه عندها», but the right feedback says
     «والتقرير بين يديك».
   - (d) Lesson 1 B3 «فقرأت الأداة الأرقام الظاهرة صحيحة» is clearer as «قرأت الأداة الأرقام الظاهرة قراءة صحيحة».

6. **Improvement. Confidence medium. Dimension 16, English.**
   - Lesson 4 B4: "time pressure and a heavy workload are among what make it worse" is a calque of «ومما يزيد ذلك».
   - Lesson 7 B1: "If you stop at seven" reads as choosing to stop. Write "If you get seven right".
   - Lesson 2 B7: "What is your call on the table" is unclear. Write "What do you decide about the table".
   - Possessive workarounds that could be rebuilt: lesson 1 B8 "a contract for a colleague", lesson 1 B2 "the analysis
     from the tool".

7. **Improvement. Confidence high. Dimension 16 (advisory).** In the assessment, six of ten stems are still «ماذا
   تفعل», and much wrong-option feedback is the bare "X does not Y" form, for example «اتفاق أداتين لا يعني أن الترجمة
   صحيحة». Both are deliberate: neutral stems, and feedback that names only its own flaw. Neither is to be changed
   without the retake-path check (see `review-1-A.md` finding 3). Report it to the owner as the place where the old
   rhythm remains.

8. **Improvement. Confidence low. Dimension 9.** The summary «يرافقك سؤال واحد / هل أستطيع أن أتحقق من هذا» promises
   one question. Lesson 1 B5 gives three, and lesson 2 turns on the second, «هل البيانات مسموح بها». It works as a hook,
   but it under-sells the data rule, which carries the highest risk.
   - **Fix:** name the three moments without promising a single question, or keep it knowingly.

9. **Improvement. Confidence medium. Editor's checklist 9.** Some lines will wrap mid-phrase on a phone:
   - lesson 5 B4 line 1 (about 100 characters)
   - lesson 4 B4 lines 2 and 4
   - lesson 1 B5 line 4

   Split each into two sentences joined by a connective.

10. **Owner question. Confidence high. Dimension 15.** Length.
    - The teaching lessons grew from 1421 Arabic words in version 2 to 2370:
      - lesson 1 from 321 to 542
      - lesson 2 from 255 to 477
      - lesson 5 from 113 to 353
    - The whole course is 3298 Arabic words against 3703 in version 1, so it still meets the brief's «أقصر من الإصدار
      الأول».
    - Most of the growth is activity (reveals, the workshop, the scenario), not exposition.
    - This is owner question 4: does the audience need all of it?

## Strengths to keep

1. The openings. All six teaching lessons start on a moment with a stake. The best is lesson 4 B1 «كان الرقم على بعد
   ساعة من عرض أمام الإدارة», paid off in B3 «ودخلت العرض بما تستطيع أن تدافع عنه».
2. The lesson 5 scenario. Errors are recoverable, consequences come first, the coaching is in the endings, and the blame
   path ends on a fair question: «من راجع الرقم قبل أن يخرج التقرير».
3. Lesson 2's arc from the stopped request to «الرد المهذب احتاج أن تعرف الأداة ما حدث / ولم يحتج أن تعرف لمن حدث».

## Checked in the writer's notes after both passes

- `design.md` says the closings are meant as reveals ("Reveal after the last decision") and that there are eight reveal
  paragraphs, each after a practice question.
- This confirms that finding 1 is a design choice, not a slip. It brings no new evidence against the finding, because
  the code still hides these closings from anyone who skips the optional practice, and still removes the closing
  emphasis from lessons 1 to 4.
- Finding 1 and the decision of this pass stand.
