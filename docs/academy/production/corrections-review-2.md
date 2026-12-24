Small-job review 2: corrected lessons in two published courses

Saved as returned by the course reviewer on 24 December 2026, after the fixes for `corrections-review-1.md`. Decision: accept for the changed lessons of both courses. Its three improvement findings were applied afterwards as wording changes only: the devices step now reads «تأكد أن ميزة تحديد موقع جهاز العمل وقفله ومسحه عن بعد تعمل بالطريقة التي تعتمدها شركتك», the English feedback no longer runs two clauses together, and the marketing step says «فقط» and sends doubt about consent to the manager too. Finding 3 for devices (personal safety when a stolen device shows a location) was not added, because no cited source supports a line on it yet.

Scope: this was a reviewer pass on the changed lessons only, using Read, Grep and Glob. I found the changes by comparing each file in C:\Projects\EDit-content-engine\docs\academy\programs\ with its published copy in C:\Projects\EDit\docs\academy\programs\. I judged gate ب6, the pass-wording part of gate ب4, and dimensions 15 and 16 (advisory, changed lines only). The critical dimensions and the assessment design were out of scope and are not scored, so both "accept" decisions below cover these lessons only, not the whole course.

== Course 1: workplace_devices.py ==

What changed:
- Lesson "If a device is lost or stolen" (lines 211 to 241):
  - The text now speaks of "work data" instead of "your data".
  - The steps went from 4 to 7. Backups and remote find, lock and erase now follow "the way your company approves". Three steps were added: find out now how to report a lost device, ask your manager, and report the loss straight away.
  - The right practice option now adds "tell my company".
  - A new source was added: NCSC_END_USERS, with both dates.
- Assessment introduction (lines 245 to 248): "لإكمال الدورة / to complete the course" became "للنجاح في الدورة / to pass the course".

Decision for the changed lessons: accept.
Rubric rule: every gate in scope passes, no dimension is at 1, and the advisory dimensions are at 3 and 4. The three findings are improvements, and under rubric section 5 the decision comes from the section 6 rule, not from how many findings there are.

Gates:
- ب6 safety and privacy: pass.
  - Line 218: "انسخ بيانات العمل احتياطيا بانتظام بالطريقة التي تعتمدها شركتك" (Back up work data regularly in the way your company approves).
  - Line 219: remote find, lock and erase is "معد بالطريقة التي تعتمدها شركتك" (set up in the way your company approves).
  - Line 221: "إن لم تعرف شيئا من ذلك فاسأل مديرك" (If you do not know any of this ask your manager).
  - Line 224: "أبلغ شركتك بفقد الجهاز فورا بالطريقة التي تعتمدها" (Report the lost device to your company straight away in the way it approves).
  - The lesson invents no channel, tool or timeline. No step causes harm if followed on a work device. The published steps "انسخ بياناتك المهمة احتياطيا" and "فعل ميزات تحديد موقع الجهاز" could have sent work data to personal storage, or tied a work device to a personal account; both are now routed through the company. Reporting to the company was missing and is now present in the steps and in the right practice option (line 233).
  - Personal data and secrets: none.
- ب4, pass-wording part only: pass.
  - Lines 246 and 248: "تحتاج إلى ثلاث إجابات صحيحة للنجاح في الدورة" / "You need three right answers to pass the course".
  - The arithmetic holds: four required questions at 1 point each, with a pass mark of 75, so 3 of 4 is exactly 75. This matches how the platform works: passing needs completion plus a score at or above the mark.
  - No other line in the file still says completion decides the result. The only remaining "أكمل" is the unrelated option at line 154.

Scores (advisory, changed lines only):
- Dimension 15, no filler or repetition: 4.
  - Each added line passes the deletion probe. Line 220 ("Find out now how to report") prepares the employee before a loss; line 224 is what they do after one.
  - The phrase "in the way your company approves" appears three times, and each time it stands in for a company fact that has no approved document, so it has a job.
- Dimension 16, language: 3.
  - Most changed lines are natural, for example "اعرف الآن كيف تبلغ شركتك عن فقد جهاز العمل" and "Regular backups keep work data safe".
  - It loses a point for the English feedback at line 234 (finding 1) and the noun-heavy Arabic line 219 (finding 2).

Findings:
1. Improvement, medium confidence. Line 234, English feedback of the right practice option.
   - Problem: "helps stop whoever finds the phone from getting into your accounts and telling your company quickly lets it do more to protect work data". With no punctuation, "and telling your company" first reads as a second thing being stopped. Also, "do more" compares with nothing, and the Arabic says only "يتيح لها حماية بيانات العمل" (lets it protect work data).
   - What would satisfy the rubric: two separate statements, or a reordering so the clauses cannot run together, carrying the same meaning as the Arabic.
