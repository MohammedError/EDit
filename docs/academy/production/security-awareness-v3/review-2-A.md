Review 2, pass A: Security Awareness v3 (the items changed after review 1)

Done on 26 December 2026 by the same independent reviewer as review 1, read only on the course.

Scope: the items changed after `review-1-A.md`. These are the scored stems of ت6 and ت9, the right-option feedback of
L4 P2, and L6 P2. I also checked that nothing else in the revision touches pass A. The rest of review 1 stands.

Method:
- I read the word-level diff of `security_awareness_v3.py` against the version reviewed in review 1.
- I compared the scored items with v2 again, field by field, with the same read-only script outside the repository.
- I checked every scored stem for content words it shares with an option.
- I ran the lint: `C:\Projects\EDit\.venv\Scripts\python.exe docs/academy/programs/lint.py security_awareness_v3`. It
  gave 0 errors, 0 warnings and 16 notes, with exit 0. The guessing chance is 4 percent, and the only new note is two
  shared six-word phrases with `ai_at_work_v3`.
- I read `revision-1.md` only after judging the items, to confirm its scope matched the diff. It does.

---

Pass: A (second review)

Decision for this pass: **accept.** Rubric section 6, accept rule:
- Every gate in this pass passes.
- Every critical dimension in this pass (3, 4, 13) is at 3 or more.
- No dimension is at 1, and none is at 2.

## The changed items

| Item | Now | Verdict |
|---|---|---|
| ت9 stem | «ماذا تفعل» / "What do you do", the v2 stem | It shares no word with any option. The cue of review 1 finding 1 is gone, also at the retake. |
| ت6 stem | «ماذا تفعل بهذه الرسالة» / "What do you do with this message" | Neither «الرسالة» nor "message" appears in any option. The weak echo of review 1 finding 4 is gone. |
| L4 P2 right-option feedback | «كلمة المرور تبقى عندك ولو كان مديرك هو المرسل فعلا» / "Your password stays with you even if your manager really sent the message" | It is unambiguous: the password is never given, even to a manager who did send the message. It matches س3 and the card line. The two wrong-option feedback lines are unchanged and say the same rule. |
| L6 P2 | Now about which updates to install, not when: the phone system update is installed and three app updates are left. The right option is «أثبتها هي أيضا» / "Install them too". | It no longer previews ت3: there is no timing trade-off and no "end of the week" option. It previews no other scored situation, since none is about app updates. It still exercises س6, so ب3 holds. |

Stem check over all nine scored items: no stem shares a content word with its right option. ت7's «النموذج» / "the form"
appears only in a wrong option (the lure the manager announced), so it points away from the key. This was already
judged in review 1.

## Retake path

- The v2 comparison shows that only stems and right-option feedback differ from v2. Situations, options, the right
  answers, all eighteen wrong-option feedback lines, the explanations, the cues, one attempt and the pass mark (75, so 7
  of 9) are unchanged.
- No scored right-option feedback changed since review 1.
- Wrong-option feedback still names only its own flaw, as accepted in v2 `review-6-feedback.md`. It is what stays on
  screen until the retake.
- With ت6 and ت9 now neutral, a learner at the retake sees no stem cue.
- Cross-item leakage through right-option feedback between ت2, ت4 and ت7 is the known limit in `retakes.md`. It is no
  worse than before.

## Gates

- **ب3 objective alignment: pass.** Every behaviour still has a practice and a scored question. L6 P2 now practises the
  scope of س6 (S8: "Install updates for your devices and apps").
- **ب4 assessment integrity: pass.** The local failure at ت9 is fixed. No stem echoes the right option. Wrong-option
  feedback is unchanged and names only its own flaw. The explanations are unchanged. There is no length cue (lint), the
  guessing chance is 4 percent, and the pass mark is justified and stated as a condition for passing.
- **ب7 training is the answer: pass.** Unchanged.

Outside this pass (seen, not decided):
- ب1, for the source verifier: L6 P2's feedback says more than S8. One line is «تحديث النظام يحمل إصلاحات النظام
  وحده» / "carries fixes for the system alone". The other is «وإصلاحه لا يصل إلا بتحديث التطبيق نفسه» / "arrives only
  in the update for that app". The pack supports installing updates for devices and apps, but not the words "alone" and
  "only".
- Two ب1 notes from review 1 are now resolved in the text. L1 says «كثيرا ما تطلب». L4 names «رمز الدخول الذي يستعمل
  مرة واحدة» without saying where it arrives.

## Scores

Only the dimensions the changes touch are re-scored. Dimensions 3, 4, 11 and 14 stay at 4, as in review 1.

- **12 Quality of feedback: 4** (it was 3). All three reasons in review 1 are fixed:
  - L4 P2 is now unambiguous (above).
  - L5 P1's right feedback no longer restates the option: «يسهل عليك تذكرها / ولا يجد فيها من يعرفك شيئا يخمنه».
  - L8 P3's third feedback now names its own flaw: «جهاز العمل يحتاج الإصلاحات نفسها التي يحتاجها أي جهاز».
- **13 Strength of the assessment: 4** (it was 3).
  - The ت9 cue is gone, and ت3 is no longer rehearsed by a practice item.
  - The new L4 line «وحتى الرقم الظاهر على الشاشة قد يزيف» now prepares ت4's first wrong option, which review 1 finding
    5 asked for (S27).
  - The situations are new, the wrong options are careful-looking half-solutions, and the guessing chance is 4 percent.

## Probes (changed items only)

- **1. The guessing employee:** ت9 is still the item where general caution helps most. Both of its wrong options are
  half-solutions that break س4, and the stem no longer adds a cue, so it meets the rubric's exception.
- **2. Transfer:** ت3 is again the only place the "critical update, but not now" decision appears. It now measures
  transfer of س6, not memory of a practice item.

## Findings

No new blocking or important finding.

1. **Improvement. Confidence: medium.**
   - Location: L6 P2 feedback.
   - What is wrong: the words "alone" and "only" go past S8 (see outside this pass).
   - What would satisfy the rubric: soften them, or leave them to the source verifier.
2. **Improvement, carried from review 1, not counted.**
   - Location: ت2, ت4, ت7.
   - What is wrong: they still share one rule, so a right-option feedback seen on one can settle another's retake.
   - What would satisfy the rubric: only parallel questions remove this (`retakes.md`).

## Strengths to keep

1. The fix of ت9 went back to the v2 stem rather than inventing a new one. This was the smallest change that removes the
   cue.
2. L6 P2 now teaches a distinct point of س6, the scope of what to update, with three real mistakes: «أتركها فتحديث
   النظام يكفي», «أثبت منها ما أستعمله كثيرا فقط», and the right move.
