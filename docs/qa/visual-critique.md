# Visual critique: Pause (تمهّل)

Two screenshot-based passes over every screen and state of the public journey, in Arabic (RTL) and English (LTR),
at 1440×900 (desktop), 768×1024 (tablet) and 390×844 (phone): 34 screens × 3 sizes × 2 languages = 204 captures a
pass, plus a contact sheet per screen with all six side by side.

```powershell
.venv\Scripts\python scripts\capture_screens.py --out build/critique/pass1
```

The script (`scripts/capture_screens.py`) walks the real journey against the local stack: it signs up with a
fictitious `example.test` address, reads the code from Mailpit, goes through the five pauses (deliberately tapping a
safe item and a wrong answer so the "looking" states show both verdicts), fails the questions once, passes, opens
the certificate, then the verification, retrieval and error states (expired session, unreachable API, invalid
link, unknown page). Captures land in `build/` (git-ignored); they contain no real data.

## Screens covered

| # | Screen / state | # | Screen / state |
|---|---|---|---|
| 01 | Landing | 21–23 | Question: unanswered, wrong (with the right answer and why), right |
| 02 | Start, invalid email error | 24 | Result: not yet (3 of 5) with pauses to review |
| 03 | Code, wrong code error | 25 | Result: passed |
| 04 | Welcome, name for the certificate | 26 | Certificate (preview, downloads, share link) |
| 05 | How the pauses work | 30 | Verify: valid certificate |
| 11–15 a | Each pause before pausing (the rush) | 31 | Verify: not found |
| 11–15 b | Each pause while looking (right and wrong verdicts) | 32 | Retrieve: link sent (enumeration-safe wording) |
| 11–15 c | Each pause done: the habit to keep | 33 | Download link invalid or expired |
| 20 | Questions intro | 34–36 | Session expired, service unreachable (auto-retry), page not found |

## Pass 1: findings

| Where | Finding | Severity | Fix |
|---|---|---|---|
| Scenes, desktop | The grey stage spanned the full width with the device centred and the pause control pushed to the far edge: lots of empty space, and the eye had to travel. | High | Before the pause, the device and the pause control form one centred group (`minmax(0,23rem) auto`). |
| Scenes, desktop | After pausing, the task and its findings sat *under* the stage, so people scrolled away from the message they were examining while tapping its signs. | High | From 1024px, after the pause the situation stays in view (sticky, left column) beside the task and the habit (right column). The switch happens under the saffron sweep, so it is never seen as a jump; under reduced motion it is instant. The pause control shrinks to a small "‖ Paused" row. |
| Pause 1 (SMS), all sizes | A sign that wrapped across two lines broke the sentence: a `<button>` renders as an inline block, so the highlighted phrase became a full-width box and the full stop after it dropped to the next line. | Medium | In-message signs are now true inline elements (`span role="button"`, focusable, Enter and Space, `aria-pressed`/`aria-disabled`), with `box-decoration-break: clone`, so highlights wrap with the text. The address list stays native buttons. |
| Pause 4 (links), phone | Addresses broke mid-word (`rawabiba / nk.example`) because the verdict tag squeezed the label. | Medium | Addresses break only after a dot or slash (`<wbr>`), and under 520px the verdict sits under the address. Also applied to the findings list and the browser bar in pause 5. |
| Pause 1 content | The fee was written as a bare number in Arabic and with the wrong currency context. | Low | "1.95 جنيه" / "£1.95"; content version 2026.12.3. |
| Result, desktop EN | "3 of 5. You need" / "4." left a one-word line. | Medium | The score is the big figure and the verdict its own line under it (still read as one sentence). All headings use `text-wrap: balance`. |
| Questions, desktop | Options stretched across the whole container while the question was limited to 40rem. | Low | The question block is limited to 46rem. |
| Landing | The five ‖ marks in the list were ink; the one brand accent (saffron) appeared only in the logo. | Low | The list marks use saffron, tying the list to the pause mark. The English display heading line height went from 1.25 to 1.08 (Arabic keeps its taller line for the ascenders). |
| Forms, intro, verify, states | Checked: no issues. Clear single column, errors next to fields with an icon and text (not colour alone), RTL mirrors correctly, the phone layout gives full-width buttons. | | |
| Certificate | Checked: no issues. The preview, the downloads in both languages, the share link and the honest email note ("if it hasn't arrived within a few minutes, check your spam folder") read well at all sizes. | | |

## Pass 2: verification

Pass 2 was captured after the fixes (`--out build/critique/pass2`). Results:

- **Desktop scenes:** the situation and the task sit side by side after the pause. Signs tapped in the message are
  explained right next to it, and the habit appears in the same column. Before the pause, the device and the pause
  control read as one group.
- **SMS signs:** highlights wrap with the sentence, and punctuation stays with its word.
- **Addresses:** on the phone they break at dots and slashes only, with the verdict under the address.
- **Result:** the score and the verdict sit on separate lines in both languages. A class name clash with the verify
  card (`.verdict`) was caught in pass 2 and renamed (`.result-verdict`).
- **Tablet and phone layouts:** unchanged, stacked, already good in pass 1.
- **Regression checks after the fixes:**
  - The E2E acceptance suite (18 tests) and the accessibility suite (5 tests, axe on every screen and state) pass.
  - The backend suite passes.

## Out of scope for these passes

- Admin console pages: they are covered by the accessibility suite, but not redesigned here.
- Email rendering: covered by `tests/test_outbox.py` (bilingual, plain text and HTML, no codes in logs). Screenshots
  of the emails were not part of these passes.
