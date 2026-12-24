Claim check, cycle 3: Security Awareness v2 and the devices correction

Saved as returned by the source verifier (claim mode, targeted re-check) on 24 December 2026. Result: no claim unsupported, four minor wording points partly supported. What was done with each is in `design.md` section 10.

Scope: I read the source-verifier agent file, references/sources.md, design.md section 9, claims-2.md, sources.md (the pack), security_awareness_v2.py and workplace_devices.py. I opened these pages again today (24 December 2026) through the page reader: S31 NCSC Advice for End Users, S32 NCSC Data breaches, S15 FTC phishing, S27 FTC small business, S17 FTC bank code alert, S26 FTC tech support, S21 NCSC payment fraud, S11 NCSC "If you've shared", S1 NCSC spot scams, S3 CISA phishing, S5 NCSC three random words, S6 CISA passwords, S7 CISA MFA, S9 NCSC protect your accounts, S10 CISA updates, CISA physical security, NCSC protect your devices and NCSC top tips. I edited nothing and ran nothing.

Overall result: no claim is unsupported. Four wording points are partly supported and all are minor. Two notes need no change.

## 1. Corrections listed in design.md section 9

| # | Location | New wording | Verdict | Source and verbatim excerpt |
|---|---|---|---|---|
| 1 | L4 text, L4 sources, goal, assessment sources | Never give your password to anyone, even your manager or a colleague | Supported | S31 (cited in L4 and the assessment): "Whatever the reason, you must never disclose your password to anyone" / "(including IT support staff, your manager, or a colleague), either in person, by phone, or by email or text message." |
| 2 | Assessment, bank call explanation | "The name and number shown on a call can be faked" | **Partly supported** | S27 (cited): "Since scammers often fake their phone numbers, don't trust caller ID." It covers the number and tells you not to trust caller ID, but it never says the name is faked. S17 says nothing about caller ID. See the correction below. |
| 3 | L7 steps, practice, rule 7; assessment Q5 | Change it at once and report it straight away | Supported | S26: "If you gave your username and password to a tech support scammer, change your password right away." S21 (L7): "Report it to your IT department or person as soon as you can". In the assessment, S31 says "it is important to take action promptly" and "must be changed immediately", and S11 says "Contact your IT department and let them know." The phrase "the first step" is gone. |
| 4 | L7 step, L8 bank practice | Contact your bank at once | Supported | S17, now cited in L7 and L8: "If you get a call, text, or message like this, tell your bank or fund right away." / "Especially if you moved money or shared a verification code." The second line matches the L8 situation exactly. |
| 5 | L8 updates practice | Makers keep finding and fixing weaknesses, and updates are how the fixes reach your device | Supported | S10: "The people who make your phone, computer and apps are continually finding and fixing security weaknesses." / "Technology providers issue software updates to "patch" security weak spots as quickly as they can." |
| 6 | L8 logo practice | A logo does not prove who sent the message, because a scam can use the real logo | Supported | S15 (now in L8): "Here are signs that this email is a scam, even though it looks like it comes from a company you know" / "and even uses the company's logo in the header:" |
| 7 | Updates text, Q3 explanation, goal (English) | "especially critical ones" | Supported | S10: "When notified about software updates, especially critical updates, be sure to install them as soon as possible." |
| 8 | L3 practice feedback | Reporting protects you and others, so deleting alone is not enough | Supported | S3: "Instead, report the phish to protect yourself and others." S3 also lists "Delete the message." as the next step. |
| 9 | L3 steps | "the report option usually found near the sender address" | Supported | S3, verbatim from the cycle 2 reading today; today's re-read confirms the same wording: "Typically, you'll find options to report near the person's email address or username." |
| 10 | Q7 explanation | A scammer may use news or an expected event | Supported | S1: "Are you expecting to see a message like this?" / "Criminals often exploit current news stories, big events or specific times of year (like tax reporting)" |
| 11 | L2 practice feedback | Authority and urgency are both signs of a scam | Supported | S1 lists both as signs: "Criminals often pretend to be important people or organisations to trick you into doing what they want." and "Are you told you have a limited time to respond". |
| 12 | Q2 explanation | "are signs of a scam in this call" | Supported | S1: "Criminals often threaten you with fines or other negative consequences." S3: "Requests to send personal and financial information". |
| 13 | Updates text | "criminals" | Supported | S10: "Avoid becoming an easy target for online criminals." |
| 14 | Q1, assessment sources | S32 added for the leaked password | Supported, with a note | S32: "if this is a password that you still use, you should change it as soon as you can" / "if any of your other accounts use the same password, you should change them as well". Note: on S32 these lines sit under "Actions to take following a breach", but they are triggered by "a suspicious message that includes a password you've used in the past". S9 ("If criminals gain access to one account, they can try the same password on your other accounts.") together with S32 carries the claim. No change needed. |

