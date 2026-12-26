# Final polish: themes, recognition, the certificate email, cleanup

Directive: "Final product polish, creative excellence and handover" (26 December 2026). Research:
`research/final-polish.md` (sourced, with what could not be verified marked). Branch `polish/final`.

## What the research changed

| Finding | Where it landed |
|---|---|
| A stored theme written by the server, colours from `light-dark()`: no flash, no script, CSP unchanged | `apps/core/theme.py`, `<html data-theme>` and the `color-scheme` meta in every shell, tokens in `tokens.css` |
| Dark is a separate design: tinted dark not black, ivory not white, lighter surfaces for depth, a lifted red | the dark column of every colour token; contrast computed for each pair (body 14.5, links 9.8, red text 8.1, control edges 5.3) |
| Celebrate in proportion; small wins matter most at work; no streaks, points or rarity | a line and one more part of the painting per lesson; the unveiling only for a passed course |
| Browsers refuse sound without a press on the page itself | the unveiling starts from the employee's own press, which also plays the optional sound |
| Keep the "already shown" state on the server, offer a replay (Apple's award collection) | `Enrollment.unveiled_at`, "see the moment again" on the result page |
| Returning after about 30 days is intimidating; show the place left, once, without guilt | a quiet welcome back on the home page when the last activity is 30 days old |
| Gallery text: short lines, the work, then the person, then the date | the wall label of the unveiling and of the email |
| Email: Gmail ignores dark styles and darkens on its own; styles inline; no variables, flex, grid, shadows, web fonts; PNG at 2x; under 102 KB; plain text | `templates/emails/academy/recognition.html` (11 KB), `exhibit-*.png` at 960 by 720 |

## Designed and built

**Two rooms of one gallery.** Light is the gallery by day (unchanged). Dark is the gallery after hours: walls `#0c1724`,
raised surfaces `#111f2e`, ivory ink `#ebe6db`, the navy action turned to the paintings' light blue `#9cc3eb` with
dark text on it, the red lifted to `#f2939b` for small text. Occasions (the night stage) are lit from above in both
rooms. The paintings keep their colours: they are the works on the wall. The logo's dome turns ivory on dark (the
reversed form for a dark ground), its red never changes. The choice is light, dark or the device's own setting; it is
kept on the account (it follows the person to another device) and in a cookie before signing in. The switch sits in the
employee's account menu, the Creation Center bar, the administration bar and the account page.

**Recognition.**
- Each lesson: the way on carries the course painting; when the last required activity of the lesson is answered on
  that page, the painting gains this lesson's part and one line says so. Never on a revisit.
- The course: the result page shows the result at once; beside it the finished painting hangs framed under a veil.
  The employee presses "Unveil your painting": the veil lifts like cloth drawn up, the last part paints in, the frame
  settles, the wall label appears line by line (the course, "Completed by" and their name, the date, "The fourth
  painting in your collection", "Your collection is complete" when it is, and the earlier paintings as a small strip).
  About three seconds; any key or press finishes it; with less motion the veil simply goes. Focus moves to the label and
  a live region announces it. Kept once on the server; it can be seen again.
- The sound: a rising open chord made in the browser (no file), slightly retuned each time, off until the person turns
  it on in their account, and only ever from the press itself.
- The certificate email: the same exhibit. The finished painting framed on the night stage with its wall label, then
  the certificate (still attached as a PDF), the number, one square button to the result page, how anyone checks it.
  Its delivery is unchanged: issued when a course is passed, queued once in the outbox, sent to the holder alone.

**One visual system.** The administration stylesheet takes every colour from the shared tokens, so its pages have both
themes; 107 rules that only styled the retired portal were removed.

## Removed (commit 186d653, reviewed before merging)

The awareness experience (its API under `/api/v1/`, codes, certificates, admin and management pages), the old employee
portal (`/my-progress/`, `/settings/`, `/programs/...`), the old certificates (`/certificates/`, `/manage/certificates/`),
the static `site/` and `web/` editions and the compose `frontend` service, their settings and `django-cors-headers`.
About 22,000 lines. Their production tables are empty (counted before the change); their models and migrations stay, so
the schema does not change. `/verify/` used to redirect to `http://localhost:8090/EDit/verify/` in production; it now
redirects to `/check/`.

## Data and rules preserved

Two additive columns with database defaults (`accounts.User.theme`, `celebration_sound`) and one nullable column
(`courses.Enrollment.unveiled_at`): the previous release keeps working on the new schema, so rolling back the image needs
no restore. No record is rewritten. Certificate issuance, the outbox, permissions, the five steps and publishing are
unchanged.

## Also fixed

A decimal in the lesson painting's starting point was written with an Arabic comma for employees using Arabic, so the
"grows from your last visit" animation never ran for them; both painting attributes are now written unlocalized.

## Verification

See `record.md`, Final polish.
