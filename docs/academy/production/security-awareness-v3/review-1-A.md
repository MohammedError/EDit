Review 1, pass A: Security Awareness v3 (alignment and assessment)

Done on 25 December 2026 by the independent course reviewer, read only on the course. I did not write the course.

Read: `.claude/agents/course-reviewer.md`, `CLAUDE.md`, `docs/academy/production/rubric.md`, `register.md`, `retakes.md`,
`.claude/skills/course-production/references/platform.md` and `writing.md`, `docs/academy/programs/build.py` (the
`scenario`, `reveal` and `cue` helpers), `docs/academy/programs/security_awareness_v3.py` in full, the scored lesson of
`security_awareness_v2.py`, `security-awareness-v2/brief.md` and `sources.md`. Lint: run by me from the repository root
(`C:\Projects\EDit\.venv\Scripts\python.exe docs/academy/programs/lint.py security_awareness_v3`): 0 errors, 0 warnings,
15 notes, exit 0. The scored questions of v2 and v3 were compared field by field with a read-only script outside the
repository (it loads both files through `lint.load`).

I did not open `design.md`, `claims.md`, `scored-changes.md` or `lint.txt` in this folder before both passes were
finished. Afterwards I searched `design.md` for one line only, to check that the pass mark is stated (line 16, "7 of 9 to
pass (pass mark 75)"). For format calibration only I opened two v2 reviews (`review-3-B.md`, `review-6-feedback.md`).
There are no recorded owner decisions to calibrate against.

Lessons: L1 لماذا تبدو الرسالة مقنعة, L2 التحقق الحقيقي والتحقق الشكلي, L3 الرابط والمرفق, L4 حين يطلب أحد الرمز,
L5 حساب لا تفتحه كلمة مرور وحدها, L6 التحديث الذي تؤجله, L7 الدقائق الأولى, L8 البطاقة كاملة, L9 التقييم.
Scored questions in file order (all in L9): ت1 leaked shop password, ت2 phone company caller, ت3 critical update before a
presentation, ت4 caller ID shows the bank, ت5 HR survey password, ت6 mailbox almost full, ت7 announced finance form,
ت8 colleague asks for a code, ت9 optional two step verification. "P1" means the first practice question of a lesson.

---

Pass: A

Decision for this pass: **revise.** Rubric section 6, revise rule: a gate fails in a specific place (ب4 at ت9, finding
1). Every critical dimension in this pass (3, 4, 13) is at 3 or more and no dimension is at 1 or 2, so this is a fix in
place, not a redesign. Finding 1 must be fixed to clear the gate. Findings 2 and 3 are important and should go in the
same edit. A second review of the changed items follows.

## Comparison of the scored questions with v2

Result of the field by field comparison:

| Field | v3 against v2 |
|---|---|
| Situations, both languages | identical in all nine |
| Option texts and which option is right | identical in all nine |
| Wrong-option feedback | identical in all eighteen |
| Explanations | identical in all nine |
| Painted cues | identical in all nine |
| Mode, points, one attempt, required | identical |
| Pass mark | 75 in both (7 of 9) |
| Stems | changed in ت1, ت3, ت5, ت6, ت7, ت9; unchanged in ت2, ت4, ت8 |
| Right-option feedback | changed in all nine |
| Assessment intro | first line now «تسعة مواقف قد تمر بك في أسبوع عمل عادي»; the three facts (one attempt, seven to pass, retake after three days) are kept |

So the meaning, the right answers, each wrong option's distinct flaw, the cues, the attempts and the pass mark are
unchanged. Only stems and right-option feedback need the retake-path check.

## Retake-path check of the changed wording

How the platform behaves (`platform.md` section 3, `retakes.md`): after a wrong answer the chosen option's feedback stays
on screen until the retake, the explanation stays hidden, and right-option feedback is seen only by someone who answered
that item right. So a changed right-option feedback cannot leak into its own retake. It can only leak into another
item's retake. A changed stem is seen again on the retake.

| Item | Change | Effect on a retake |
|---|---|---|
| ت1 | stem «ما الذي تفعله اليوم»; right feedback names what the change achieves | stem shares no word with any option; neutral |
| ت2 | right feedback «والشركة التي تتصل بها من رقمها الرسمي هي الشركة نفسها» | still states the channel rule, so it can settle a retake of ت4 or ت7. Same as v2, the known limit in `retakes.md` |
| ت3 | stem «أي هذه تختار»; right feedback «جرى العرض كما خططت» | neutral |
| ت4 | right feedback «والمكالمة التي تبدؤها أنت برقم البنك تصل إلى البنك» | can settle ت2 or ت7, as in v2 |
| ت5 | stem «ما خطوتك التالية» | neutral; no option contains the word |
| ت6 | stem «ماذا تفعل بهذا البريد» | weak echo of «البريد» in the right option only (finding 4) |
| ت7 | stem «كيف تتعامل مع النموذج» | echo of «النموذج» favours a wrong option, so no hint toward the key |
| ت8 | right feedback «الرمز الذي وصل إلى هاتفك بقي عندك» | less rule-like than v2 ("never handed over in any way"), so it now leaks less into ت4 |
| ت9 | stem «ماذا تفعل في هذا النظام» | repeats the exact words of the right option; still on screen at the retake (finding 1) |

Conclusion: no wrong-option feedback changed, so none can now name more than its own flaw. Cross-item leakage through
right-option feedback is no worse than v2 and slightly better at ت8. One new stem (ت9) adds a cue, and one (ت6) a weak
one.

## Gates

- **ب3 objective alignment: pass, no location.**
  - The goal field states all six behaviours of `brief.md` as observable acts with their conditions, for example
    «وألا تعطي رمز تحقق أو كلمة مرور لأحد بمكالمة أو رسالة أو وجها لوجه ولو كان زميلا تعرفه».
  - Practice and scored question per behaviour: س1 L2 scenario and P1, L3 P1 and P3, L8 P1 and P2, scored ت2 ت4 ت7.
    س2 L3 P2 and steps, ت6. س3 L4 P1 and P2, ت8 (and ت4). س4 L5 P1 and P2, ت1 ت9. س5 L7 scenario, steps and checklist,
    L8 P4, ت5. س6 L6 P1 and P2, L8 P3, ت3.
  - No scored question measures anything outside the six behaviours.
- **ب4 assessment integrity: fail, local (ت9).**
  - The new ت9 stem repeats the right option's words, a shape cue (finding 1). The project already counted stems that
    hint at the answer as a local ب4 failure (v2 `design.md`, the table row «رؤوس توحي بالإجابة»).
  - Everything else holds. The explanations state the principle and are unchanged. Wrong-option feedback names only its
    own flaw and is unchanged since `review-6-feedback.md`. The lint finds no length cue. The guessing chance is 4
    percent with the near-mark retake, under the 10 percent limit. The pass mark is justified in v2 `design.md` («درجة
    النجاح 75 أي سبع إجابات صحيحة من تسع») and restated in this folder's `design.md`. The course text makes right
    answers a condition for passing: «تحتاج إلى سبع إجابات صحيحة للنجاح في الدورة».
- **ب7 training is the answer: pass, no location.** The brief separates the knowledge gap from what is not training
  (reporting channel, approved tools, who manages updates, the finance procedure). The course never invents them. It
  says «بالطريقة التي تعتمدها شركتك», and L7's checklist ends «إن لم أعرف أسأل مديري اليوم».

Outside this pass (seen, not decided):
- ب1, for the source verifier:
  - L1 text 2 says «لكن كل رسالة احتيالية تريد منك أن تفعل شيئا». The pack's excerpts say "often designed ... to get
    you to respond" (S3) and warn that sources say "often", not "always" (KM1, KM2).
  - L4 text 1 joins two S28 lines into one story and adds «الرمز الذي يصل إلى هواتفهم». S28 says only "one-time
    password (OTP), an MFA authentication code", not where the code arrives. It does say «جماعة إجرامية», as the
    ledger requires.
  - The other new lines I traced are in the pack: «وبعضها يخدع حتى أهل الخبرة» (S1), «بأسرع ما يستطيعون» (S10), email
    as the place reset links arrive (S9), the real logo used in a scam (S15).
- ب2: no internal fact is invented. IT support at your company appears only inside situations that start
  «افترض».
- ب5: the lint is clean. Its notes are a 4 percent guessing chance and shared phrases. The phrases include 1724 English
  and 999 Arabic six-word phrases shared with v2, which is expected for a next version. The assessment intro shares "you
  are one right answer short" with both Marketing versions. Both languages have the same number of steps, options and
  checklist items, because the build helpers assert it.

## Scores

- **3 Relevance to the employee's need: 4.** Every lesson answers a situation that happens to someone who uses email, a
  phone or work accounts:
  - a supplier asks for a new bank account (L2, «ويطلب أن تذهب دفعة هذا الشهر إلى حساب بنكي جديد»)
  - a caller who says he is IT support asks for the code (L4, «والرمز على شاشة هاتفك الآن»)
  - a restart during work (L6)
  - a password typed into a fake page (L7)
- **4 Clarity of objectives: 4.** Six observable acts, each with its condition, in the goal field. For example
  «يغير كلمة مرور الحساب المتأثر فورا وتبلغ فورا بالطريقة المعتمدة» (goal line 5). The test "how would I see them do
  it" has an answer for each one.
- **11 Quality of interactions: 4.** Almost every activity asks the learner to apply a rule to a case not shown before.
  - L3's three messages each need a different move.
  - L8 has four new situations, with «وفي كل موقف سطر من البطاقة يحسم الأمر».
  - L2 and L7 have branching scenarios in which a false check plays out.
  - Prediction comes before the reveal in L1, L3, L4, L5 and L6, through `reveal=True` paragraphs.
- **12 Quality of feedback: 3.**
  - Every option in every question has its own feedback. All nine scored questions and most practice questions paint
    their cue.
  - Right-option feedback now names the consequence in the situation, for example ت3 «جرى العرض كما خططت».
  - It is short of 4 for three reasons:
    - One practice feedback can be read against س3 (finding 2).
    - L5 P1's right feedback restates the option («ثلاث كلمات لا صلة بينها ولا صلة لها بك»).
    - L8 P3's third feedback explains updates in general instead of the flaw in «لأن جهاز العمل محمي أصلا».
- **13 Strength of the assessment: 3.**
  - The situations are new. The wrong options are careful-looking half-solutions, for example ت4 «أطابق الرقم الظاهر
    مع رقم البنك في بطاقتي» and ت5 «أبلغ أولا وأنتظر ما يطلبه المسؤولون». The guessing chance is 4 percent.
  - It is short of 4 for two reasons. The ت9 stem cue is scored in ب4 (finding 1) and does not lower this score again.
    L6 P2 rehearses the decision of ت3 (finding 3).
- **14 Applicability at work: 4.** The employee leaves with a tool and a first step: the seven-line card («انسخ البطاقة
  واحتفظ بها حيث تراها في عملك», L8), the checklist «اعرف قبل أن تحتاج» (L7), and «فاسأل مديرك اليوم» (L9 notice).

No score is below 3, so no root cause is required.

## Probes

**1. The guessing employee** (the nine scored questions alone, answered as a sensible person who has not studied):
- ت1, ت3, ت9: general caution points to the key. Each one has a careful-looking half-solution that breaks a course rule,
  which the rubric accepts: «إلى كلمة مرور جديدة واحدة أقوى», «أنتظر يومين حتى أتأكد», «أغير كلمة المرور إلى أقوى
  وأؤجل». ت9 is the weakest of the nine, because both of its wrong options postpone or skip the second step, and the new
  stem adds a word cue (finding 1).
- ت2, ت4, ت7: the wrong options look careful (a text from the company number, matching the number on the card, the
  form the manager announced). Rejecting them needs the course's rule that the check must go through a channel the
  requester does not control.
- ت5: «أبلغ أولا وأنتظر ما يطلبه المسؤولون» is the deferent choice an untrained person makes. It needs س5.
- ت6: both wrong options look careful (stop if it asks for a password, reply to ask). It needs س2.
- ت8: «أعطيه الرمز بعد أن أتأكد من مديره» is the helpful colleague's mistake. It needs س3.
- Verdict: no item is answered by the shape of its options except ت9. Caution alone is not enough for most items,
  because the wrong options are half-solutions.

**2. Transfer** (a new situation per objective, not in the course):
- س1: a voice message from someone who says he is a senior manager, asking for an urgent transfer before boarding. The
  course prepares for it (L2 P1, L4 P2, card line 2).
- س2: an email with a QR code to "revalidate" the mailbox. The rule against opening links generalises, but QR codes are
  never named, though the pack has S20 ("scan unexpected QR codes"). This is partly prepared. Noted, not a finding the
  rubric requires.
- س3: someone at reception asks you to read out a code for a delivery. The course prepares for it: «أو شخصا يطلبه منك
  وجها لوجه» (L4).
- س4: a personal banking app offers two step verification. The course prepares for it (L5, ت9).
- س5: you gave a code to a caller an hour ago. The course prepares for it (L8 P4).
- س6: the phone shows a pending security update for days. The course prepares for it (L6, L8 P3). But ت3 is weakened by
  L6 P2 (finding 3).

## Findings

1. **Important, blocks the gate (ب4 local). Confidence: medium.**
   - Location: L9 ت9, file lines 861 to 872.
   - What is wrong: the new stem «ماذا تفعل في هذا النظام» / "What do you do in this system" repeats the exact words of
     the right option «أبدأ استعماله الآن في هذا النظام» / "Start using it now in this system". No wrong option repeats
     them. A stem that echoes the key is a recognised item-writing cue. It stays on screen at the near-mark retake, where
     only two options are left, so it tilts that choice too.
   - What would satisfy the rubric: a stem with no content word shared with the right option alone, in both languages.
     The v2 stem «ماذا تفعل» / "What do you do" does this, and so would any neutral stem without "this system". Do not
     change the option. Then repeat the retake-path check for ت9.
2. **Important. Confidence: high.**
   - Location: L4 P2 (the manager at the airport asks for your email password), right-option feedback, file line 419.
   - What is wrong: «إن كان مديرك هو المرسل فسيخبرك بنفسه» / "If your manager really sent it he will tell you himself"
     leaves open what happens when the manager confirms. A learner can read it as permission to send the password once he
     does, against س3 («ولو كان مديرك», the text two blocks above) and the card line «الرمز وكلمة المرور لا يعطيان
     لأحد». The same pattern is right in L2 P1 and L8 P2, where confirmation does make the request legitimate. Here it
     does not.
   - What would satisfy the rubric: feedback that keeps the consequence style but makes clear that the password stays
     with you even if the manager did send the message. It must add no new claim beyond the pack (S31: never disclose
     your password to anyone, including your manager).
3. **Important. Confidence: medium.**
   - Location: L6 P2 (file lines 537 to 547) against ت3 (lines 774 to 785).
   - What is wrong: the new practice rehearses the decision of ت3. Both are a prompt in the middle of work, with "later
     today, after this task" right («أجعله يعيد التشغيل الليلة بعد أن أنهي عملي» and «أثبته اليوم في أول وقت متاح بعد
     العرض») and "at the end of the week" wrong. Two of the three options map one to one. Only the word "critical" is
     new in ت3. ت3 is the only scored measure of س6, so it now partly measures memory of the practice item, not transfer
     (probe 2). The editorial audit named ت3 as a collision to avoid (`content-audit.md` Part F item 4, and the S6
     treatment). The lint's `assessment_repeats_practice` does not see a match of structure without shared words.
   - What would satisfy the rubric: a practice decision in L6 whose right answer is not the same timing pattern as ت3.
     The lesson's own point could decide it instead: a fix is ready but does nothing until it is installed, or automatic
     updates. Keep ت3 unchanged.
