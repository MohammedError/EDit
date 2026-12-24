Review 4, pass A confirmation: Security Awareness v2

Saved as returned by the course reviewer on 24 December 2026. The wording improvements made after it are listed in `design.md` section 10.

**Pass:** A, alignment and assessment. This is a confirmation pass covering only the changes listed in design.md section 10. File: docs/academy/programs/security_awareness_v2.py

**Decision: accept.** Rubric section 6 accept rule: the pass A gates still pass for everything that changed. The critical dimensions the changes touch (4 and 13) are at 3 or above, no dimension is at 1, and all six findings are improvements. None of them blocks or forces a revision.

**Calibration:** There are no owner decisions to calibrate against. evals/owner-decisions.md says "حتى الآن: لا قرار مسجل، ولم يُقس اتفاق المراجع مع إنسان". These scores have not been checked against any human judgement.

## Gates

**ب3, objectives: pass**
- **Goal field, line 62:** "أن تتحقق من أي طلب غير معتاد لمال أو بيانات أو تصرف عاجل عبر قناة تعرفها أنت لا ببيانات الرسالة ولو بدا من مدير أو جهة رسمية".
  - This matches brief س1: unusual request, money, data or urgent action, a channel you know, "even from a manager or an official body".
  - The code and password are no longer in the "check then act" list.
- **Goal field, line 64:** "وألا تعطي رمز تحقق أو كلمة مرور لأحد بمكالمة أو رسالة أو وجها لوجه ولو كان زميلا تعرفه".
  - "لأحد" is absolute, so it carries the brief's "لا يُعطيان بعد أي تحقق".
  - The English lines 68 and 70 match.
- **Small note, no finding:** line 62 leaves out the brief's "قبل أن يتصرف". It is implied by "تتحقق من أي طلب" and by the module title "توقف قبل أن تتصرف".
- **Each changed question still measures its objective:**
  - ت1 measures س4. The deciding contrast is now "one new password" against "different per account".
  - ت2 measures س1. All the wrong options are checks through the caller.
  - ت4 measures س3. Option A, "أطابق الرقم الظاهر ... ثم أقرأ الرمز", is exactly the "code after a check" error the brief now excludes.
- **Coverage:** the matrix still has two scored questions each for س1 (ت2, ت7), س3 (ت4, ت8) and س4 (ت1, ت9). No scored question measures anything outside the objectives.

**ب4, assessment integrity: pass for ت1, ت2 and ت4 (local)**

ت1 (lines 459 to 470):
- Option A, "أغيرها في الحسابين إلى كلمة مرور جديدة واحدة أقوى", is as cautious as the right answer: it changes both accounts at once. It breaks rule 5, "مختلفة لكل حساب مهم".
  - Who falls for it: someone who reacts to the leak correctly but reuses one fresh strong password for convenience.
- Option C, "أراقب بريد العمل وأغيرها إن ظهر دخول غريب", is a monitoring half-solution.
- The right answer is not the odd one out: A and B both open with "أغيرها في الحسابين". Option lengths are 8, 8 and 7 words.
- The stem's "واحدة قوية" is a fair signal in the situation, not a give-away.

ت2 (lines 471 to 482):
- New option A, "أطلب منه أن يرسل لي رسالة نصية من رقم الشركة أولا", holds back and runs a false check through the caller's own channel. It breaks rule 2.
- Option B is the knowledge check that lesson 2 names as a false check: "تسأل المرسل سؤالا".
- The right answer is no longer the only option that holds back.
- Remaining weaknesses: the shape cue in finding 2, and B's flaw can be seen from the stem.

ت4 (lines 495 to 509):
- Option A gives the code after matching the number. New option B, "أطلب منه أن يعاود الاتصال بعد ساعة لأتأكد أنه من البنك", holds back but still checks through the caller.
- Both feedbacks name the signal: "القناة ما زالت قناته هو", "تطابقه لا يثبت شيئا".
- The three options have three different forms, so there is no odd one out.

Unchanged conditions:
- The intro still says "للنجاح في الدورة" (line 455).
- Chance of passing by guessing is 1 percent (lint-4).
- The pass mark is justified in design.md section 4.
- lint-4 has 0 errors and 0 warnings, including the `reason_cue` and `length_cue` checks.

**ب7, training is the answer:** not affected by these changes and not re-judged.

## The four questions

1. **ت1, ت2 and ت4:** ب4 passes for each and each still measures its objective, as above. Findings 1, 2, 3 and 5 are improvements.
2. **Goal field and س1:** ب3 passes. The code and password now sit only under س3, in goal line 64 and brief س3. This removes the contradiction that ت8-B used to exploit, so ت8-B now cleanly breaks س3.
3. **Rule 3 and س2:** they match.
   - Lesson "الرابط والمرفق" (line 231) and the card in "البطاقة كاملة" (line 394) are identical: "في الرسالة المريبة لا تضغط روابطها ولا تفتح مرفقاتها ولا ترد بل أبلغ واحذف". The English (lines 233 and 401) is identical too.
   - All parts of brief س2 are there: the subject, no links, no attachments, no reply, then report and delete.
   - "من خيار الإبلاغ" lives in the lesson steps (line 210).
   - The lesson's "if unsure, use the official site" step and practice 1 do not conflict with the rule, because neither engages with the message.
