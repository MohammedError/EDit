Claim check: Security Awareness v2 and two corrected courses

Saved as returned by the source verifier (claim mode) on 24 December 2026, run on the file reviewed in cycle 2. What was done with each correction is in `design.md` section 9.

I worked as the source verifier in claim mode, following `.claude/agents/source-verifier.md` and `references/sources.md`. I only read files and opened public pages. I edited nothing and ran nothing in the project. I re-opened every page cited below on 24 December 2026, through the page reader. For routine claims the pack already covers, I used the pack's excerpts.

## Job 1: docs/academy/programs/security_awareness_v2.py

### The 11 statements you flagged

**1. Passwords lesson ("An account a password alone cannot open"), steps line 1, and the practice option "The name of my child…"**
- Claim: a child's name is a weak password because what is closely related to you, such as family names, is easy to guess. Adding a capital letter and a number does not change that.
- Verdict: **supported.**
- S5 (NCSC_WORDS, cited in the lesson): "or are closely related to you personally, such as the names of family members or pets."
- S5: "using 'Pa55word!' may follow the rules of a website, but is a bad password as it's quite guessable."
- S6 adds: "common identifying information, like birthdays and pet names, are not safe".

**2. Passwords lesson, the multi factor authentication text block (lines 1 and 2)**
- Claim: multi factor authentication is also called two step verification. Examples are a code by text, a code from an authenticator app, or a fingerprint.
- Verdict: **supported.**
- S7 (CISA_MFA, cited): "It may be called two-factor authentication, two-step authentication or similar."
- S7: "Receiving a numeric code by text or email" / "Using an authenticator app" / "Biometrics: This uses facial recognition or fingerprints to confirm our identities."
- The NCSC's own term is "2-Step Verification" (S9).

**3. Passwords lesson, the same text block, last line**
- Claim: the NCSC recommends passkeys wherever they are offered.
- Verdict: **supported.**
- S9 (NCSC_ACCOUNTS, cited, published 1 December 2026): "The NCSC recommends using passkeys wherever a service offers them."

**4. Codes lesson ("A code is never handed over"), text block**
- Claim A: never give a code to anyone who asks, whether they call, message or ask in person. The code proves you are the account owner, so whoever has it can sign in as you.
  - Verdict: **supported.**
  - S17 (FTC_CODE, cited): "Never share a verification code. Ever." / "If you share that code, the scammer can use it to prove they're you."
- Claim B: "The same goes for your password."
  - Verdict: **unsupported by the lesson's sources** (FTC_CODE, NCSC_SIM, CISA_SPIDER, FTC_TECH). S28 only describes attackers getting credentials. S29's "never" list covers only the NCSC itself.
  - A page outside the pack supports it: NCSC "Advice for End Users", https://www.ncsc.gov.uk/guidance/end-user-devices-advice-end-users (published 24 September 2016, version 1.0): "you must never disclose your password to anyone (including IT support staff, your manager, or a colleague)" / "either in person, by phone, or by email or text message."
  - Fix: add that page to the pack and to this lesson's sources, and note its 2016 date for the review register. The course goal line "Never give a verification code or a password to anyone" rests on the same source.

**5. Assessment, the bank call question**
- Claim A (feedback): the guidance says no caller will ask for your verification code, even one who says he is from the bank.
  - Verdict: **supported.**
  - S17 (cited in the assessment): "No caller — especially someone from your bank or investment company's fraud department —" / "will ever ask for the verification code."
- Claim B (the premise): a call can show your bank's real name and number and still be a scam.
  - Verdict: **partly supported.** The premise rests on S27, which no lesson cites. The course never says the fact out loud; only "even when the call seems to come from someone you know" hints at it.
  - S27 (FTC, July 2023, in the pack): "Since scammers often fake their phone numbers, don't trust caller ID."
  - Fix: add S27 to the assessment sources. Add to the explanation: "The name and number shown on a call can be faked."

