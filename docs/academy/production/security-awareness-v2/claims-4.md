Claim check, cycle 4: final wording changes

Saved as returned by the source verifier (claim mode, narrow re-check of the changes in `design.md` section 10) on 24 December 2026. Applied afterwards: the ت1 Arabic feedback now says «قد يجربها», lesson 7 cites S14 (NCSC "Recovering a hacked account"), and the ت2 feedback keeps only its first half.

**Result:** 13 statements checked. 12 are supported. One is partly supported: a small point in the Arabic feedback for ت1. Nothing is unsupported.

**Scope:** I read the agent file, references/sources.md, design.md section 10, claims-3.md, the pack (sources.md), security_awareness_v2.py and the lost device lesson in workplace_devices.py. I opened these pages again on 24 December 2026:
- S1, S3, S5, S6, S7, S8, S9, S10, S11, S14, S15, S17, S21, S26, S27, S31
- CISA "Protect the Physical Security of Your Digital Devices"

I edited nothing and ran nothing. Each statement is checked only against the sources cited in its own lesson. For the assessment that is its own sources element, which includes FTC_SMALL (S27), NCSC_ACCOUNTS (S9), CISA_MFA (S7), NCSC_SPOT (S1), FTC_CODE (S17) and FTC_PHISHING (S15).

## Security Awareness v2

**1. ت4 explanation: "The number shown on a call can be faked so what the call shows does not prove who is calling"** (and the Arabic «الرقم الظاهر في المكالمة قد يزيف فما يظهر فيها لا يثبت من المتصل»)
- **Supported.** S27, FTC, Scams and Your Small Business: "Since scammers often fake their phone numbers, don't trust caller ID."
- "Can be faked" says less than "often fake". "Does not prove who is calling" restates "don't trust caller ID". Caller ID covers the bank name shown in the situation, so cycle 3's point about the name is settled.

**2. ت4 new wrong option "Ask him to call me back in an hour so I can be sure he is from the bank"**
- Feedback: "A second call from him proves nothing because the channel is still his and a code is never handed over".
- **Supported.** This is reasoning from two sources:
  - S17, FTC bank alert: "Use the number you find on your statement — never the number the caller gave you, which will take you to the scammer." and "Never share a verification code. Ever."
  - S1, NCSC: "If you suspect someone is not who they claim to be, hang up and contact the organisation directly."
- It does not clash with the pack's gap "no source supports waiting before calling back". Here the wait is offered as the wrong choice.

**3. ت2 new wrong option "Ask him to send me a text from the company number first"**
- Feedback: "The text comes from the caller himself and the number shown can be faked so it does not prove who he is".
- **Supported, with a note.**
  - S27: "Since scammers often fake their phone numbers, don't trust caller ID."
  - S15, FTC phishing: "You might get an unexpected email or text message that looks like it's from a company you know or trust,"
- "The text comes from the caller himself" follows from the situation itself.
- Note: the general clause in S27 ("fake their phone numbers") carries the claim, but S27's advice is worded for caller ID on calls. No cited source talks about faked numbers on texts in so many words. S15 covers "does not prove who he is". The risk is low.

**4. ت1 new wrong option "Change it on both to one new stronger password"**
- Feedback: "Both accounts share one password again so whoever gets it from one can try it on the other".
- **English: supported.** S9, NCSC Protect your accounts: "Avoid using the same password across multiple services." / "If criminals gain access to one account, they can try the same password on your other accounts."
- **Arabic: partly supported (minor).** «فمن يحصل عليها من أحدهما يجربها في الآخر» reads "whoever gets it from one tries it on the other". That states it as what happens, while S9 and the English say "can try". Lesson 5 already writes «قد يجربها» for the same point.

**5. ت9 explanation: "A second way to sign in makes getting into the account much harder even after its password is stolen / So use it on every account that offers it"**
- **Supported.**
  - S9: "2SV adds an extra check when you sign in, making it much harder for someone to access your account," / "even if they know your password."
  - S7, CISA MFA: "Turn on MFA for every account or app that offers it"
