# Review 1, pass A: alignment and assessment

Course: `docs/academy/programs/workplace_devices_v3.py` (Using and Caring for Work Devices, version 3 draft).
Reviewer: independent course reviewer, clean context, 25 December 2026. I did not write the course and did not open the
writer's notes in this folder (`design.md`, `claims.md`, `scored-changes.md`) before finishing both passes.

Read: `.claude/agents/course-reviewer.md`, `CLAUDE.md`, `rubric.md`, `register.md`, `retakes.md`,
`.claude/skills/course-production/references/platform.md`, the brief and the evidence pack in
`workplace-devices-v2/`, `workplace_devices_v2.py` (scored items only, for the unchanged-meaning check) and the pass
mark reasoning in `workplace-devices-v2/design.md` (line 36).

Lint, run from the repository root with `C:\Projects\EDit\.venv\Scripts\python.exe docs/academy/programs/lint.py workplace_devices_v3`:
0 errors, 0 warnings, 15 notes, exit 0. Pure guessing passes 8 percent of the time with the retake (limit 10). The other
notes are `no_image` and `shared_phrases`. Most of the shared phrases are with `workplace_devices_v2`, which is
expected for a next version. One cross-course phrase matters for pass B: "means stop now and not after" is also in
both Marketing Basics versions.

## Decision for this pass: accept

Rule (rubric section 6, accept): every gate in this pass passes. The critical dimensions in this pass, 3, 4 and 13, are
at 3 or higher. No dimension is at 1, and no non-critical dimension is at 2. Dimension 1 and gates ب1 and ب2 belong to
the source verifier, so this pass accepts only if the verifier clears the notes under "Toward ب1 and ب2" below. The
findings are revisions I recommend. The rule does not make any of them a condition.

## Gates

| Gate | Result | Location and evidence |
|---|---|---|
| ب3 objectives | Pass | The goal field states ج1 to ج6 as observable acts with their conditions, for example «أن تقفل الشاشة كلما تركت مكانك ولا تترك جهاز العمل دون رقابة في مكان عام ولا في السيارة». Every objective has practice and at least one scored question: ج1 lesson 1 checklist and two practices, ت1 and ت2. ج2 lesson 2 and the review, ت3. ج3 lesson 3 and the review, ت4 and ت5. ج4 the lesson 4 scenario, ت6. ج5 lesson 5 and the review, ت7. ج6 lesson 6, ت8. No scored question measures anything outside the objectives. Two halves of objectives are scored only partly (finding 4). |
| ب4 assessment integrity | Pass | 8 scored questions, one attempt each, pass mark 75, so 6 of 8. The justification is carried from `workplace-devices-v2/design.md` line 36. Guessing: 8 percent with the retake. The intro says right answers are needed to pass: «وتنجح بست إجابات صحيحة من ثمان». No answer is exposed in an explanation, in feedback or in the shape of the options. Lint finds no length or reason cue. Every wrong option has a distinct real flaw (probe 1). The retake path check for each changed item is below. |
| ب7 training is the answer | Pass | What the brief keeps out of training stays with the company. Equipment: «فاسأل مديرك عما توفره شركتك» (lesson 1 notice). Reporting route: «بالطريقة التي تعتمدها واسأل مديرك إن لم تعرفها» (lesson 4 steps). Backups and remote wipe: «لكن شركتك هي التي تقرر كيف يكونان في جهاز العمل» (lesson 6). Evacuation: «إجراء الإخلاء الذي تعتمده شركتك». The course has no updates lesson. |

### The scored items compared with version 2

I compared every field of the eight required questions in both files programmatically. Unchanged in both languages:
the situation logic, the right answers, every option text except one English wording, the attempts (1), the points,
the explanations except one English wording, and the pass mark (75). The painted cues name the same decisive words.

Each change, with the retake path check. The wrong-option feedback stays on screen until the retake.