## 2. New statements in the course file

**Lesson "When someone asks for the code"**
- Text block, "The same goes for your password so never give it to anyone even your manager or a colleague": **supported** by S31 (excerpt in row 1).
- New practice, wrong option "Send it now and change it once he is done". Feedback: "A password is never given to anyone even your manager and changing it later does not undo what was done with it before."
  - First clause: **supported** by S31.
  - Second clause: no source says it in words. It is a plain inference from S31's "then it must be changed immediately". Low risk; I count it as supported reasoning.
  - Optional tightening: use S31's own words, "A password is never given to anyone whatever the reason even your manager".
- Wrong option "Send it in a message that disappears after it is read". Feedback: "The message disappearing does not change that someone else now has your password." **Supported** by S31 ("by email or text message").
- Correct option, "Keep it and call my manager on the number I already have" / "You kept your password and checked the request through a channel you know." **Supported** by S31 and by S1 (cited): "If you have any doubts about a message, contact the organisation directly."
- Rule four, "A code or a password is never handed over": **supported**.
  - S17: "Never share a verification code. Ever."
  - S31 (row 1).

**Lesson on passwords, new text block**
- "A password closely related to you such as the name of someone in your family is easy to guess." **Supported.** S5: "You can choose words that are memorable but should avoid those which might be easy to guess" / "are closely related to you personally, such as the names of family members or pets."
- "A stronger one is long and made of three random words with no link to you or to each other." **Supported in English. Partly supported in Arabic.**
  - S5: "Three well-chosen random words can be quite memorable but not easy to guess."
  - S6: "Another option is to create a memorable phrase of 4 – 7 unrelated words."
  - The Arabic الأقوى can be read as "the strongest". No source ranks three words as the strongest option: CISA prefers 16 or more random characters, or 4 to 7 words.
  - Fix: Arabic "وأقوى منها كلمة مرور طويلة من ثلاث كلمات عشوائية…", which matches the English "A stronger one".
- "do not use this example itself" is an instruction. S5 itself gives examples ("like 'coffeetrainfish' or 'walltinshirt'."). No issue.
- "Make it different for each important account because someone who gets one password may try it on your other accounts." **Supported.**
  - S9: "Avoid using the same password across multiple services." / "If criminals gain access to one account, they can try the same password on your other accounts."
  - S5: "we recommend separate passwords for sites that are important to you (like your email)"
- "Start with your email because it is one of your most important accounts." **Supported.** The course says less than the source. S9: "Your email account is the most important account to protect because it's often used to reset passwords" / "Start by protecting your email account."
- "If your company approves a password manager use it to create and store your passwords." **Supported.** S9: "The NCSC recommends using a password manager to generate and store strong, unique passwords for all your accounts"

**Lesson on passwords, multi factor authentication block**
- Second way to prove it is you, also called two step verification, with text code, app code or fingerprint as examples. **Supported.**
  - S7: "It may be called two-factor authentication, two-step authentication or similar."
  - S7: "Receiving a numeric code by text or email"
- "A code sent by text is the code you learned in the last lesson never to hand over." **Supported** across lessons 4 and 5.
  - S7 (L5): "Receiving a numeric code by text or email" is an MFA method.
  - S17 (L4): "Banks and retirement and investment companies use these codes for online accounts to prove you're really you." / "Never share a verification code. Ever."
  - Optional: add FTC_CODE to L5's sources if every statement must be backed inside its own lesson.
- "So a stolen password alone is not enough." **Supported.** S7: "Even if an unauthorized user steals your password, they won't be able to meet the second step requirement to access your accounts."
- "Use it on every account that offers it." **Supported.** S7: "Turn on MFA for every account or app that offers it"

**Updates lesson**
- "Many updates close security weaknesses that criminals can use." **Supported.**
  - S10: "However, many software updates are created to fix security risks."
  - S10: "Avoid becoming an easy target for online criminals."

**Review lesson**
- Makers keep finding and fixing weaknesses, and updates bring the fixes: **supported** (row 5).
- The logo statement: **supported** (row 6).

**Assessment intro and closing notice**
- Nine situations, one attempt each, seven right answers needed. This matches the file: nine questions, each with `attempts=1`, and `pass_mark` 75, where 7 of 9 is 77.8 percent and 6 of 9 is 66.7 percent.
- The closing notice gives instructions only and states no fact. It is consistent with gap F1.

**Assessment, the nine scored questions**

Q1, leaked password
- Wrong option A: "may try it on your work email too". **Supported**, S9 (above).
- Correct option B: "changed it wherever you used it… its own password". **Supported**, S32 and S9.
- Wrong option C: "Waiting leaves your work email open". **Supported**. S32: "you should change it as soon as you can".
- Explanation: **supported**, S32 (row 14).