**6. Assessment, the leaked password question (explanation and feedback)**
- Claim: if a password you used on more than one account leaks, change it on every account where you used it. Whoever got it may try it on your work email.
- Verdict: **supported.**
- S11 (NCSC_SHARED, cited): "You should change the passwords on any of your accounts which use the same password."
- S9 (cited): "If criminals gain access to one account, they can try the same password on your other accounts."
- Note: S11's context is giving your password away, not a shop's data leak. A closer match, outside the pack, is NCSC "Data breaches: guidance for individuals and families" (28 January 2021), https://www.ncsc.gov.uk/guidance/data-breaches: "if any of your other accounts use the same password, you should change them as well". Adding it is optional.

**7. First minutes lesson (steps, practice feedback, rule seven), the review lesson's bank question, and assessment question 5 (the survey)**
- Claim A: change the affected password at once.
  - Verdict: **supported.**
  - S26 (FTC_TECH, cited in the first minutes lesson): "If you gave your username and password to a tech support scammer, change your password right away."
  - Gap: FTC_TECH is not in the assessment's source list, and the assessment explanation relies on it. Add it there.
- Claim B: change the password first, then report ("changing it at once is the first step", "then report").
  - Verdict: **partly supported.** No source gives an order.
  - S21 says to report quickly too: "Report it to your IT department or person as soon as you can - the sooner they know, the sooner they can help".
  - Fix: "Change the password at once and report it straight away the way your company approves." In the practice feedback, write "so change it at once" rather than "the first step".
- Claim C: if a financial account is affected, contact your bank at once on its official number or website.
  - Verdict: **partly supported.**
  - The official number or website part is supported by S21 (NCSC_PAYMENT): "Contact your bank directly, and make sure you use their official website or phone number".
  - "At once" is not in any source the first minutes lesson or the review lesson cites. S21 and S11 give no timing. S17 does: "If you get a call, text, or message like this, tell your bank or fund right away."
  - Fix: add FTC_CODE to the sources of the first minutes lesson and the review lesson. Otherwise drop "at once" for the bank.

**8. Links lesson, steps and the second practice question**
- Claim A: do not reply, and do not open any link, even an unsubscribe link.
  - Verdict: **supported.**
  - S3 (CISA_PHISHING, cited): "Don't reply or click on any attachment or link, including any "unsubscribe" link."
- Claim B: report it with the report option next to the sender address, or the report spam button.
  - Verdict: **partly supported (minor).** The source says "typically" and "near".
  - S3: "Typically, you'll find options to report near the person's email address or username." / "You can also report via the "report spam" button in the toolbar or settings."
  - Fix: "the report option usually found near the sender address".
- Claim C: deleting alone lets it reach others without anyone knowing.
  - Verdict: **partly supported.** S3 supports that reporting protects others, but not the mechanism the course describes. S3 lists report as step 2 and delete as step 3.
  - S3: "Instead, report the phish to protect yourself and others."
  - Fix: "Reporting it helps protect you and others and the guidance says report then delete."

**9. Review lesson, the refund message from an account with a government logo**
- Claim: a logo is easy to copy.
- Verdict: **partly supported.** No source the lesson cites mentions logos: I checked S1, S3, S21, S11 and S29, and none does.
- S15 (FTC phishing, September 2022) is in the pack but not cited anywhere in the course. It shows a scam using a real logo: "Here are signs that this email is a scam, even though it looks like it comes from a company you know" / "and even uses the company's logo in the header:". It does not say logos are "easy" to copy.
- Fix: "A logo does not prove who sent it because a scam can use the real logo", and add S15 to the lesson's sources.

**10. Assessment, the question on a form from finance (explanation line 2)**
- Claim: a scammer may use something people are expecting.
- Verdict: **partly supported.**
- S1 (cited), under the "Current events" sign: "Are you expecting to see a message like this?" / "Criminals often exploit current news stories, big events or specific times of year (like tax reporting) to make their scam seem more relevant to you."
- The source speaks of news, events and times of year, not internal announcements.
- Fix: "A scammer may use news or an expected event to make the message seem more relevant."

