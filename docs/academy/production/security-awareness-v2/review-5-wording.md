# Review 5: the wording edits made after review 4

Independent reviewer (a separate agent that did not write the course, read only), 24 December 2026. Scope: the five
edits listed in `design.md` section 10 after «بعد مرور التأكيد», which no review had seen. Method: `course-reviewer.md`
and `rubric.md`; sources opened where the edit cites them.

Lint at review time: 0 errors, 0 warnings, 8 notes. The chance of passing by guessing was 1 percent.

| Edit | Verdict | Reason |
|---|---|---|
| ت1 explanation names the deciding rule | OK | Supported by S5, S9 and S32. It says the rule in different words from the right option, and no longer seems to approve option A. Nothing leaks to later questions. |
| ت2 second wrong option «أؤكد بياناتي إن ذكر رقم خطي بنفسه» | DEFECT, important | The condition is always met, because the caller dialled your number and its own feedback says so. Common sense rejects the option, so ت2 narrows to two options. This breaks the design rule that wrong options are false checks, and the banned habit «بدائل يرفضها أي شخص بالمنطق العام». |
| ت2 first wrong option feedback no longer mentions a faked number | OK | Follows from lesson 2. It no longer gives away ت4. |
| «قد يجربها» in ت1 option A feedback | OK | Matches S9 "can try". Optional: «كلمة مرور واحدة» and "may try", as lesson 5 says. |
| NCSC "Recovering a hacked account" cited in lesson 7 | Course text OK. The record is wrong. | The page supports changing the password of a hacked account, and of every account with the same password (section 3). It does not say "from the official site, not the link": that line is in section 8, about banks and shops. The lesson 7 step stands as an inference with CISA S3. The page gives no urgency, which comes from FTC S26. |

**Verdict: accept after these fixes.** All of them were applied on 24 December 2026:
- ت2 option: «أؤكد بياناتي إن ذكر رقم هويتي بنفسه» / "Confirm my details if he states my ID number himself".
  Its feedback: «رقم هويتك قد يكون وصل إليه بطريقة أخرى فمعرفته لا تثبت من هو» / "Your ID number may have reached
  him another way so knowing it does not prove who he is". This is supported by S1 and S32, as in lesson 4.
- ت1 option A feedback: «كلمة مرور واحدة» and "may try".
- `design.md` section 10 and `claims-4.md` corrected about what S14 says. `register.md` records the dates of the v2
  sources.

On the open question for ت5 (whether to wait before changing a password): S14 never says to wait for anyone's
instructions, so it does not support the wrong option ت5 A. No approved company document says otherwise.