Q2, phone company caller
- Wrong option A, "a request for personal details is a sign". **Supported**, S3 (row 12).
- Wrong option B, "the number he called". This is self-evident reasoning.
- Correct option, hang up and call the official number. **Supported**. S1: "If you suspect someone is not who they claim to be, hang up and contact the organisation directly."
- Explanation: **supported** (row 12).

Q3, critical update
- All three feedback lines and the explanation are **supported**, S10 (row 7).
- "Today at the first free moment after the presentation" is a reasonable reading of "as soon as possible".

Q4, bank call
- Wrong option A, "The number shown on a call can be faked so a match proves nothing and a code is never handed over". **Supported**, S27 and S17.
- Wrong option B. **Supported**, S17: "Never share a verification code. Ever."
- Correct option, "checked with a call you started yourself". **Supported**. S17: "Use the number you find on your statement — never the number the caller gave you, which will take you to the scammer."
- Explanation line 1, "The name and number shown on a call can be faked". **Partly supported**: see row 2.
  - Fix, English: "The number shown on a call can be faked so what the call shows does not prove who is calling".
  - Fix, Arabic: "الرقم الظاهر في المكالمة قد يزيف فما يظهر فيها لا يثبت من المتصل".
- Explanation line 2, "No genuine caller will ask for your verification code even one who says he is from the bank". **Supported.** It says less than the source. S17: "No caller — especially someone from your bank or investment company's fraud department — will ever ask for the verification code."

Q5, survey password
- Wrong option A, "waiting… reporting does not stop you changing it now". **Supported**, S26 and S31.
- Correct option and explanation, "changed… at once and reported… straight away".
  - **Supported**. S26: "change your password right away". S31: "it is important to take action promptly".
  - S11: "If you've been tricked into sharing personal information with a scammer, you can take immediate steps to protect yourself."
  - Optional: add NCSC_PAYMENT (S21) to the assessment sources for the most direct line, "as soon as you can".
- Wrong option C, "Hours of delay…". **Supported**, S26.

Q6, mailbox full
- Wrong option A, "The link itself may take you to a harmful page before it asks you for anything". **Supported.**
  - S15: "Attachments and links might install harmful malware"
  - S32: "Or these websites could install viruses onto your computer, or steal any passwords you enter."
- Correct option, report and then get rid of it. **Supported**, S3.
- Wrong option C, replying. **Supported**, S3: "Don't reply or click on any attachment or link".
- Explanation, "…are the signs in this email". **Partly supported (minor).** Each sign is supported: S1 on authority and urgency, and S3 on phishing "clicking harmful links".
  - The English "the signs" implies a complete list. The threat of lost messages is another sign, and the Arabic علامات is indefinite.
  - This is the same issue as cycle 2's "the two signs" in Q2.
  - Fix: "are signs in this email".

Q7, finance form
- Wrong option A, "announcing a form does not prove this email is it". **Supported**. S1: "Are you expecting to see a message like this?"
- Wrong option B, "A logo does not prove who made the page because a scam can use the real logo". **Supported.**
  - S15, the real logo used in a scam (row 6).
  - S32, also cited in the assessment: "These scam messages will typically contain links to websites that look genuine," / "but which store your real details once you've typed them in."
- Correct option. **Supported**. S15: "contact the company using a phone number or website you know is real — not the information in the email."
- Explanation: **supported** (row 10).

Q8, colleague asks for the code
- Wrong option A, "the result is the same whether you read it or type it". **Supported**: typing it into his device is sharing it. S17: "Never share a verification code. Ever."
- Wrong option B, "the code came to your phone to prove that you are the one signing in". **Supported**. S17: "use these codes for online accounts to prove you're really you."
- Correct option, "never handed over in any way". **Supported**, S17.
  - "Sorts it out with whoever runs the system" is a general instruction, not a fact. It names no company procedure.
- Explanation, "only for you… never handed over even to a colleague you know". **Supported** by S17 ("Ever.").

Q9, two step verification
- Correct option. **Supported**, S7 ("Even if an unauthorized user steals your password…").
- Wrong option B, "strong passwords get stolen too". **Supported** as an inference.
  - S15: "Scammers use email or text messages to try to steal your passwords, account numbers, or Social Security numbers."
  - S7 (above). Theft does not depend on how strong the password is.
- Wrong option C, "protects only the account it is on". **Supported**. S7: "Three steps to turn on MFA for each account or app".
- Explanation, "protects the account it is used on… use it on every account that offers it". **Supported**, S7.

## 3. Source constants in the course file

- **NCSC_END_USERS (S31).**
  - The title matches. The page H1 is "Advice for End Users", which differs in capital letters only. Publisher and link match.
  - "Published 24 September 2016" matches. The page also shows "Reviewed 24 September 2016" and version 1.0.
  - Optional, for consistency with NCSC_SPOT and NCSC_ACCOUNTS: "Published and reviewed 24 September 2016".
  - The 2016 date belongs on the review register.
