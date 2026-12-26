# Review 1, pass A (alignment and assessment): AI at Work, version 3

Independent course reviewer, 25 December 2026, read only on the course. Course file
`docs/academy/programs/ai_at_work_v3.py`. Brief and evidence pack in `../ai-at-work-v2/` (`brief.md`, `sources.md`).
Scored items compared with `docs/academy/programs/ai_at_work_v2.py`. The writer's notes in this folder were not
opened before both passes were finished. The section at the end records what was checked in them afterwards.

How locations are written: lesson 1 to 7 in course order (1 Does this task suit the tool, 2 What stays out of the
tool, 3 Ask clearly then follow up, 4 Check before you use it, 5 Your name on the work, 6 Review before the
assessment, 7 Assessment). B is the block within the lesson, counted from 1 with sources included. ت1 to ت10 are
lesson 7 B2 to B11.

Pass: A
Decision for this pass: **accept**
Rule: rubric section 6, accept. Gates ب3, ب4 and ب7 pass. The critical dimensions in this pass (3, 4, 13) are at 3 or
above. No dimension is at 1, and no non-critical dimension is at 2. Dimension 1 and gates ب1 and ب2 belong to the
source verifier. The points in their direction (findings 2 and 4) must be settled there before the course goes to the
owner.

## Lint

`C:\Projects\EDit\.venv\Scripts\python.exe docs/academy/programs/lint.py ai_at_work_v3`, run from the repository root:
0 errors, 0 warnings, 10 notes, exit 0.
- guess_pass: 2 percent with the near-mark retake, limit 10.
- no_image.
- shared_phrases with ai_at_work_v2: 709 Arabic and 1256 English six-word phrases. This is expected, because the
  scored items are carried over.
- shared_phrases with other courses are small: "what do you do with the", "in the name of the company".

## Scored items against version 2

I diffed lesson 7 B2 to B11 against `ai_at_work_v2.py` lines 334 to 441. Every situation, option, option feedback,
explanation, attempt count (`attempts=1`), cue and option order is identical. Only three prompts changed:

| Item | Version 2 | Version 3 |
|---|---|---|
| ت2 | «ماذا تفعل» / "What do you do" | «كيف تتعامل مع الطلب» / "How do you handle the request" |
| ت9 | «ماذا تفعل» | «بماذا ترد على العميل» / "How do you reply to the customer" |
| ت10 | «ماذا تفعل» | «كيف تجيبه» / "How do you answer him" |

- The pass mark is 75, which is 8 of 10, unchanged. The intro moved from a text block to a notice and keeps its three
  facts: one answer, eight to pass, and the retake at seven.
- Meaning, right answers, each wrong option's distinct flaw, painted cues, attempts and pass mark are unchanged.

### Retake-path check of the changed wording

- **No wrong-option feedback changed.** The feedback that stays on screen until the retake is therefore the version 2
  text, which `../ai-at-work-v2/acceptance-check.md` checked to name only its own flaw. The known cross-item limit
  remains: ت5 A «طلبت من الأداة أن تشهد لنفسها» and ت6 B «الاعتماد على رد الأداة وحده هو ما تحذر منه الإرشادات» state
  one rule (`retakes.md`, Limits).
- **ت2:** the new stem covers all three options, including the over-cautious refusal (B). It does not exclude any
  option or point to C. Pass.
- **ت9:** the stem covers all three. Its only echo is with wrong option B «أعتذر للعميل» / "Apologise to the
  customer". That is a lure, not a pointer to the key. Pass.
- **ت10:** the stem covers all three. But the key is the only option that ends on the stem's exact words: «ثم أجيبه» /
  "then answer him" against «كيف تجيبه» / "How do you answer him". Option B carries only «أجيب» / "Answer". This is a
  weak stem-to-key echo (finding 3). It does not fail ب4.
- **Intro:** «فإن وقفت عند سبع فتحت لك المواقف التي أخطأت فيها مرة أخرى بعد ثلاثة أيام» matches `retakes.md` rule 3
  (within one question of eight). «وتنجح في الدورة بثماني إجابات صحيحة» states that right answers are a condition of
  passing, as ب4 requires.

## Gates

