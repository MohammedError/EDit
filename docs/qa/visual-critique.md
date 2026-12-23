# Visual critique: Pause (تمهّل)

The redesign ("Margin notes", [art direction](../design/art-direction.md)) was checked in three screenshot passes over
every screen and state of the public journey. Each pass covered Arabic (RTL) and English (LTR) at 1440×900 (desktop),
768×1024 (tablet) and 390×844 (phone): 34 screens × 3 sizes × 2 languages = 204 captures, plus a contact sheet per
screen with all six side by side.

```powershell
.venv\Scripts\python scripts\capture_screens.py --out build/critique/redesign-3
```

The script (`scripts/capture_screens.py`) walks the real journey against the local stack:

1. It signs up with a fictitious `example.test` address and reads the code from Mailpit.
2. It goes through the five pauses. It deliberately taps a safe item and a wrong answer, so the "looking" states show
   both verdicts.
3. It fails the questions once, then passes, and opens the certificate.
4. It ends with verification, retrieval and the error states: expired session, unreachable API, invalid link,
   unknown page.

Captures land in `build/` (git-ignored) and contain no real data. A few are copied to
[`screenshots/redesign/`](screenshots/redesign).

## Screens covered

| # | Screen / state | # | Screen / state |
|---|---|---|---|
| 01 | Landing (the cover) | 21–23 | Question: unanswered, wrong (with the right answer and why), right |
| 02 | Start, invalid email error | 24 | Result: not yet (3 of 5) with pauses to review |
| 03 | Code, wrong code error | 25 | Result: passed |
| 04 | Welcome, name for the certificate | 26 | Certificate (preview, downloads, share link) |
| 05 | How the pauses work (triptych) | 30 | Verify: valid certificate |
| 11–15 a | Each pause before pausing (the rush, ink band) | 31 | Verify: not found |
| 11–15 b | Each pause while looking (paper, pen marks, margin notes) | 32 | Retrieve: link sent (enumeration-safe wording) |
| 11–15 c | Each pause done: the habit as a pull quote | 33 | Download link invalid or expired |
| 20 | Questions intro | 34–36 | Session expired, service unreachable (auto-retry), page not found |

## Pass 1: the first build of the new direction

| Where | Finding | Fix |
|---|---|---|
| Scenes, all sizes | The fuse (the vermilion line burning across the ink band) was placed in the grid, so it stopped at the reading column instead of running edge to edge. | Taken out of the grid and positioned on the band itself, full bleed. |
| Scenes | "Pause 1 of 5" appeared twice: in the running head and again as a kicker over the chapter title. | Kicker removed; the running head carries it. |
| Scenes, desktop, paused | The "time has stopped" line was pushed to the far edge (`align-self: end`), away from the message. | The paused stage stretches; the line sits under the message. |
| Questions, Arabic | The strike-through on a wrong option was a drawn line that ran past the text in RTL. | A real `text-decoration: line-through` in pen, 2px, which follows the text in both directions. |
| Footer | Two text lines and the links were unbalanced, and the top rule ran wider than the content. | A text block and a link block; the rule is limited to the content width. |
| Landing | The verify link appeared twice (in the start column and the footer). | Kept in the footer only; the start column keeps "Need your certificate again?". |
| Landing, desktop | The headline left the reading-end half of the cover empty. | The last word ("pause." / "تمهّل.") takes its own line, in pen, so the two lines read as one cover line. |
| Forms | An invalid field that also had focus showed two red frames. | Focus ring in ink, error in pen (refined again in pass 2). |
| Verify | A folio repeated the page title. | Removed. |
| Reduced motion | The static "time has stopped" note (the stand-in for the wipe) was hidden. | Shown as a margin note under `prefers-reduced-motion`. |
| Certificate | The preview still showed the previous PDF design. | The PDF was redrawn in the new faces: masthead with the pause bars, name at display size, contents row with pen numerals, ruled facts, the QR at the end side. Arabic uses Markazi Text, whose presentation forms were added to the embedded font so reshaped text renders without gaps. |

## Pass 2: details and type

