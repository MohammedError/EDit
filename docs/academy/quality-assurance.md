# Quality assurance

Date 23 December 2026

Every result below was observed in this session. Each section says which kind of test it was. Nothing here was run on production: the redesign is local only and has not been deployed.

## 1 Automated tests

- `pytest tests` on the local copy (SQLite): **588 passed, 0 failed**.
- This includes 20 new tests in `tests/test_experience_redesign.py`.
- Two existing tests were updated for the new password rules: the test password, and the expected error code.

## 2 Local browser tests of real flows

Run on the local server (`localhost:8000`) with headless Microsoft Edge through Playwright. The test account was created for the run with a made up address on `example.test`. The scripts are in the session scratchpad, not in the repository.

| Flow | What was done | Observed result |
|---|---|---|
| Sign up, phone, Arabic | Open the page, focus the password, type a password with small letters only, press submit | The rules are hidden on arrival and shown on focus; only "small letter" is ticked; the submit is stopped in the page, with length, capital and symbol marked |
| Show button | Press «إظهار» | The field shows the text and the button reads «إخفاء» |
| Valid sign up | Type `Harbour-at-dusk` and submit | All four rules ticked; the page moves on to «تحقق من بريدك» |
| Verification | Open the link from the email in the server log, press the button | Lands on `/learn/` |
| Library language | Arabic interface | The four titles are in Arabic |
| Sign out | Press «تسجيل الخروج» | Lands on the sign in page |
| Wrong password | Sign in with a wrong password | «البريد أو كلمة المرور غير صحيحة»; the password field is cleared and the email is kept |
| Sign in | Correct password | Lands on `/learn/` |
| Language switch | Press English | The four titles are in English |
| Course page | Open Responsible Marketing Basics | The "Enrol and start" button sits within the first 900 px of the screen |
| Enrol and lesson | Press it | Lesson "Who the customer is" opens |
| Activity | Choose a wrong answer and check it | Feedback appears: "Not correct", with the reason and "Try again" |
| Access | The employee opens `/studio/` | 403 |
| Password reset | Request a link, open it from the email in the server log, save `Harbour-at-dawn` | One password field; then "Your password has changed" on the sign in page, and signing in with the new password works |
| Console errors | All the flows above | None, apart from the expected 403 when the employee opens the console |

One attempt to submit the reset form while skipping the page check posted the language form instead. Server-side enforcement on the reset page is therefore proven by the automated test `test_a_new_password_is_held_to_the_same_rules_on_the_server`, not by that run.

## 3 Accessibility checks (local, scripted)

- **Keyboard order on sign in:** email (autofocus), then password, then Show, then the sign in button, then forgot password, then create account, then the skip link, then the language switch.
  - Before this was fixed, forgot password came between email and password. It now comes after the password field.
- **Focus ring:** 3 px solid on links and buttons. Form fields keep their 2 px focus border.
- **Header targets on a phone:** no link or button in the header is under 24 px tall on the home, course and lesson pages. The header links are 44 px.
- **Horizontal overflow at 390 px:** 0 px on the home, course and lesson pages.
  - The console overflowed by 73 px before the fix, which was visible in the before screenshot of the create page at 390 px. It fits in the after shots.
- **Contrast:** the colour pairs are computed from `tokens.css` and checked by `test_the_design_rationale_matches_the_real_tokens`. No colour was added.
- **Reduced motion:** the rules for `prefers-reduced-motion` and for the "less motion" setting are kept. They were checked in code, not with a screen reader.
- **Not done:**
  - no screen reader session;
  - no automated audit with axe or Lighthouse, because it would need a download the project does not have;
  - text scaling to 200 % was not measured.

## 4 Performance, local lab measurement

Measured with `PerformanceObserver` in the browser on the local development server. These are lab values on one machine, not field data at the 75th percentile, so they only show that nothing in the redesign is heavy.

| Page | LCP | CLS | Requests | Transferred |
|---|---|---|---|---|
| Sign in, desktop | 184 ms | 0 | 9 | 128 KB |
| Home, phone | 60 ms | 0 | 8 | 145 KB |
| Course, phone | 56 ms | 0 | 11 | 156 KB |
| Lesson, phone | 76 ms | 0 | 11 | 163 KB |

The good thresholds read on web.dev are LCP up to 2.5 s and CLS up to 0.1. INP was not measured.

## 5 Visual inspection

52 after screenshots against 48 before screenshots, compared side by side, reviewed by the owner with commit c2312a6, then removed before deployment as development artifacts. The account page has no before image. Reviewed by eye in this session:
- the home and course pages in Arabic at 1440 px;
- the home and lesson pages at 390 px;
- sign in and sign up in both languages;
- the console's create page and courses page.

Problems found during this review and fixed before the final capture:
- The card text clamp ended with an ellipsis, which the owner's rules ban. The clamp was removed.
- The audience fact was squeezed into a narrow column. It now takes the full row.
- The password symbols displayed reversed inside Arabic text. They are now isolated left to right.
- The home link lost its accessible name on a phone. It is now hidden from sight only.

## 6 Not verified

- **Production.** Nothing was deployed, so the production site still shows the old design.
- **The certificate and summary pages.** The local test employee has not completed a course, so they were not captured. They use the same tokens, but their layout was not changed.
- **The emails.** They were not changed. The verification and reset emails were read in the server log during the flows above.
- **Reference products.** Linear, Stripe, Notion, Figma, Coursera and the others were not inspected visually. The built-in browser needs the owner's approval for each new site (see `product-research-benchmark.md`).
