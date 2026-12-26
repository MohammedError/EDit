# Revision 1: Security Awareness v3 after review 1

25 December 2026. Review 1: pass A **revise** (gate ب4 fails at ت9 only), pass B **accept** (`review-1-A.md`,
`review-1-B.md`). This is the one revise cycle. Lint after it: 0 errors, 0 warnings, 16 notes (`lint.txt`; guess chance
4 percent, no image, shared phrases). A script compared the scored items with v2 again: situations, options, right
answers, wrong-option feedback, explanations, cues, one attempt and the pass mark are unchanged. Every rule notice still
ends on its rule.

## Must fix

| # | Finding | Change | Why it now holds |
|---|---|---|---|
| 1 | A1: ت9 stem «ماذا تفعل في هذا النظام» echoed the right option and stayed on screen at the retake (ب4) | Restored the v2 stem «ماذا تفعل» / "What do you do" | The stem shares no word with any option. Also A4: ت6 stem «بهذا البريد» became «بهذه الرسالة» / "this message", a word in no option |
| 2 | A2: L4 P2 right feedback «فسيخبرك بنفسه» could read as permission once the manager confirms | «كلمة المرور تبقى عندك ولو كان مديرك هو المرسل فعلا / واتصالك برقمه المحفوظ يكشف هل أرسل الرسالة أصلا» | Says the password is never given, even to a real manager (S31), and keeps the consequence style |
| 3 | A3: L6 P2 rehearsed ت3 (later today against end of week) | New L6 P2 on scope, not timing: the phone system update is installed and three app updates are left; options leave them, install them, install only the most used | Its right answer is not a timing pattern, so ت3 again measures transfer. Facts from S10 and S8 (`claims.md`) |
| 4 | B1: recurring sayings | «يحميك ويحمي غيرك» 5 to 2 (L3 P2 right option, scored ت6). «من يتلقى البلاغ» 6 to 2 (L7 checklist, scored ت5). "does not prove who" 5 to 2 (scored ت4 explanation and ت7 wrong option, left as reviewed in review 6). Each L3 P2 option now has its own feedback; L2 and L7 endings and L4 P1 feedback say new things | At most one occurrence per lesson, and the scored lines untouched |
| 5 | B2: English that followed the Arabic | "Yes this is time pressure"; "It is signed by human resources"; L1 P2 right feedback rewritten; L2 lead rewritten (also B7: «هذا الاحتيال يشبه يوم عمل عادي» replaced, object first); "That line is there to stop the check that would expose the request"; L7 choices "on the real site of that account" and "Report it to my company now the approved way"; the summary run-on split | Written for an English reader with the same facts |

## Improvements taken in the same edit

- **A5:** L4 text now says the number on the screen can be faked, so do not take it as proof of who is calling (S27,
  FTC_SMALL added to L4 sources). ت4 no longer depends only on its own feedback for this.
- **A12 notes:** L5 P1 right feedback no longer restates the option; L8 P3 third feedback now names its own flaw (a work
  device needs the same fixes).
- **B3:** L2 scenario choice feedback is now what happens next ("You dial and someone answers on the first ring",
  "You send your reply and wait"); the naming moved to the endings and the text after the scenario. The poor ending is
  true for both paths that reach it.
- **B4:** L7 good ending is true for the direct path and the late path through the scan: «وكل دقيقة بين الخطأ وتغيير
  كلمة المرور كانت وقتا في يد من أخذها».
- **B5:** L8 P1 right feedback no longer names the card line (the reveal after P2 does it once). The L9 closing notice
  keeps only the manager line, with a callback to the first minutes, instead of repeating L8's last line.
- **B6:** L1 details title «هل كنت تتوقعها» became «هل يجعلها توقيتها تبدو متوقعة» / "Does its timing make it seem
  expected", matching its body.
- **B7:** «ضغط الوقت»; «هل تتكلم باسم جهة رسمية أو شخص كبير»; L4 «فلا تعط الرمز لأحد» (active, one reading); L7 quiet
  ending «وكلما عرفوا أبكر استطاعوا أن يساعدوا أبكر».
- **B8 (partly):** the two long L1 lines the review quotes are split into two lines each. Other long lines stay; a
  full pass on phone width belongs to the local preview.
- **B9:** the colleague is "he" throughout (L3 P3 now matches L5 and L8).
- **Pass A, outside the pass (ب1):** L1 «كل رسالة احتيالية تريد» became «الرسالة الاحتيالية كثيرا ما تطلب» (S3 says
  "often"); L4 lead no longer says where the code arrives (S28 says only one-time password).

## Not changed

- Scored items beyond the two stems (A6 is the known limit of ت2, ت4 and ت7, recorded in `retakes.md`).
- QR codes (A transfer probe) are not added: the brief does not name them.
- Owner questions from pass B stay open: which scams staff really receive, and one small company detail for L2 or L4.

The items changed here (ت6 and ت9 stems, L4 P2, L6 P2) need the short second review the rubric asks for.

## Claims check fixes

Applied on 26 December 2026 from `claims-check.md`, "What must change", in both languages. No scored item was touched.

1. Row 19, L2 P2 second option feedback, first line: «إن كان الطلب مزيفا فقد يضيع المال قبل أن تتأكد» / "If the
   request is fake the money may be gone before you check".
2. Row 23, L3 P1 right feedback, first line: "you will find it" became "you can check it" («فتستطيع أن تتحقق منها»).
3. Row 34, L4 P1 right feedback, second line: «فستعرفها حين تتصل بالدعم عبر قناة تعرفها» / "you will find out when you
   contact support through a channel you know".
4. Rows 57 and 58, L6 P2: first option feedback no longer says "alone" («تحديث النظام لا يغني عن تحديثات التطبيقات»);
   right feedback second line no longer says "only" («ويصل إصلاحه حين تثبت تحديث التطبيق»).
5. Row 66, L8 P1 right feedback, first line: "you can check it on the official website of the organisation".
6. Row 69, L8 P3 right feedback: the unsupported second line about choosing the install time is deleted in both
   languages.
7. Row 70, L8 P3 third option feedback, first line: «جهاز العمل يحتاج الإصلاحات الأمنية كأي جهاز آخر» / "A work device
   needs security fixes like any other device".

Not changed: the L8 P3 right option text still says "choose a convenient time to install"; the check asked only for
the feedback line. Lint after the fixes: 0 errors, 0 warnings.

- Claims check row 69, completed by the principal: the L8 P3 right option itself no longer says the colleague chooses an install time (no source says automatic updates let a user pick it); it now reads «يعيد تشغيل التحديث التلقائي في حاسوبه» / "Turn automatic updates back on for his computer". Practice item, not scored.