| Where | Finding | Fix |
|---|---|---|
| Pause 4 title, phone | "The look-alike link" broke as "The look-" / "alike link". | Scene titles keep hyphenated words whole (`wholeWords()` in `dom.js`). |
| Certificate lead, code screen, SMS | Evidence broke at its own hyphens: "PA-K0SF-K3FN-" / "DP3A", "critique-en-" / "311fd1@example.test", "redelivery-" / "parcel.example/pay". | `unbroken()`: phone numbers, certificate numbers and addresses up to 20 characters never break; up to 40 they stay whole from 700px up and always inside a situation. Longer ones may still wrap on a phone rather than overflow. |
| Certificate, share link | The verify address broke right after "PA-", leaving a ragged first line. | Monospace address breaks anywhere, so it fills its lines evenly. |
| Scenes, paused | The paused state said the same thing twice: "Time has stopped" and a spent "Paused" button, which was 5.5rem tall on a tablet. | The spent control is hidden once paused (focus has already moved to the task heading); the line under the message remains. |
| Certificate, English | The Arabic download came first, as an outline button, above the filled English one. | The interface language comes first and is the filled button. Buttons carry `data-lang`, and the tests select by language rather than position. |
| Code screen | "Not your address? Change it" touched the Confirm button and was set in the reading serif. | Set as an aside in the interface face, with space above it. |
| Forms | A focused field showed a 3px ring outside a 2px frame; with an error, an ink ring around a pen frame. | One 2px ink frame inside the field (15.9:1). An error turns the bottom edge pen, with the message beside it. |
| Pause 4, notes | The "missed" label never showed on signs revealed with "Show me what I missed" (the CSS read the attribute from the wrong element). Addresses in the notes were set in the serif. | The label is on the tag; addresses in the notes are set in mono, as evidence. |
| Footer | "CISA." sat alone on the second line at desktop width. | Wider measure and `text-wrap: pretty`. |
| Landing, Arabic | At cover size, line height 1.22 opened a gap between "قبل أن تضغط،" and "تمهّل.". | 1.12. |
| Landing, phone | The start button sat after the contents, below the first screen (about 950px down on an 844px screen). | On phones the start follows the premise; the contents come after it. |
| Checked, no change | The progress segments run right to left in Arabic, with the current one in pen. The address list in pause 4 stays left to right as a document of addresses, with each verdict at the end of its line. Scores, codes and dates use Western digits in both languages, as the art direction specifies. | |

## Pass 3: verification

Pass 3 was captured after the pass-2 fixes (`--out build/critique/redesign-3`), and every screen was checked again
at all three sizes in both languages.

- **Fixes confirmed:**
  - Certificate numbers, e-mail addresses and the SMS link stay whole at every size where they fit.
  - "look-alike" stays on one line on the phone.
  - The paused scenes show one "time has stopped" line and no spent control.
  - English downloads come first in English and Arabic first in Arabic.
  - The footer has no widow, and the Arabic cover reads as one two-line headline.
  - On a phone, the start button is inside the first screen.
- **Two small touches found in this pass**, both applied afterwards and covered by the regression run below:
  - The pen ellipse around the sender's number touched the column edge, so the number now has room for it.
  - On an Arabic phone, the verdict under a look-alike address sat at the opposite edge from the address; it now sits
    under the address's start.
- **No new layout, wrapping, overflow or RTL problems were found.**

Representative captures from this pass are in [`screenshots/redesign/`](screenshots/redesign).

## Regression checks after the passes

- **Browser E2E (18) and accessibility (5):** 23 passed against the rebuilt dev stack. The accessibility suite runs
  axe (WCAG 2.2 A/AA plus best practice) on every journey screen and state in both languages and found nothing at any
  severity.
  - On the first run, axe measured three landing numerals mid-fade. The entrance motion had drifted longer than the
    art direction's 420 ms; it was brought back to spec.
  - The scan now waits until every short animation has finished, instead of a fixed 300 ms.
- **Backend:** 338 passed, including the certificate PDF tests for the redrawn certificate.
- **Public check:** `public_check.py` on the published redesign checked both PDFs and their QR codes, verification, a
  second device and the retrieval link. The email in that run went to the sandbox.

## Copy pass: punctuation and voice (2026-12-06)