- **NCSC_BREACHES (S32).**
  - The title matches (colon dropped). Publisher and link match.
  - "Published 28 January 2021" matches. The page also shows "Reviewed 28 January 2021" and version 1.0.
  - The same optional change applies.
- **FTC_PHISHING (S15).** Title, FTC, link and "September 2022" all match. The date is shown near the bottom of the article.
- **FTC_SMALL (S27).** The title matches "Scams and Your Small Business: A Guide for Business" (colon dropped). FTC, link and "July 2023" all match.
- The pack rows S31 and S32 in sources.md match the pages, and their excerpts are verbatim.
- The constant in workplace_devices.py is identical to the one in the security course.

## 4. workplace_devices.py, lesson "If a device is lost or stolen"

The lesson cites CISA_PHYSICAL, NCSC_DEVICES, NCSC_TIPS and NCSC_END_USERS.

**Text**
- "Being prepared before a loss limits the harm after it." **Supported**. CISA: "Have a plan for data loss or theft." / "You also need a plan to mitigate further damage"
- "Regular backups keep work data safe." **Partly supported (English only).**
  - Sources say backups stop you losing data and help you recover. "Safe" also suggests protection from access, which backups do not give.
  - CISA: "You should regularly back up your computers or mobile devices to avoid losing your data in the event your device is stolen"
  - NCSC_TIPS: "Back up your important data regularly to help you recover if your device is lost, stolen or hacked."
  - The Arabic يحفظ بيانات العمل ("preserves work data") is accurate.
  - Fix, English: "Regular backups mean work data is not lost with the device".
- "Features to lock or erase a device remotely protect what is on it." **Supported.**
  - NCSC_DEVICES: "Turn on device tracking and features that let you lock or erase your device if it's lost or stolen."
  - CISA: "you can perform a remote factory reset, which overwrites your data from the device."

**Steps**
- Back up regularly the approved way: **supported**, CISA and NCSC_TIPS.
- Remote find, lock and erase set up the approved way: **supported**, NCSC_DEVICES.
- Find out how to report, and ask your manager: instructions.
- Keep a list of signed-in accounts: **supported**. CISA: "You should also make a list of all accounts that your device is automatically logged into"
- Change their passwords straight away: **supported**. CISA: "You will need to immediately reset these account passwords to prevent the threat actor from accessing sensitive information."
- Report the loss to your company straight away: **supported**. S31: "If your device is lost or stolen contact your IT helpdesk immediately to report this."

**Practice**
- Correct option, English feedback: "…telling your company quickly lets it do more to protect work data". **Supported**. S31: "The faster you get in contact, the better - there is more that can be done to prevent information being accessed."
- The Arabic feedback, يتيح لها حماية بيانات العمل ("lets it protect work data"), drops the "more" and says slightly more than S31. **Partly supported (minor).** Fix: "يتيح لها أن تفعل أكثر لحماية بيانات العمل".
- "Waiting gives someone time to reach the data": **supported**, S31 (above).
- "Someone may get past the lock": **supported**. CISA: "a sophisticated threat actor that can successfully bypass its security authentication measures"

## Corrections needed, most important first

1. **Assessment Q4 explanation, line 1.** "The name and number shown on a call can be faked" goes beyond S27, which speaks of faked numbers and untrusted caller ID, not names.
   - English: "The number shown on a call can be faked so what the call shows does not prove who is calling".
   - Arabic: "الرقم الظاهر في المكالمة قد يزيف فما يظهر فيها لا يثبت من المتصل".
2. **Assessment Q6 explanation (English).** "are the signs in this email" becomes "are signs in this email". This matches the Arabic and the cycle 2 fix to Q2.
3. **Passwords lesson (Arabic).** "الأقوى كلمة مرور طويلة…" becomes "وأقوى منها كلمة مرور طويلة…". No source ranks three words as the strongest option.
4. **Workplace devices, lost device lesson.**
   - English text: "Regular backups keep work data safe" becomes "Regular backups mean work data is not lost with the device".
   - Arabic practice feedback: "يتيح لها حماية بيانات العمل" becomes "يتيح لها أن تفعل أكثر لحماية بيانات العمل", to match the English and S31.
5. **Optional, none required.**
   - L4 password feedback: use S31's "whatever the reason" in place of "changing it later does not undo…".
   - Add NCSC_PAYMENT to the assessment sources for the direct "report as soon as you can" line.
   - Add FTC_CODE to L5's sources for the "code sent by text" link.
   - Write "Published and reviewed" for S31 and S32.
   - Put S31 (2016) and S32 (2021) on the review register.
