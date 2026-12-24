Small-job review: corrected lessons in two published courses

Saved as returned by the course reviewer on 24 December 2026 (small job under the skill's "Small jobs and published courses"). What was done with each finding is in `corrections.md`.

Pass: B, limited to ب6, the pass-wording part of ب4, and dimensions 15 and 16 (advisory) on the changed lessons. I did not score anything else.

**What I read:** the agent file, rubric.md, register.md, platform.md, SKILL.md, corrections.md, internal-sources.md and both program files. To find the changed lines, I compared each program file with its published copy in C:\Projects\EDit\docs\academy\programs\. For calibration I also read evals/briefs/brief_devices.md, brief_marketing.md, evals/runs/review_d_B_1.md, review_f_B_1.md and results.md. No owner decisions are recorded yet. I was given no lint output and did not run lint.

Locations count module (M), lesson (L) and block (b) from 1. Line numbers are lines of the content-engine files.

---

## 1. workplace_devices.py: M3 L3 "If a device is lost or stolen" and M4 L1 b1

**Decision: revise.** Rubric section 6 says a gate that fails in specific places means revise. ب6 fails at one step, and it can be fixed in place without changing the concept. If the owner confirms that every work device is centrally managed, so the step cannot cause harm, ب6 passes and the decision becomes accept.

### Gates

**ب6, safety and privacy: fail, local to one step, confidence medium.**
- **What now passes:**
  - Step 1 (line 214) defers to the company and gives the employee a fallback: "انسخ بيانات العمل احتياطيا بانتظام بالطريقة التي تعتمدها شركتك وإن لم تعرفها فاسأل مديرك".
  - Step 5 (line 218) adds reporting the loss: "وأبلغ شركتك بفقد جهاز العمل فورا بالطريقة المعتمدة فيها".
  - The practice key (line 225) now has both actions: "أغير كلمات مرور الحسابات المفتوحة فورا وأبلغ شركتي".
  - The lesson invents no channel, storage location or deadline. It holds no personal data and no confidential information.
- **What fails:** step 2 (line 215), which is unchanged. See finding 1.

**ب4, pass wording only: pass.**
- M4 L1 b1, lines 238 and 240: "تحتاج إلى ثلاث إجابات صحيحة للنجاح في الدورة" / "You need three right answers to pass the course".
- This matches platform.md section 4. There are four required one-point questions and the pass mark is 75, so three of four is exactly 75.
- Both languages say the same thing, and both read naturally.

### Scores (advisory)

**15, no padding: 3.**
- Changed step 1 and new step 5 each serve behaviour 7 and the ب6 fix. Deleting either would cost something.
- The line "وإن لم تعرفها فاسأل مديرك" gives the employee an action.

**16, language: 3.**
- The changed lines mostly sound like a colleague talking, for example "Changing the passwords keeps out whoever finds the phone".
- It is not 4 because of findings 3 and 4.

### Findings

**1. Blocking (local ب6). Confidence medium. M3 L3 b2, step 2 (lines 215 and 220).**
- **The line:** "فعل ميزات تحديد موقع الجهاز وقفله أو مسحه عن بعد" / "Turn on features to find and lock or erase the device remotely".
- **What is wrong:**
  - On a work device, this setting belongs to whoever manages the devices.
  - A non-technical employee who follows it on a work phone or laptop that is not centrally managed would sign in with a personal account.
  - That gives a personal account the power to locate, lock and erase a company device. It can tie the device to the employee, and it can start syncing work data to a personal cloud.
  - Step 1 was fixed to remove exactly this kind of harm.
  - The calibration review of this lesson (review_d_B_1.md, finding 1) named this step as a condition for passing ب6. The correction fixed the other two conditions but not this one.
- **What would satisfy the rubric:** treat the step like step 1. The employee checks that find, lock and erase are set up on the work device in the way the company approves, and asks the manager if they don't know. It is not something the employee sets up alone.

**2. Important. Confidence high. M3 L3 b2, step 5 (lines 218 and 223).**
- **What is wrong:**
  - "In the way it approves" defers correctly, but unlike step 1 it gives no fallback.
  - corrections.md records the reporting channel as a gap: "طريقة الإبلاغ عن رسالة أو حادثة أو جهاز مفقود، ومن يتلقاه".
  - An employee who doesn't know the channel finds that out at the worst moment.
  - This is not a ب6 failure on its own, because nothing in the step causes harm if followed. It belongs under ب2.
- **What would satisfy the rubric:** the manager question, ideally as a preparation step, in line with the lesson's own opening line "الاستعداد قبل الفقد يقلل الضرر بعده". The employee finds out now how a lost device is reported, and asks the manager if they don't know.

**3. Improvement. Confidence medium. Steps 1 and 5 (dimension 16).**
- **What is wrong:**
  - A numbered step starts with "و" / "And".
  - "بالطريقة المعتمدة فيها" / "in the way it approves" is stiffer than step 1's "بالطريقة التي تعتمدها شركتك".
  - In English, step 1's "if you do not know it" is awkward, because "it" points back to "the way".
- **What would satisfy the rubric:** each step stands alone with no connector, and both steps use the same plain wording.

**4. Improvement. Confidence medium. M3 L3 b3 correct-option feedback (line 226), and b1 (line 211) (dimension 16).**
- **The feedback:** "على من يجد الهاتف والإبلاغ يتيح". With no punctuation, "الهاتف والإبلاغ" first reads as one phrase. The English "whoever finds the phone and reporting lets" has the same snag.
- **The b1 line, unchanged:** "يحفظ بياناتك وميزات قفل الجهاز" has the same join problem. It also still says "بياناتك" (your data) while step 1 now says "بيانات العمل" (work data).
- **What would satisfy the rubric:** each reason reads as its own sentence on first reading, and b1 uses the same words as step 1.

### Strengths to keep
- **Step 1** handles the missing company fact exactly as the house rule asks. It names no storage location and gives a manager fallback.
- **The practice feedback** says why reporting matters, not only that the employee should report: "والإبلاغ يتيح لشركتك حماية بيانات العمل".

---

## 2. responsible_marketing.py: M3 L1 "Marketing messages and consent" and M4 L1 b1

**Decision: accept, for the changed lessons only.** Both gates in scope pass, and the advisory dimensions are at 3. Under rubric section 6, findings 5 and 6 go to the owner as notes. The course's assessment redesign is still pending in corrections.md. The fact check of the changed claim is still required (see "Points for other checks" below).

### Gates

**ب6, safety and privacy: pass, confidence medium, with finding 5.**
- No personal data. The practice situation names no one: "طلب عميل إلغاء اشتراكه".
- No confidential information.
- The company's decision stays with the company (line 135): "وما تسمح به الشركة في رسائلها التسويقية قرار تحدده سياستها".
- The steps are cautious: an unsubscribe in every message, and stop after an opt-out.
- The new clause names no exception and no policy content, so it invents no procedure.

**ب4, pass wording only: pass.**
- M4 L1 b1, lines 179 and 181: "تحتاج إلى ثلاث إجابات صحيحة للنجاح في الدورة" / "You need three right answers to pass the course".
- The arithmetic is the same as for devices: pass mark 75, four required questions.

### Scores (advisory)

**15, no padding: 3.**
- "بالبريد الإلكتروني" (line 133) removes a misreading, and the pass-wording line does a job.
- The exception clause serves accuracy, but as written it gives the employee no action (finding 5).

**16, language: 3.**
- "بالبريد الإلكتروني أو الرسائل النصية" is natural and now matches "by email or text".
- The pass-wording line is natural in both languages.
- It is not 4 because of finding 6.

### Findings

**5. Important. Confidence medium. M3 L1 b2, step 1 (lines 139 and 144).**
- **The clause:** "إلا في الاستثناءات المحدودة التي تسمح بها القواعد وسياسة شركتك" / "except in the limited cases the rules and your company policy allow".
- **What is wrong:**
  - It fixes the accuracy problem, but it turns it into a permission the employee cannot use safely.
  - It doesn't say which rules apply. b1 cites UK rules "مثلا" and the Saudi personal data law without its marketing terms.
  - It doesn't say what the exceptions are, or what to do when unsure.
  - The company's marketing policy is a recorded gap in corrections.md, and the brief says "لا توجد بها وثيقة معتمدة".
  - An employee with no marketing background could decide alone that an existing customer is an exception.
- **Why it is not a ب6 failure:** the clause also requires company policy to allow the case, and b1 line 3 says the company decides.
- **What would satisfy the rubric:**
  - The default stays: only people who agreed.
  - Any possible exception becomes a question to the manager before sending.
  - This matches the rule for company facts with no approved document.

**6. Improvement. Confidence medium. Same step (dimension 16).**
- **What is wrong:**
  - In English it is one 22-word instruction with an undefined "the rules".
  - The Arabic "الاستثناءات المحدودة التي تسمح بها القواعد" reads as legal wording, not the way a colleague would say it.
- **What would satisfy the rubric:** the default rule on one line, and the manager question on its own line. Fixing finding 5 would likely fix this too.

### Strengths to keep
- **"بالبريد الإلكتروني"** removes the paper-mail misreading and matches the English and the source.
- **The lesson leaves the company's decision with the company** ("قرار تحدده سياستها") and invents no policy.

---

## Points for other checks (not decided here)

**ب1, for the source verifier:**
- The devices feedback "يقطع الطريق على من يجد الهاتف" / "keeps out whoever finds the phone" may claim too much. A changed password does not always end sessions already open on the lost phone. The calibration review flagged the old wording, and the new wording keeps the claim.
- Some source entries have no dates: CISA_PHYSICAL in devices M3 L3 b4, and ASA_DATA and SDAIA in marketing M3 L1 b4. platform.md says the helper then writes the launch courses' date.
- Whether "the limited cases the rules allow" holds under Saudi rules. The skill requires a fact check of this changed claim.

**ب2, for the verifier and the owner:**
- Devices step 2 and step 5.
- Marketing "سياسة شركتك".

**Pass A / ب3, alignment with the brief:**
- Devices behaviour 7 in the brief doesn't include reporting, but the lesson and the practice key now require it.
- Marketing behaviour 5 in the brief says "لمن وافق فقط", but step 1 now allows exceptions.

**Lint:**
- In the devices practice, the correct option is now the longest of the three.
- The distractor "لا أفعل شيئا لأن الهاتف مقفل" carries a reason.
- Both are for the lint's `length_cue` and `reason_cue` checks. It is an unscored practice item.
