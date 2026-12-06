# Employee journey

**Target: 3–5 minutes; hard ceiling 7.** Exact wording lives in `content/awareness/experience.json` (scenes and questions) and `web/src/js/strings.js` (interface). The two languages are written separately.

## Time budget

| Step | Screens | Typical time |
|---|---|---|
| Welcome | 1 | 10 s |
| Name | 1 | 10 s |
| Work email and code | 2 | 45 s (includes waiting for the email) |
| Five scenes | 5 | 2 min 15 s (about 25 s each) |
| Five questions | 5 | 1 min |
| Celebration and certificate | 1 | 20 s |
| **Total** | **15** | **about 4 min 40 s** |

## Flow

```
Welcome ─▶ Name ─▶ Email ─▶ Code ─▶ Scene 1 … Scene 5 ─▶ Question 1 … Question 5 ─▶ Result
                                                                    │                 │
                                                                    └── not passed ◀──┘ (review, then retry)
                                                         passed ─▶ Celebration ─▶ Certificate
```

Each step pushes a browser history entry, so the browser or Android back button and the on-screen "Back" both return to the previous step. Going forward past the furthest step the server has confirmed is not possible: the address bar cannot skip scenes or questions.

## Screens

### 1. Welcome

- **Content:**
  - the wordmark
  - "وعي يحمي | Everyday Digital Awareness"
  - one sentence on what this is
  - "About 4 minutes · 5 short scenes · 5 questions · a certificate in your name"
- **Actions:** language switch (العربية / English), then "Start". The language follows the browser on first visit and is remembered on the device (presentation preference only).
- **Returning employee** with a live session in this tab: resume at their step.

### 2. Name

- **Heading (label):** "What name should appear on your certificate?"
- **Hint:** "As you'd like colleagues to read it."
- **Validation:**
  - 2–80 letters (Arabic or Latin)
  - spaces, hyphen, apostrophe and full stop allowed
  - no digits, symbols or emoji
- **Error:** says what to fix ("Use letters only — no numbers or symbols.").
- The name is sent with the code request and stored as typed. If it differs from the roster name, it is shown to administrators for review; it never blocks the employee.

### 3. Work email

- **Heading (label):** "What is your work email?"
- **Hint:** "We'll send a 6-digit code to confirm it's you."
- **On submit:**
  - The screen always moves to step 4 with the same message, whether or not the address is on the roster (no account enumeration).
  - Server-side, a code is sent only to an active roster employee with a deliverable address.

### 4. Code

- **Heading (label):** "Enter the 6-digit code".
- **Text:** "If {email} is on the list, a code is on its way. It works for 5 minutes."
- **Input:** six digits. Accepts paste, numeric keyboard (`inputmode="numeric"`, `autocomplete="one-time-code"`), auto-submits on the sixth digit.
- **States:**

| Situation | What the employee sees |
|---|---|
| Wrong code | "That code isn't right. You have N tries left." |
| Too many tries (5) | "That code can no longer be used. Request a new one." |
| Expired (> 5 min) | "That code has expired. We can send a new one." |
| Resend | "Send a new code" is available after 60 s, with a visible countdown. |
| Too many requests | "Too many attempts. Please wait a few minutes and try again." |
| Not on the roster | Same as a wrong code. The employee is never told whether the address exists. |

- **Help:** "Didn't get it? Check the address, your junk folder, or ask your IT team." The contact is configurable.

### 5–9. Scenes (5)

**Structure, identical for every scene:**
1. **Caption:** "Scene 2 of 5" (`aria-live` polite), with the 2 px segmented progress line above it.
2. **Headline:** one sentence, large.
3. **Explanation:** two or three short sentences.
4. **Situation:** a realistic artefact (email, chat message, phone call, desk, or "after the click") using fictitious `.example` names.
5. **Interaction:** optional, takes a few seconds. For example, "tap the three warning signs" or "choose the safest reply". It is always operable by keyboard and screen reader; the result is shown in text, not colour alone.
6. **The action:** one line beginning with a verb, set apart.
7. **"Continue".**

The server records each scene as seen. The questions unlock only when all five are recorded.

### 10–14. Questions (5)

- **Structure:** one question per screen, as a radio group whose legend is the heading. Options are shuffled per attempt.
- **Interaction:**
  - Choosing an option and pressing "Check" locks the answer.
  - Immediate feedback follows: "Correct" or "Not quite", a one-sentence reason, and the safest action if the choice was wrong.
  - "Continue" moves on.
- **Server:**
  - The answer key never reaches the browser in the live version.
  - The first answer to each question in an attempt is the one that counts.

### Result

- **Passed (4 or 5 correct):** go to the celebration.
- **Not passed:**
  - "You got 3 of 5. You need 4 to complete the experience. Have another look at the ideas below, then try again."
  - It links to the relevant scenes and offers "Try again".
  - Retries are unlimited. Each attempt is recorded, and options are reshuffled.

### Celebration and certificate

- **The one dark plum screen.**
  - An ivory ring draws itself once (static under reduced motion).
  - Then: "Well done, {name}." and "You've completed Everyday Digital Awareness."
- **Certificate:**
  - The certificate image is rendered by the server from the same PDF the employee downloads.
  - "Download PDF" is offered in the employee's language, with the other language one tap away.
  - A verification link and certificate ID (`EA-XXXX-XXXX-XXXX`) are shown.
- **Returning later** (after a new code sign-in): the employee lands on the certificate screen.

## Cross-cutting states

| State | Behaviour |
|---|---|
| Backend unavailable | A calm full-screen message: "The service isn't reachable right now. Your progress is saved — try again in a few minutes." Plus "Try again". Nothing is faked. |
| Offline | The same message with "You appear to be offline". It recovers automatically when the connection returns. |
| Session expired (2 h) | "For your security, please confirm your email again." Progress is kept on the server. |
| Demo mode (preview only) | A permanent strip: "Demo — no email is sent and certificates are samples." The code is shown on screen. The certificate is a watermarked sample. |
| Slow network | Buttons show a busy state after 300 ms and are disabled while a request is in flight. |

## Accessibility commitments

- **Structure and focus:**
  - One `h1` per screen.
  - Focus moves to the new heading on every step change.
  - The step change is announced.
- **Input:**
  - Everything is reachable by keyboard.
  - Visible focus: 3 px ring, 5.8:1.
  - Targets are at least 48 px.
- **Language and direction:**
  - `lang` and `dir` are set on `<html>` for the chosen language.
  - Codes, emails and IDs are isolated with `dir="ltr"`.
- **Display:**
  - The page reflows at 320 px.
  - Text resizes to 200% without loss.
- **Settings:** reduced motion is respected. No time limits apart from the 5-minute code, whose expiry is stated and recoverable.