The visible copy was edited in both languages so it reads like an edited product rather than generated text. The
rules are now part of the [art direction, section 9](../design/art-direction.md#9-voice-and-punctuation). It covered:
- every interface string in `web/src/js/strings.js`;
- the five scenes and five questions in `content/awareness/experience.json`, now content version `2026.12.4`;
- the certificate PDF;
- the page descriptions.

| Finding | Fix |
|---|---|
| Headings, scene headlines, habit lines, hints, status lines and answer options ended with full stops ("Before you tap, pause.", "You can paste it straight in.", "Hang up, then call the number on my card.") | None of these take a final full stop. Body text keeps normal sentences |
| Semicolons and colon hinges throughout ("It can take a minute to arrive; check…", "Read it out: they know…", and the Arabic ؛ in leads, notes and options) | Semicolons are gone. Colons remain only to introduce a list or the right answer. Arabic clauses are joined with و, فـ, بل and ثم |
| Fragments used for effect ("Close. Revisit these pauses…", "Don't, yet.", "No passwords, no ads, no newsletters.", "قريب.") | Rewritten as whole sentences ("You're close. Look back at these pauses…") |
| Feedback repeated the verdict shown above it ("Right. Email first…" under a "Right" label; "أحسنت." under "صحيح") | The repeated word is removed |
| The result heading was built by splitting "3 of 5. You need 4." at the full stop | The score and the verdict are separate strings, with no full stop. A visually hidden comma keeps them apart for screen readers |
| Arabic sentences ending on a Latin token (an e-mail address, a certificate number, "QR"). On a phone the address wrapped and the full stop sat beside the start of the second line | Reworded so the token sits mid-sentence: "أرسلنا إلى {email} رمزًا…", "صادرة برقم {id} باسم {name}." |
| Arabic counts with number agreement ("تبقّت 2 محاولات") | "تبقّى لك {n} من المحاولات", which is correct for any count |
| Serial commas mixed with British spelling | British style throughout, without the serial comma |

The text messages, calls and emails inside each pause are written as in-world examples and keep their own
punctuation.

**Checks after the edit:**
- **Content:** validated (version `2026.12.4`).
- **Backend:** 338 tests passed.
- **Browser E2E and axe:** 23 passed.
- **Screens:** two full capture runs (`build/critique/copy-1`, `copy-2`), 34 screens × 3 sizes × 2 languages each.
  Each run walks the whole journey. The second run confirmed the Arabic reorderings, and the curated screenshots were
  refreshed from the final build.
- **Certificate:** sample PDFs rendered in both languages. The longer summary line still fits on one line.

## Creator credit (2026-12-06)

The rules are in the [art direction, section 10](../design/art-direction.md#10-creator-credit).
- **Site:** the footer line "Pause is an independent digital-safety experience…" / "تمهّل تجربة مستقلة…" was removed
  from both pages. In its place is "Created by the EVE'S ARTS team" / "من تطوير فريق EVE'S ARTS", in the existing
  footer style. Nothing else on the page moved.
- **Sharing:** both pages now carry `og:site_name` and `author` set to EVE'S ARTS, plus a shared description that
  ends with the credit.
- **Email:** every kind has a dark credit band under the message. The opening "independent experience" sentence of
  the email footer was removed. The instructions, codes, links and attachments are unchanged.
  - All six kinds (verification code, welcome, certificate, reissued certificate, sign-in code, retrieval link) were
    rendered in both languages at 640 and 390 px.
  - Samples are in [`screenshots/email/`](screenshots/email).

**Checks:**
- **Tests:** 338 backend and 23 browser/axe tests passed.
- **Screens:** a fourth full capture run (`build/critique/copy-4`), which the curated screenshots were refreshed from.
- **Live preview:** published as gh-pages `ddb2d24`, which replaced `73c3bf5`.
- **Public check:** `public_check.py --mailbox imap` passed with real email. The five messages Gmail delivered in
  that run each carry the credit band in HTML and the credit line in plain text. The certificate email still carries
  its PDF.

## Out of scope for these passes

- **Admin console pages:** covered by the accessibility suite, but not redesigned.
- **Email rendering:** covered by `tests/test_outbox.py` (bilingual, plain text and HTML, no codes in logs). The
  emails were not screenshotted in these passes.