4. **Improvement. Confidence: low.**
   - Location: L9 ت6 stem, line 817.
   - What is wrong: «ماذا تفعل بهذا البريد» / "What do you do with this email" shares «البريد» / "email" with the right
     option only («زر الإبلاغ في البريد» / "report button in my email"). The sense differs (the message against the
     mail app), so the cue is weak.
   - What would satisfy the rubric: check it together with finding 1. A stem such as «ماذا تفعل بهذه الرسالة» avoids
     it.
5. **Improvement. Confidence: medium.**
   - Location: ت4 (lines 786 to 800) against L2 to L4.
   - What is wrong: ت4's first wrong option depends on caller ID being fakeable, which no lesson teaches. Only ت4's own
     feedback and explanation say it. The item can still be decided by س3 (never read out a code), so this does not
     touch the gate.
   - What would satisfy the rubric: one line where a lesson already has a displayed name or number. L4 P2, «من رقم يحمل
     اسم مديرك وصورته», is the natural place. It would say that what the screen shows does not prove who sent it, from
     S27 ("scammers often fake their phone numbers, don't trust caller ID").
6. **Improvement, outside the change, not counted. Confidence: medium.**
   - Location: ت2, ت4, ت7.
   - What is wrong: they still test one rule, so a right-option feedback seen on one can settle another's retake. v3
     neither widens nor removes this.
   - What would satisfy the rubric: only parallel questions remove it. It is already recorded in `retakes.md`.

## Strengths to keep

1. The assessment's integrity survived the rewrite. The scripted comparison shows situations, options, wrong-option
   feedback, explanations, cues, one attempt and the pass mark identical to v2. The guessing chance stays at 4 percent.
2. Right-option feedback now tells the consequence instead of restating the choice, and is less rule-like where that
   mattered. Examples: ت8 «وأمر دخول زميلك يحله المسؤول عن النظام لا هاتفك», ت2 «لم تخرج بياناتك إلى متصل لا تعرف
   من هو».
3. Stronger practice wrong options. In L2 P1, «أشتريها وأحتفظ بالإيصال حتى أتأكد منه لاحقا» is a careful-looking
   half-solution where a reckless one used to be. L4 P1's situation escalates the way such a call does, ending on
   «والرمز على شاشة هاتفك الآن».