4. **Weaker questions or repeats:** no practice-to-assessment repeat by the rubric's transfer test.
   - ت1-A shares a trap with lesson 5 practice option C, "كلمة مرور قوية أستعملها في حسابي البنكي" (a strong password reused). Because the situation and the decision differ (fixing things after a leak, not choosing a password), this is near transfer, which design.md section 3 already calls "نقل القاعدة".
   - The new lesson 6 practice situation ("restart in the middle of work") sits close to ت3 and to lesson 8 practice 3, but the traps differ.
   - The team phone list practice does not repeat any scored item.
   - One change weakens a later item slightly: finding 3.

## Scores (only dimensions the changes touch; the rest were not re-scored)

- **Dimension 4, objectives: 4.** Goal line 62 now states the action with its condition, "ولو بدا من مدير أو جهة رسمية", and the code and password are scoped to س3.
- **Dimension 12, feedback: 3.** Every option in ت1, ت2 and ت4 gives a reason tied to the signal, for example "الرسالة تأتي ممن يتصل بك". The ت1 explanation lags behind its new wrong option (finding 1).
- **Dimension 13, assessment: 3.** The new wrong options are real, careful-looking errors. ت2's shape cue and the cue from ت2 into ت4 keep it from 4 (findings 2 and 3).

## Probe 1, guessing employee

- **ت1:** A smart guesser drops C by general caution, then chooses between A and B. General "don't reuse passwords" habits favour B. Under the rubric's exception this is **not exposed**, because A is a cautious-looking half-solution that breaks rule 5. Guessing difficulty is moderate.
- **ت2:** This is the most guessable of the three. B's flaw is visible from the stem ("فهو الرقم الذي اتصل عليه"). C is the widely known "hang up and call the official number". A and B share the frame "أطلب منه أن ... أولا", so C stands apart in form. **Not exposed** under the exception because A is a genuine careful-looking false check, but see finding 2.
- **ت4:** General knowledge that you never share a one-time code drops A, then B against C. B looks like a check and breaks rule 2, so **not exposed**. Guessing difficulty is moderate. The correct option is the shortest (6 words against 10 and 10), but across the nine items the shortest option is right in 3 and wrong in 3, so length is no usable cue.

## Findings

1. **Improvement, high confidence. ت1 explanation (line 466).**
   - "فغيرها في كل حساب استعملتها فيه" no longer separates the right answer from new option A, which also changes it on both accounts.
   - A learner who chose A reads an explanation that seems to approve what they did; only the option feedback corrects them.
   - To satisfy the rubric: the explanation should state the rule that decides the item, that each important account gets its own password, without repeating option B's wording.
2. **Improvement, medium confidence. ت2 shape (lines 472 to 477).**
   - Both wrong options use "أطلب منه أن ... أولا" / "Ask him to ... first", and the right answer differs in form.
   - Together with B's self-evident flaw, this makes C easy to guess.
   - To satisfy the rubric: the two wrong options should not share a frame the right one lacks, or the right one should share its opening with a wrong one.
3. **Improvement, medium confidence. A cue from one scored question to a later one, created by the new feedback.**
   - ت2-A feedback, "والرقم الظاهر قد يزيف", is seen before ت4 by anyone who chose ت2-A. It directly rules out ت4-A.
   - The impact is small: only learners who already got ت2 wrong see it, and rule 4 also rules out ت4-A.
   - ت4-B's new feedback "والرمز لا يعطى لأحد" repeats rule 4 ahead of ت8. That is the course's own rule and needs no change.
   - To satisfy the rubric: drop the spoofing clause from ت2-A's feedback. "الرسالة تأتي ممن يتصل بك فلا تثبت من هو" is enough. Or put ت4 before ت2 in the file.
4. **For the source verifier (ب1), not decided here.**
   - ت2-A feedback applies "the number shown can be faked" to a text message.
   - Source S27 in sources.md (line 133) covers caller ID only: "don't trust caller ID".
   - Design.md section 10 records that a similar claim was already narrowed to "في المكالمة". claims-4 should confirm or narrow this one. Dropping the clause as in finding 3 settles both.
5. **Improvement, low confidence. ت4-B (line 498).**
   - "لأتأكد أنه من البنك" / "so I can be sure he is from the bank" is the only option in ت4 that gives a reason. design.md section 4 bans reason wording in one option only, and `reason_cue` did not flag it.
   - The clause does help B read as a check, which serves the design.
   - To satisfy the rubric: either make the purpose implicit or record the exception in design.md.
6. **Improvement, high confidence. design.md section 4 (line 70).**
   - It still lists "تغيير كلمة مرور المتجر وحده (ت1)" as a wrong option. The file no longer has it.
   - It does not mention the new options that hold back in ت2 and ت4.
   - To satisfy the rubric: update the examples so the design matches the course.

## Strengths to keep

- ت1-A (line 460): a wrong option exactly as cautious as the right answer, which isolates rule 5.
- ت4-A (line 496): makes the boundary between the brief's س1 and س3 testable.
- Rule 3 is now word for word the same in the lesson (line 231), on the card (line 394) and in goal line 63.