| Gate | Result | Location and evidence |
|---|---|---|
| ب3 objectives | pass | The goal field (program `goal`) states all six behaviours of the brief with their conditions, from «أن تستعمل الأداة حين تستطيع أن تتحقق من ناتجها» to «وأن تسأل إدارتك عن الأدوات المعتمدة وقواعد البيانات والإفصاح بدل أن تفترض الإجابة». Practice and scored item for each: ذ1 lesson 1 B7 and B8, then ت1 and ت2. ذ2 lesson 3 B4 and B5, then ت3 and ت4. ذ3 lesson 4 B2 and B5 and lesson 6 B3, then ت5 and ت6. ذ4 lesson 2 B2, B6 and B7, then ت7 and ت8. ذ5 the lesson 5 B2 scenario and lesson 6 B4, then ت9. ذ6 lesson 6 B2 and B5, then ت10. No scored item measures anything outside the objectives. The disclosure half of ذ5 is practised (lesson 6 B4) but not scored. That is a recorded decision (`../ai-at-work-v2/design.md` section 8: the company rule is unknown). |
| ب4 assessment integrity | pass | The lint checks length_cue, reason_cue and answer_repeated are silent. The explanations state principles without the key, for example ت2 «إن لم تستطع أن تتحقق من الناتج بنفسك فلا تعتمده حتى يراجعه من يستطيع». Each wrong option is a real error with a person who makes it (probe 1). Ten items at one attempt, guess 2 percent with the retake. The intro states the pass condition. The pass mark is justified for this same assessment in `../ai-at-work-v2/design.md` section 3. The version 3 `design.md` is checked at the end. The stem echo in ت10 is local and weak (finding 3). |
| ب7 training is the answer | pass | The brief lists what is not training: tool choice, company policy and training on a specific tool. The course turns the missing company facts into questions: lesson 6 B5 checklist, and lesson 2 B5 third item «وأي الأدوات اعتمدتها شركتك سؤال لإدارتك لا تخمنه». |

## Scores

| Dim | Score | Location and quoted evidence |
|---|---|---|
| 3 Relevance to the employee's need | 4 | Each teaching lesson starts from an office task the audience meets. Lesson 2 B1: «زميلتك أمامها شكوى عميل تأخر طلبه أسبوعين وتريد ردا مهذبا قبل نهاية الدوام». Lesson 3 B1: a welcome message that came back «تصلح لأي موظف في أي شركة». Lesson 4 B1: a summary «على بعد ساعة من عرض أمام الإدارة». Lesson 5 B2: the monthly report sent to «مديرك وثلاثة من زملائك». Whether these happen here in this form is owner question 1. |
| 4 Clarity of objectives | 4 | All six goal lines are observable acts with conditions, for example «وألا تدخل في أداة لم تعتمدها شركتك بيانات شخصية أو بيانات عملاء أو معلومات سرية وأن تعيد كتابة الطلب بدونها». The "how would I see it" test works for each one. |
| 11 Quality of interactions | 3 | Most activities apply a rule to a case not shown before: lesson 1 B7 (a sixty page report «في مجال لا تعرفه»), lesson 2 B6 (the initials and district option), lesson 4 B2 (first step before the ending is told), and every scored item. Three practices ask little (finding 5): lesson 2 B2, lesson 3 B5 and lesson 6 B4. |
| 12 Quality of feedback | 3 | Every option has its own reason. Practice feedback often points to the cue in the situation, for example lesson 1 B7 B «زميلك لا يعرف المجال أيضا / فقراءته تلتقط أخطاء الصياغة ولا تلتقط أخطاء المحتوى», and lesson 4 B5 C «وقد يبقى التفضيل في سطر آخر لم تقرأه بعين الوظيفة». The right-option feedback of several scored items only restates the choice: ت5 «بحثت عن الاقتباس في مصدره قبل أن تستعمله», ت6 «حذفت ما لا تحتاجه الوظيفة وراجعت الباقي بنفسك», ت9 «صححت الخطأ باسمك ووضحته لمن وصله» (finding 6). |
| 13 Strength of assessment | 3 | New situations, distractors that are half-measures or over-caution (ت2 B, ت8 A), one attempt, guess 2 percent. Two items sit close to a lesson practice (finding 1). ت6 is answerable by common sense (already recorded in `../ai-at-work-v2/acceptance-check.md`). |
| 14 Applicability at work | 4 | Work tools the employee keeps. Lesson 1 B5 has the three questions before any task. Lesson 5 B3: «فإن وجدت فيه خطأ فصححه بوضوح لمن وصله». Lesson 6 B5 is the checklist of questions for management, closed by B6 «فاسأل عنه قبل أن تحتاجه». |

## Probes