**11. Updates lesson (text and practice) and assessment question 3**
- Claim A: install critical updates as soon as possible, and many updates close security weaknesses.
  - Verdict: **supported.**
  - S10 (CISA_UPDATES, cited): "When notified about software updates, especially critical updates, be sure to install them as soon as possible."
  - S10: "However, many software updates are created to fix security risks."
- Claim B: the English text says "critical ones first".
  - Verdict: **partly supported.** S10 says "especially" and sets no order, and the Arabic correctly says وخاصة الحرجة منها (especially the critical ones). The two languages disagree.
  - Fix: "Install them as soon as you can especially critical ones."
- Claim C: "weaknesses that scammers and harmful software use".
  - Verdict: **partly supported (minor).** S10 speaks of "cyber attackers" and "criminals" and does not name harmful software.
  - Fix: "weaknesses that criminals can use".

### Other statements in the course

Supported unless noted.
- **Lesson 1 text.** Scammers often pretend to be someone you trust; they reach you by email, text, phone or social media; spelling mistakes are no longer a reliable sign; they use information about you found online. Sources: S1 and S2 (pack KM1 and KM3).
- **Lesson 1 details.** Authority, urgency, emotion (fear, worry, curiosity), scarcity, current events, plus the other signs (requests for details, untrusted shortened links, addresses one letter off). Sources: S1 and S3 (KM2 and KM4). The practice feedback in lesson 1 is supported the same way.
- **Real check lesson, steps.**
  - "End the call and contact the organisation directly." S1: "If you suspect someone is not who they claim to be, hang up and contact the organisation directly."
  - "The official contact details are often on a card or paper statement." S1: "If you have paper statements or a credit card from the organisation, official contact details are often written on them."
- **Real check lesson, false check versus real check, and the feedback on numbers and replies.** S1, S4, S24 and S15 (KM5).
- **Real check lesson, "Authority and urgency together are among the clearest scam techniques".** **Partly supported.** S1 lists both as tell-tale signs but ranks nothing. Fix: "Authority and urgency are both signs of a scam."
- **Links lesson.** Check through the official website, not the link; a familiar name is not enough. Sources: S1 and S3.
- **Codes lesson, "information the caller knows may be public".** Supported by S1 and S2, but neither is cited in this lesson. Low priority.
- **Passwords lesson.**
  - Several unrelated random words, with three random words as a good method: S9, S5 and S6.
  - A different password for each important account: S9.
  - Start with email: S5, "separate passwords for sites that are important to you (like your email)".
  - Use a password manager if the company approves one: S9.
  - A stolen password alone is not enough: S7.
  - "Much harder" even if the password is stolen: S9.
  - Turn it on for every account that offers it: S7.
- **Review lesson, automatic updates.** "Automatic updates close weaknesses without waiting" is supported by S10 ("devices will install updates as soon as the update is available").
- **Review lesson, "No device is free of weaknesses".** **Unsupported.** No source makes this absolute claim. S10 says: "The people who make your phone, computer and apps are continually finding and fixing security weaknesses." Fix: "Makers keep finding and fixing weaknesses and updates close them."
- **Assessment question 2, "the two signs in this call".** **Partly supported (minor).** Both signs are supported (S1 for urgency and threats, S3 for requests for personal details). But the caller also claims authority, so "the two" suggests there are only two. Fix: "are signs in this call".
- **Assessment text.** Nine situations, seven right answers needed. This is consistent with `pass_mark` 75, since 7 of 9 is 77.8 percent, and there are nine questions.
- **Source entries.** All 18 constants match the pack's titles, publishers, links and dates. The only differences are punctuation and contractions dropped by the no punctuation rule.

## Job 2