| Item | What changed | Retake path check |
|---|---|---|
| ت1 | Prompt «ماذا تفعل» became «كيف ترتب مكانك», and "What do you do" became "How do you set things up" | Neutral. It echoes no option's words. Safe |
| ت3 | Prompt «كيف تخطط لهذا اليوم» / "How do you plan this day". The right-option feedback is now «انقطع جلوسك مرات قصيرة كثيرة / وهذا أنفع من جلوس متصل حتى العصر». English situation: "at your desk", "They run from the morning into the afternoon". The English cue was updated to match, and lint confirms the cue copies the situation word for word | The prompt hints at nothing. A learner sees right-option feedback only after answering right, and no other scored item tests breaks. Safe |
| ت4 | Prompt «أين تشحنه وكيف» / "Where and how do you charge it". New right-option feedback: «الطاولة سطح صلب / وأنت مستيقظ تراقب الشحن ثم تفصله قبل أن تنام» | Every option names a place and a manner, so the prompt favours none. The right-option feedback does not settle ت5. Safe |
| ت5 | Prompt «ماذا تفعل بالهاتف». The wrong option "shade and a tissue" lost its authority line («فرق الإطفاء تنصح...») and now reads «الهاتف لا يغطى وهو يشحن». English situation: "And you are waiting in the car for a colleague" | The new wrong-option feedback names only its own flaw, covering. The two options left (air conditioning and leave it, or move it and take it) get no pointer. Safe. See finding 3 for its wording |
| ت6 | New right-option feedback: «الغطاء الذي يرتفع قد يعني أن البطارية تحته تنتفخ / والهاتف الآن لا يعمل ولا يشحن وشركتك تعرف». English situation and cue changed "of your work phone" to "on your work phone" | A learner sees right-option feedback only after answering right, and no other battery-sign item is scored. Safe. The inference it adds goes to the verifier (V2) |
| ت8 | English only: "the passwords of the accounts" became "the passwords for the accounts" in the right option, and "the password for every account" in the explanation | Wording only. Option lengths stay balanced: 14, 13 and 10 words. Safe |

The recorded limits hold. There is no 20-20-20 rule: lesson 2 says only «انظر إلى شيء بعيد». There is no fixed break
length: lesson 2 presents HSE's minutes as an example and says «أما الدقائق في المثال فتوضيح لا حد تلتزم به». The
emergency numbers are exactly «911 أو 998». The lost-device lesson says «فأبلغ شركتك فورا بالطريقة التي تعتمدها». The
assessment is the last lesson of the last module, so nothing comes after it. No auto-lock time is taught, and the "ten
minutes" in ت7 is a wrong option. Nothing promises no penalty. Backups are never pointed to personal storage, and a
remote wipe from a personal account is a wrong option in lesson 6.

## Scores

| Dimension | Score | Location and evidence |
|---|---|---|
| 3 Relevance to the employee | 4 | Every lesson answers a situation that happens to this audience: a hot desk set by «زميل أطول منك» (lesson 1), «شاحن رخيص اشتريته من بسطة» (lesson 3), a laptop hissing «وأنت في اجتماع» (lesson 4), a stop on the way home «لتصلي وتشتري حاجات» (lesson 5), the airport security check (lesson 6) |
| 4 Clarity of objectives | 4 | The goal field has one observable act with its condition per line, for example «أن تتوقف عن استعمال جهاز تظهر على بطاريته علامة خطر فلا تضغط البطارية ولا تثقبها وتبلغ شركتك» |
| 11 Quality of interactions | 4 | Nearly every activity applies a rule to a case the learner has not seen. The lesson 4 branching scenario has a recoverable path from save to off. Lesson 1 practice 2 has a shared desk set by a taller colleague. The review mixes all three harms. The scored situations are new. One practice only confirms the line above it (finding 7) |
| 12 Quality of feedback | 3 | Most feedback names the consequence and the cue, for example «ابتعدت الشاشة لكنها بقيت منخفضة / فيبقى رأسه منحنيا» (lesson 1 practice 1) and «القفل بعد عشر دقائق يأتي بعد أن تعود» (ت7). Some wrong-option feedback states a bare rule (finding 3), and one right-option line contradicts lesson 5 (finding 2) |
| 13 Strength of assessment | 3 | The situations are new, guessing is low (8 percent), and most distractors are cautious-looking half-solutions that break the course rule: shade plus tissue (ت5), open the cover to look (ت6), sign out of email or a ten-minute auto-lock (ت7), wait for instructions (ت8). General sense can answer ت2 and ت4 (probe 1) |
| 14 Applicability at work | 4 | Lesson 1 is a do-it-now desk checklist. The lesson 6 checklist «استعد اليوم» ends with «وما لم أعرفه من ذلك أسأل عنه مديري اليوم». The lesson 1 notice sends equipment requests to the manager. One rule cannot be followed in most offices (finding 1) |

Out of this pass: dimension 1 and gates ب1 and ب2 (the verifier), and gate ب5 (the lint, clean).

## Probes

**Probe 1, the guessing employee.** I answered the eight scored items without the lessons.
- Two can be answered by general sense:
  - ت2. Keeping the layout and stretching leaves the twisting the situation describes, and «العالي» flags the shelf option.
  - ت4. Table, bed or asleep: general caution points to the table.