**Probe 1, the guessing employee.** I answered the ten items without the lessons, as a sensible person using four
heuristics: keep a person in the loop, check at the source, keep secrets out, and ask management.
- **Items those heuristics nearly settle:** ت5, ت6 and ت9. The heuristics also lean toward the key in ت2 and ت10.
- **Why this does not make them exposed:** each of these items has at least one distractor that looks careful and
  breaks a rule the course teaches:
  - ت2 B refuses a translation that review could make safe.
  - ت5 A asks the tool for the link.
  - ت6 C asks every candidate the same improper questions.
  - ت9 B apologises and promises never to use the tool.
  - ت10 A reassures the customer with a yes.
- **Items that need two rules at once:** ت1 (decision and data), ت7 (identifiers and retention) and ت8 (data, with
  over-caution as A).
- **Items that need lesson 3 content:** ت3 (duration and format, not a role line) and ت4 (name the audience, not
  "shorter").

The rubric's exception for careful-looking half-measures applies, so no item is exposed. ت6 is the weakest item.

**Probe 2, transfer.** I wrote one new situation per objective and asked whether the course prepares the employee for
it.
- **ذ1:** drafting a lateness warning to a team member. Lesson 1 B8 (the judgement stays yours and none of his data
  goes in) and B5 prepare it.
- **ذ2:** an agenda for a supplier visit. Lesson 3 B3 parts and B5 follow up prepare it.
- **ذ3:** a summary that quotes a ministerial decision by number. Lesson 4 B4 «فكل رقم واسم ومرجع واقتباس في الناتج تبحث
  عنه في مصدره» prepares it.
- **ذ4:** pasting a supplier email chain with bank details to get a summary. Lesson 2 B4 and B7 prepare it.
- **ذ5:** an internal memo written with the tool went out with a wrong date. The lesson 5 scenario prepares it.
- **ذ6:** the manager asks the team to try a new add-in. Lesson 6 B2 prepares it.

Eight scored items stand well apart from the practices. ت7 and ت6 sit close to one practice each (finding 1).

## Findings

1. **Important. Confidence medium. Dimension 13 (not lowered below 3).** Two scored items are rehearsed almost option
   for option in a lesson practice.
   - **ت7 against lesson 2 B7:**
     - Wrong options: «أحذف عمود الأسماء من الجدول وألصق الباقي في الأداة» against «أحذف أسماء العملاء من الجدول
       وألصق الأسعار وحدها».
     - Keys: «أبقي الجدول خارج الأداة وأسأل إدارتي» against «لا ألصقه وأسأل إدارتي عن أداة معتمدة».
     - Both are a table, a free unapproved tool and the names removed. Someone who remembers lesson 2 B7 answers ت7
       without understanding re-identification. The flaw of the names option differs between the two (prices are
       secret, against the remaining fields reveal the person), which is why this stays a finding and not a gate.
   - **ت6 against lesson 4 B5:**
     - Version 3 gave lesson 4 B5 the new wrong option «أحذف عبارة حديثي التخرج وأنشره», with feedback «لم تقرأه بعين
       الوظيفة».
     - It rehearses ت6's exact contrast: remove what you spotted against remove it and check the rest against the job.
       Both cases are discriminatory hiring texts.
   - **What would satisfy the rubric:** change the lesson practices, not the scored items.
     - In lesson 2 B7, replace the names option with a different careful-looking half-measure, for example pasting
       only part of the table.
     - In lesson 4 B5, give option C a half-measure that is not ت6's contrast, for example adding a line that all
       ages are welcome and posting it.

2. **For the source verifier (ب1). Confidence medium.** Statements that go beyond the excerpts in
   `../ai-at-work-v2/sources.md`:
   - (a) Lesson 1 B2 situation «مهمة في استراتيجية علامة تجارية», and B3 lines 1 and 2: «أرقام في جداول وإشارات خفية في
     ملاحظات مقابلات» and «فاتتها فكرة حاسمة في المقابلات». KM2 quotes only the figures and the mechanism. The HBS page
     date reads «اطلع عليه 25 ديسمبر 2026», so the page was reopened. Check these lines against S2.
   - (b) Lesson 4 B4 line 4 «ومما يزيد ذلك ضيق الوقت وضغط العمل», and the lesson 5 B2 scene deflect «وضيق الوقت مما
     يدفع الناس إلى الثقة الزائدة بالأنظمة الآلية». The pack has no excerpt for time pressure or workload.
   - (c) Lesson 5 B5 «راجع باحثون 74 دراسة» and «من يرى نفسه مسؤولا عن القرار أقل وقوعا في هذا الخطأ». The pack has only
     "Mitigators of AB included ... emphasizing user accountability" and labels S5 a clinical setting. The line drops the
     setting, and "sees himself as accountable" says more than "emphasizing accountability".
   - **What would satisfy the rubric:** an excerpt in the claims ledger for each, or say less.
   - **Checked after both passes:** `claims.md` rows 3, 7, 8, 37 and 47 quote S2 and S5, reopened 25 December 2026, for
     (a), (b) and the two halves of (c). So the open point is only the setting in (c). Row 47 itself notes that the
     review "focuses on healthcare", and the course line does not say so. The verifier should also add these new
     excerpts to the evidence pack, which predates them.