**docs/academy/programs/workplace_devices.py, lesson "If a device is lost or stolen".** The lesson cites CISA_PHYSICAL, NCSC_DEVICES and NCSC_TIPS.
- **Back up work data regularly in the way your company approves.** **Supported.**
  - CISA: "You should regularly back up your computers or mobile devices to avoid losing your data in the event your device is stolen"
  - NCSC_TIPS: "Back up your important data regularly to help you recover if your device is lost, stolen or hacked."
- **Keep a list of signed in accounts, and change their passwords at once if the device is lost** (steps and the practice option). **Supported.**
  - CISA: "You should also make a list of all accounts that your device is automatically logged into"
  - CISA: "You will need to immediately reset these account passwords to prevent the threat actor from accessing sensitive information."
- **Tell your company at once in the way it approves.** **Unsupported by the lesson's sources.** None of the three pages mentions reporting a loss to an employer.
  - Supported by NCSC "Advice for End Users" (2016, not cited): "If your device is lost or stolen contact your IT helpdesk immediately to report this."
  - Fix: add that page to the lesson's sources.
- **Reporting lets your company protect work data.** **Unsupported by the lesson's sources.**
  - Supported by the same uncited NCSC page: "The faster you get in contact, the better - there is more that can be done to prevent information being accessed."
  - Fix: add that source, or rephrase to "reporting quickly lets your company do more to keep work data from being accessed".

**docs/academy/programs/responsible_marketing.py, lesson "Marketing messages and consent".** The lesson cites ASA_DATA (CAP Code 10).
- **UK advertising rules require prior consent before marketing by email or text, with limited exceptions.** **Supported.**
  - Rule 10.6: "Marketers must have obtained consent before using contact details to send marketing communications". The exceptions are narrow: similar products after a sale with an opt out, and rule 10.14, "Consent is not required when marketing business products by fax or by electronic mail to corporate subscribers".
  - Note: the page says these rules are "presently under review" under the Data (Use and Access) Act 2025, and it shows no date. Add the lesson to the review register.
- **Send marketing only to people who agreed, except in the limited cases the rules and your company policy allow.** **Supported** by the same rules. The company policy part is an instruction, not a fact claim.

## Corrections needed, most important first

1. **Codes lesson and course goal:** "The same goes for your password" has no cited source. Add NCSC "Advice for End Users" to the pack and to the lesson, and record its 2016 date.
2. **Workplace devices:** reporting a lost device to the company, and the reason given for it, have no cited source. Add the same NCSC page or rephrase.
3. **Bank "at once"** (first minutes lesson and review lesson): add FTC_CODE (S17, "tell your bank or fund right away") to both lessons' sources, or drop "at once".
4. **Bank call question:** add S27 to the assessment sources, and state in the explanation that the name and number shown on a call can be faked.
5. **Review lesson:** replace "No device is free of weaknesses" with "Makers keep finding and fixing weaknesses and updates close them".
6. **Logo question:** "A logo does not prove who sent it because a scam can use the real logo", and add S15 to the lesson.
7. **Updates lesson, English text:** "critical ones first" becomes "especially critical ones", to match the Arabic and S10.
8. **Links lesson:** "Deleting alone lets it reach others…" becomes "Reporting it helps protect you and others and the guidance says report then delete". Also write "the report option usually found near the sender address".
9. **Survey question explanation:** add FTC_TECH to the assessment sources. Soften the order: "change the password at once and report it straight away the way your company approves". In the first minutes practice, drop "the first step".
10. **Finance form question:** "A scammer may use news or an expected event to make the message seem more relevant."
11. **Minor wording:**
    - Real check lesson: "among the clearest scam techniques" becomes "both signs of a scam".
    - Assessment question 2: "the two signs" becomes "signs".
    - Updates lesson: "scammers and harmful software" becomes "criminals".
12. **Optional:** add NCSC "Data breaches" (2021) as a closer source for the leaked password question. Put the CAP Code review on the register.