2. Improvement, medium confidence. Line 219, Arabic step.
   - Problem: "تأكد أن تحديد موقع جهاز العمل وقفله ومسحه عن بعد معد بالطريقة التي تعتمدها شركتك" is a heavy chain of nouns, which goes against writing.md ("Prefer verbs to heavy nouns"). Without tashkeel, "معد" can be read more than one way, and writing.md says to rewrite in that case rather than trust context.
   - What would satisfy the rubric: a line led by a verb, with no ambiguous word, keeping the same meaning and "بالطريقة التي تعتمدها شركتك".
3. Improvement, low confidence. The whole lesson, which covers theft and now has the employee check that remote finding is set up.
   - Problem: the lesson says nothing about the employee's own safety if a stolen device shows a location. This is not a gate failure, because no step tells them to go and get it.
   - What would satisfy the rubric: one line saying not to try to recover a stolen device yourself and to tell the company. Add it only if a listed source supports it, and without naming a police or company procedure that has no document.

Strengths:
- Lines 218 to 224 use exactly the required pattern for missing company facts: "the way your company approves" plus a question for the manager. They also remove the published version's risk of personal backups and personal remote-wipe setup on a work device.
- The line 233 feedback hedges ("يساعد على منع", helps stop) instead of claiming that a password change stops all access.

Seen outside this pass, not decided:
- For the lint: the right practice option is now much longer than the two wrong ones (8 Arabic words against 5 and 6; 14 English words against 8 and 7). It is a practice question, not a scored one.
- Assessment design (pending redesign): the unchanged line 245 says "أربعة مواقف / Four situations", but none of the four questions has a situation.
- For the source verifier: the newly cited NCSC_END_USERS page (published 24 September 2016) should back the reporting step and the claim in line 234. Whether that page is still current is theirs to decide.

== Course 2: responsible_marketing.py ==

What changed:
- Lesson "Marketing messages and consent" (lines 132 to 158):
  - Line 133: "بالبريد" became "بالبريد الإلكتروني". Bare "بالبريد" reads as postal mail; the English already said "email".
  - A new step at lines 140 and 146: "إن ظننت أن حالة ما مستثناة فاسأل مديرك قبل الإرسال" / "If you think a case may be an exception ask your manager before sending".
- Assessment introduction (lines 181 to 183): "to complete" became "to pass", in both languages.

Decision for the changed lessons: accept.
Rubric rule: every gate in scope passes, the advisory dimensions are at 4, and the only finding is an improvement.

Gates:
- ب6 safety and privacy: pass.
  - Line 135: "وما تسمح به الشركة في رسائلها التسويقية قرار تحدده سياستها" (what the company allows in its marketing messages is a decision for its own policy). This leaves company rules to the company.
  - The new step at line 140 means the employee no longer judges the legal "استثناءات محدودة" (limited exceptions) at line 133 alone; they ask the manager before sending.
  - No step, if followed with customer data, causes harm. Every step points toward consent, easy opt-out and a clearly named sender.
  - No invented procedure, no personal data, no secrets.
- ب4, pass-wording part only: pass.
  - Lines 181 and 183: "تحتاج إلى ثلاث إجابات صحيحة للنجاح في الدورة" / "You need three right answers to pass the course".
  - Same arithmetic: four 1-point required questions with a pass mark of 75. No completion wording remains anywhere in the file.

Scores (advisory, changed lines only):
- Dimension 15: 4. The new step is the only practical handle on the exceptions the text mentions, so it would be missed if deleted.
- Dimension 16: 4.
  - "إن ظننت أن حالة ما مستثناة فاسأل مديرك قبل الإرسال" is something a colleague would say, and so is its English line.
  - "بالبريد الإلكتروني" removes the postal reading and matches the English.

Findings:
1. Improvement, medium confidence. Line 139, step 1 (unchanged, but inside a lesson that is in scope for ب6).
   - Problem: the Arabic "أرسل رسائل التسويق لمن وافق على استقبالها" lacks the limit the English has ("only"). Neither language tells an employee with no marketing background how to know who agreed. The new step covers doubt about exceptions, not doubt about consent.
   - What would satisfy the rubric: the Arabic carries the same limit (for example "فقط"). The consent check should be tied to the company, using the "the way your company approves" pattern plus a question for the manager when unsure, without inventing a list or a tool.

Strengths:
- Line 140 handles a legal judgment the right way: an exception goes to the manager before sending, not to the employee's own reading of the law.
- The line 133 fix brings the Arabic in line with the English and the ASA source in one word.

Seen outside this pass, not decided: in the unchanged assessment, two of the four questions are recall with no situation, even though the introduction says "Four situations". This belongs to the redesign already logged as pending.