3. **Improvement. Confidence medium.** ت10 stem echo. Lesson 7 B11 «كيف تجيبه» / "How do you answer him" repeats the
   ending of the key «ثم أجيبه» / "then answer him", and no other option has it. Wrong-option feedback is untouched, so
   the retake path is safe.
   - **Fix:** a stem no option shares, for example «بماذا ترد على سؤاله» / "How do you respond to his question". None of
     the three options uses «ترد» or "respond".

4. **For the source verifier and the owner (ب2). Confidence medium.** Lesson 5 B3 notice «وأخبر مديرك» / "and tell your
   manager" names a reporting channel as a general rule.
   - The evidence pack lists whom to tell after an AI error as gap G4, "no channel named". Lesson 6 B5 item 4 asks this
     very question: «لمن أبلغ إن ... خرج خطأ من الأداة».
   - In the scenario the manager is one of the recipients, so «لمن وصله» already covers him.
   - **Fix:** «فصححه بوضوح لكل من وصله» without the manager clause, or add «واسأل إدارتك لمن تبلغ غيرهم».

5. **Improvement. Confidence medium. Dimension 11.** Three practices ask little thinking.
   - **Lesson 2 B2:** any reader takes out an ID number and keeps «أن طلبه تأخر أسبوعين». Acceptable as the first step
     of a workshop.
   - **Lesson 3 B5:** the key restates the situation. «وأنت تريد خمسة أسطر ودودة لموظف ينضم إلى فريق المبيعات يوم
     الأحد» becomes «أطلب خمسة أسطر ودودة تذكر فريقه ويوم بدايته».
   - **Lesson 6 B4:** the answer is in the situation. «افترض أن شركتك تطلب أن يذكر في التقارير ما كتب بمساعدة الأداة»
     leads to «أذكر في التقرير أن هذا القسم كتب بمساعدتها».
   - **Fix:** in lesson 3 B5, let the situation say only what is wrong with the page, so the learner must name what
     changes. In lesson 6 B4, make the hard part the case, for example a section the learner rewrote heavily, which
     option C already hints at.

6. **Improvement. Confidence low. Dimension 12.** The right-option feedback of ت5, ت6 and ت9 restates the choice
   instead of naming the cue that settled it.
   - **Fix:** name the cue of the item's own situation, for example that a quote carrying a person's name and post is as
     easy to make up as a figure.
   - Right-option feedback is shown only to someone who got the item right. It can still settle another item's retake,
     so any change needs the retake-path check of `retakes.md`.

## Strengths to keep

1. The assessment's integrity carried over unchanged. Half-measure and over-cautious distractors, one attempt, painted
   cues, guess 2 percent, and wrong-option feedback that names only its own flaw (lesson 7 B2 to B11).
2. Lesson 1 B7 threads the three questions into the situation. «التقرير منشور فالبيانات مسموح بها / والقرار بعد
   الملخص عند مديرك / فبقي السؤال الأول». The learner applies ذ1's first condition on purpose.
3. Lesson 6 B5 and B6 as the work tool for ذ6. The four questions for management end on «فاسأل عنه قبل أن تحتاجه».

## Checked in the writer's notes after both passes

I checked only the doubts named here. Nothing else in `design.md`, `claims.md` or `scored-changes.md` was used.
- **ب4, the pass mark justification:** `design.md` says "the pass mark of 8 of 10 and the retake rule are unchanged" and
  points to the field-by-field comparison. The written justification is `../ai-at-work-v2/design.md` section 3, for the
  identical assessment. Gate ب4 stays a pass. For a self-contained record, the version 3 `design.md` could carry that
  paragraph or a direct link to it.
- **ب1, finding 2:** see the note under finding 2. The decision of this pass does not change.