- The other six turn on the course's own rule, because their distractors look careful and still break it:
  - ت1: a separate keyboard with the laptop left flat.
  - ت3: counting a seated meeting as a change of activity.
  - ت5: shade plus a tissue.
  - ت6: stopping in order to open the cover.
  - ت7: signing out, or setting a ten-minute auto-lock.
  - ت8: waiting for instructions, or reporting on Sunday.
- By the rubric's rule for safety topics, those six are not exposed.
- A careful person who skipped the lessons would get about five of eight, and six are needed.
- ت2 and ت4 cannot change in this version. Record them for the next one.

**Probe 2, transfer.** One new situation per objective, none of them in the course.
- ج1: a laptop on a borrowed meeting-room table for an afternoon. Prepared by the lesson 1 explanation of why a laptop needs a riser and a separate keyboard.
- ج2: a month-end day of data entry. Prepared: short frequent breaks, and a change of activity that gets you up.
- ج3: charging a phone on the car's USB socket during a summer drive. Prepared: direct sun and a hot car.
- ج4: a work phone that smells unusual while charging at the desk. Prepared by the sign list and the steps.
- ج5: leaving a laptop in a meeting room with visitors during lunch. Only partly prepared, because the course splits the rule into "in the office lock" and "away from it take it".
- ج6: a work phone left in a taxi. Prepared.
- The assessment does not copy the lesson cases. Transfer is near in two places:
  - ت3. Lesson 2 gives «أو تحضر اجتماعا قصيرا واقفا», close to the right answer «أقف في بعض الاجتماعات» (finding 5).
  - ت1. It has the structure of lesson 1 practice 1.
- ت3 still discriminates, because its first distractor catches the learner who remembers only «فتغيير النشاط يحسب أيضا».

## Findings

1. **Important, high confidence. Lesson 3, closing notice.**
   - The line: «اشحن حيث ترى الجهاز / وحين تنام أو تبتعد عنه افصله» / "Charge where you can see the device / And unplug it when you go to sleep or move away from it".
   - The brief's ج3 asks only that the employee not charge while asleep. Here every move away from a charging device means unplugging it.
   - Anyone with a laptop charging or docked at a desk would break this rule each time they lock the screen and step away, which lesson 5 asks them to do.
   - Charging at desks is a company matter in the evidence pack (gap G6, "any building rules on charging at desks").
   - S16 supports "unattended" literally. S12 limits it to "asleep or away from home".
   - Fix: keep the source's home scope and the brief, for example «وحين تنام أو تخرج من البيت افصله» / "And unplug it when you go to sleep or leave the house". Leave charging at the office to the company.

2. **Important, high confidence. ت7, right-option feedback.**
   - The line: «قفل الشاشة يحمي الجهاز ولو غبت دقيقتين» / "Locking the screen protects the device even for two minutes".
   - This contradicts what lesson 5 now teaches in its reveal: «قفل الشاشة يحمي ما عليها / لكنه لا يمنع أحدا من أن يحمل الجهاز ويمضي».
   - The learner who answers right reads the claim the course has just corrected.
   - Fix: «قفل الشاشة يحمي ما عليه ولو غبت دقيقتين» / "Locking the screen protects what is on it even for two minutes".
   - Retake path: only a learner who answered right sees it, and no other scored item turns on the lock. Safe.

3. **Improvement, high confidence. Wrong-option feedback that states a rule without the reason or the cue.**
   - The lines:
     - ت5, the tissue option: «الهاتف لا يغطى وهو يشحن».
     - ت6, the open-the-cover option: «لا تفتح غطاء الجهاز ولا تعبث به».
     - ت7, the sign-out option: «الخروج من البريد لا يقفل الجهاز».
   - Dimension 12 at 4 asks for the reason and the cue in the situation.
   - Fixes that name only the option's own flaw and point to neither remaining option:
     - ت5: «المنديل غطى هاتفا يشحن» plus a heat reason, if the verifier finds one for covering. S14's heat-trap line is about soft surfaces. S10 and S12 say only "do not cover".
     - ت6: «فتحت الغطاء فوق بطارية قد تكون منتفخة» / "You have opened the case over a battery that may be swelling".
     - ت7: «خرجت من البريد لكن الجهاز ما زال مفتوحا لمن يجلس إليه» / "You signed out of email but the device is still open to anyone who sits down".
   - Each is a wording change to a scored item, so it needs the same retake path check, and these three pass it.