- "Much harder" is S9's own phrase and is no longer absolute.

**6. Lesson 5, Arabic «وأقوى منها كلمة مرور طويلة من ثلاث كلمات عشوائية»**
- **Supported.** «منها» points back to the password tied to you personally, so it no longer reads as "the strongest of all".
  - S5, NCSC three random words: avoid words "closely related to you personally, such as the names of family members or pets." and "Three well-chosen random words can be quite memorable but not easy to guess."
  - S6, CISA: "Another option is to create a memorable phrase of 4 – 7 unrelated words."
- The Arabic now matches the English "A stronger one".

**7. Lesson 7 step: "Change the password of any affected account straight away on the site or app you know and not through the link"**
- **Supported.** S3, CISA, which lesson 7 cites: "Never click on any link or call any number in a suspicious message." / "Go to the company's website and use their contact information from the verified website."
- Note: S3 gives these lines as advice on checking a message, not on changing a password, so the course applies them to a new case. S14 says it directly, but lesson 7 does not cite it. Correction (independent review, 24 December 2026): S14 does not say it directly. Its section 3 says to change the password of any hacked account and of any account using the same password, without saying where; the official sites line is in section 8, about banks and shops. The lesson 7 step rests on inference from S14 sections 1 and 8 with CISA S3. S14 is NCSC "Recovering a hacked account" (in the pack, published 17 December 2018, reviewed 24 August 2022): "Always use official websites or social media channels, or type the address directly into your browser." / "Don't use the links in any messages you have been sent."
- S11, S21, S26 and S17 do not say where to change the password.

**8. Lesson 8: "The companies that make devices and apps keep finding and fixing weaknesses and updates are how the fixes reach your device"** (and the Arabic «الشركات المصنعة تجد الثغرات وتصلحها باستمرار»)
- **Supported.** S10, CISA updates, which lesson 8 cites: "The people who make your phone, computer and apps are continually finding and fixing security weaknesses." / "Technology providers issue software updates to "patch" security weak spots as quickly as they can."

**9. Lesson 8 wrong option "Send the card details but not the PIN"**
- Feedback: "The card details themselves are financial details you do not send through a suspicious message".
- **Supported.** "PIN" is the right English word for «الرقم السري» and adds no claim. The feedback is backed by:
  - S3: "Requests to send personal and financial information" (listed as a sign of phishing)
  - S15: "If you think a scammer has your information, like your Social Security, credit card, or bank account number,"

## Workplace devices, lesson "If a device is lost or stolen"

**10. Text: "Regular backups mean work data is not lost with the device"**
- **Supported.**
  - CISA physical security: "You should regularly back up your computers or mobile devices to avoid losing your data in the event your device is stolen."
  - NCSC_TIPS: "Back up your important data regularly to help you recover if your device is lost, stolen or hacked."
- The new wording no longer suggests that backups protect data from being accessed.

**11. Practice feedback, English "telling your company quickly lets it do more to protect work data" and Arabic «يتيح لها أن تفعل أكثر لحماية بيانات العمل»**
- **Supported in both languages.** S31, NCSC Advice for end users: "The faster you get in contact, the better - there is more that can be done to prevent information being accessed."
- The Arabic now keeps the "more", as cycle 3 asked.

## Corrections needed

1. **ت1 Arabic feedback, required but minor.** Change «فمن يحصل عليها من أحدهما يجربها في الآخر» to «فمن يحصل عليها من أحدهما قد يجربها في الآخر». This matches S9's "can try", the English feedback and lesson 5's own wording.
2. **Optional, not required.**
   - Add S14 (NCSC "Recovering a hacked account") to lesson 7's sources. It says directly that you should use official websites and not the links in messages. If added, put its 2018 and 2022 dates on the review register.
   - ت2 feedback: if you want no reliance on S27's general clause, the first half alone carries the point: "the text comes from the caller himself so it does not prove who he is".

No other correction is needed.