4. **Improvement, medium confidence. Objectives scored only in part.**
   - ج5's second half, never leaving a work device unattended in a public place or a car, is practised: the lesson 5 cafe and back seat, review practice 3.
   - No scored question asks for it directly. ت5's «وآخذه معي حين أنزل» scores it only under heat.
   - ج6's "ask before any loss" is practised and checklisted but not scored.
   - ب3 holds, because each objective has a scored question that requires its central act.
   - The scored set must stay as it is in this version. Record this for the next version, or for the question bank that `retakes.md` proposes.

5. **Improvement, medium confidence. Lesson 2, second reveal.**
   - «أو تحضر اجتماعا قصيرا واقفا» / "Or stand through a short meeting" sits close to ت3's right answer «أقف في بعض الاجتماعات».
   - Fix without touching ت3: drop the meeting line and keep the call and the printed page. S7 also lists reading and the phone. ت3 then becomes a real transfer.

6. **Improvement, medium confidence. Lesson 3, practice 2.**
   - «شاحنا أستعيره من زميل في الفندق ويناسب قابسه منفذ الحاسوب» is wrong only if the colleague's laptop is a different model.
   - Colleagues often carry the same work laptop, and a genuine charger for the same model would be a good choice.
   - Make the flaw explicit: «شاحنا لحاسوب آخر أستعيره من زميل ويناسب قابسه منفذ حاسوبي» / "A charger for a different laptop that I borrow from a colleague and whose plug fits mine".
   - The stall option's feedback «لكن الشاحن المقلد قد يسبب حريقا أو إصابة» calls a "compatible" charger fake.
   - Use the reason that lesson 3 practice 1 already gives: «شاحن البسطة لا تعرف من صنعه».

7. **Improvement, low confidence. Lesson 6, practice 1.**
   - The right option «أن أسأل مديري من قبل كيف أبلغ شركتي عن الفقد» is stated by the text just above it: «إن لم تعرف الجواب الآن فلن تجده بسهولة في تلك اللحظة».
   - The practice confirms the line instead of asking for a judgement.
   - Optional: move those two closing lines of the opening into a reveal after the practice.

### Toward ب1 and ب2, for the source verifier (not decided here)

- V1. Lesson 2, practice 1, the feedback on "no difference":
  - The line: «مجموع الدقائق ليس ما يصنع الفرق / بل عدد المرات التي تقطع فيها الجلوس».
  - S3 says short and often beats longer and less often, and gives an example in which the totals happen to be close. It does not say the total does not matter.
  - A safer line: «حتى لو تقارب مجموع الدقائق / فالفترات القصيرة المتكررة أنفع».
- V2. Two hedged inferences from "swollen or misshapen" (S11) and "change in shape" (S13):
  - Lesson 4: «فالبطارية قد تنتفخ حتى يبرز الغطاء فوقها».
  - ت6, right-option feedback: «الغطاء الذي يرتفع قد يعني أن البطارية تحته تنتفخ».
- V3. Lesson 2, closing line:
  - The line: «أفضل جلسة له هي التي ينتقل إليها بعد قليل» / "the best position is always the next one".
  - It paraphrases S7. "Always" in the English is stronger than the source.
- V4. Lesson 4, fire notice:
  - The line: «وحذر من حولك» / "warn the people around you".
  - The pack's KM24 heading says "raise the alarm", but its quoted excerpts are "get out, stay out, and call" and "get out immediately".
- V5. Lesson 3, practice 2:
  - The situation: «وطلب منك مديرك أن تشتري بديلا وتحتفظ بالفاتورة».
  - It is a hypothetical manager instruction. Check that it cannot be read as the company's reimbursement practice.
- V6. Finding 1 (gap G6).

Checked after both passes, as the task allows, against the writer's `claims.md` and only for these doubts:
- The lesson 3 notice is traced to S16 and S12 (line 53). The ledger does not consider charging at a desk or gap G6, so finding 1 stands.
- "Warn others" is traced to S11, S12 and KM24 (line 70). V4 stays with the verifier.
- "The best position is always the next one" is recorded as an editorial line (line 39). V3 stays.
- The ledger has no row for the "no difference" feedback line in lesson 2. V1 stays.

## Strengths to keep

1. The lesson 4 branching scenario.
   - The "save" path can still reach the good ending, so a mistake is recoverable.
   - The poor endings show the risk going on without inventing an incident: «وطوال تلك الساعة بقي الحاسوب يعمل على بطارية تظهر عليها علامة خطر».
2. Lesson 6 turns every company gap into a question for the manager, with a checklist the learner keeps: «استعد اليوم».
3. The scored set kept its integrity through the rewrite.
   - The wrong-option feedback still names only its own flaw.
   - The stems that changed are neutral.
   - The cues still name the decisive words.
