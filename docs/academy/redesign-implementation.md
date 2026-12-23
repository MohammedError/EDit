# Redesign implementation

Date 23 December 2026
Branch `redesign/employee-awareness-experience`. All work is local: nothing is deployed and nothing is pushed.

Each change below gives the problem, the evidence, the decision, what changed and how it was checked. Audit numbers refer to `product-experience-audit.md`.

## 1 Root causes fixed

| Problem | Evidence | Decision and change | Files | Checked by |
|---|---|---|---|---|
| A1 Stray numbers in the course contents | before shots `course-*`, `lesson-*` | The list numbers now apply only to lists inside lesson text (`.prose`, `.ProseMirror`). Navigation lists keep their own numbers | `static/studio/learner.css`, `static/studio/studio.css` | after shots; `test_list_numbers_belong_to_lesson_text_only` |
| A2 Empty covers | before shots `home-*` | Every piece not yet painted gets a light tint (`GHOST = 0.16`) under its outline, on the site, in certificates and in email. The scroll sketch that clipped the drawing away is removed. Paint still reports real progress | `apps/courses/covers.py`, `static/studio/covers/*.svg` (rebuilt), `static/studio/tokens.css` | after shots; `test_a_picture_not_painted_yet_is_still_a_whole_composition`; `test_the_library_does_not_hide_pictures_until_scrolled` |
| A3 Mixed languages | before shot `home-ar-desktop` | A course not begun is shown in the interface language in use now. `learning.wanted()` reads `employee.reading_now`, which the learner pages set for the request only and never save. Started courses keep their own reading language. Emails still use the saved preference | `apps/courses/learning.py`, `apps/courses/learn_views.py` | live QA run: Arabic titles, then English after the switch; `test_the_learner_pages_read_the_interface_language` |
| A4 Dates in the wrong language | before shot `course-ar-desktop` | A date is formatted in the language of the sentence it sits in | `apps/courses/learn_views.py` (`_day`) | after shot shows "Enrolled on 23 December 2026" |
| Focus ring 328 px | found in code: six controls used `--outline-width`, the contents panel width | New `--focus-ring` token (3 px), used by the global focus rule and by those six controls | `tokens.css`, `learner.css`, `studio.css`, `workshop.css` | `test_focus_rings_use_the_focus_token` |

## 2 Employee pages

- **One header for every employee page** (`.app-bar`). It replaces `.learn-bar` and `.home-top`, whose duplicated rules were removed.
  - The lockup leads home.
  - On a phone, the symbol stands alone and the language switch shows the other language only. Links are 44 px targets.
  - The home link keeps its name for screen readers on a phone.
  - Files: `templates/courses/learn/bar.html`, `templates/courses/learn/home.html`, `templates/accounts/account.html` and `templates/courses/check.html`.
- **Home.**
  - The library leaves out every course already shown above it, so no course appears twice.
  - The library is now a grid of equal cards with a 16:9 picture. It replaces the zigzag of screen-sized panels.
  - The two explanatory lines under the library title and the hint under "available to you" are gone.
  - The focus panel sits inside the page width instead of filling the whole screen.
  - Files: `home.html`, `learn_views.py` and `learner.css`.
- **Course page.**
  - A header with the title, the summary and the action. The button sits within the first screen; this was measured in the QA run.
  - Below it, the contents beside the details: outcomes, audience, facts, the completion rule and the reading language.
  - When there is a pass mark, the certificate is no longer stated twice.
  - On a phone, the details come before the contents.
  - File: `templates/courses/learner/cover.html`.
- **Lesson heading** uses the strongest ink.

## 3 Account pages and password rules (owner instruction of 23 December)

### Rules (final, owner approval of 23 December 2026)

- **Where they live.** The rules are in `apps/accounts/passwords.py`:
  - at least 8 characters;
  - one capital English letter (A to Z);
  - one small English letter (a to z);
  - one number (0 to 9);
  - no symbol is required;
  - and, on the server only, the password must not be on Django's list of common passwords.
- **The earlier versions are gone.** The first version of this redesign used 12 characters and a symbol. The owner replaced it with the rules above before deployment.
- **One validator.** It replaces the four validators of Django (`config/settings.py`), so sign up, a new password and the administrator activation all use the same rules.
- **The page uses the server's values.** It reads the length from the server through `{% password_rules %}` and `templates/includes/password_field.html`. `static/studio/js/signin.js` checks the same four rules as they are typed.
- **Shown only when relevant.** The list stays hidden until the field is used. A submit that misses a rule is stopped in the page, with the missing rules marked. The server refuses the same password for the same reasons.
- **Recorded for later.** OWASP and NIST SP 800-63B rev 4 advise against composition rules, and OWASP calls passwords under 15 characters weak without MFA. The owner decided on these rules, and they are implemented as decided.

### Account pages

- **One shared frame.** All account pages use one frame (`accounts/frame.html`), and `registration/login.html` no longer copies it.
  - Layout: the form on white, beside the fully painted artwork.
  - Top of the form: the lockup and the language switch.
  - Below the form: one line on what the Academy is.
- **Show button.** The password field has a separate show button, set off by a line.
- **Forgot password.** The link now sits after the password field, so the keyboard goes from email to password directly.
- **One password field.** The second password field was removed from sign up, from new password and from administrator activation, as GOV.UK advises once a show button exists. The server still compares a second copy if one is sent.
- **Language.** The language radio buttons were removed from sign up. The account takes the interface language the person is already using, and it can be changed later on the account page.
- **Text removed:**
  - the lead on sign up;
  - the email hint;
  - the forgot password lead;
  - the confirmation page body;
  - the administrator page leads;
  - the long spam advice (now one line);
  - the account page hints (now short).
- **Text kept:**
  - the name hint, "shown on your certificates", which prevents a real mistake;
  - the username rule for the administrator;
  - the link expiry times;
  - the neutral privacy wording.

## 4 Console

- **Header on a phone.** The console header no longer overflows a phone. It was 463 px wide at 390 px, and now shows the symbol alone and the other language only.
- **Courses page.** The first line of its lead is removed. The line that matters stays: a published course is not visible until it is opened to employees.

## 5 Motion

These follow `design-direction.md`:
- **Durations:** 120, 200 and 320 ms, with the Material standard curve.
- **Page turn:** between lessons it is now a 12 px fade instead of a 6% slide.
- **Logo arrival:** shorter, 700 ms instead of 1000 ms, and it now runs on the lockup symbol of the new headers. Its old target selectors no longer existed.
- **Reduced motion and "less motion":** both still stop everything.

## 6 Tests added or changed

- `tests/test_experience_redesign.py`: 21 tests covering the password rules on the server and in the page, the single field, the language of courses not begun, no repeated course, unpainted pictures, list numbers, and focus rings.
- `tests/test_administrator.py`: the test password meets the final rules, and a short password is now refused with the name of the rule it misses (`length`) instead of a general `password_weak`.
- `docs/design-rationale/index.html` was rebuilt from the changed tokens. Its test checks that it matches them.

## 7 Not changed, and why

- **No production change.** Nothing was deployed or pushed. No Docker, DNS, mail or hosting setting was touched.
- **No course content changed.**
- **The legacy pages** behind `LEGACY_EMPLOYEE_PORTAL` and the old manage pages hidden by `CONSOLE_FOCUS` were not redesigned, because they are not offered to anyone.
- **The editor time "17 و39"** (audit E2) follows the owner's rule against punctuation, and is left for the owner to decide.

## 8 Cleanup before deployment

- **Removed from the repository:**
  - the before and after screenshots (`docs/academy/screens`);
  - 15 interface strings no longer used anywhere, in both languages.
- **Removed from the local `build` folder:** about 315 MB of earlier screenshots, previews, test logs and a development database. None of it is part of the server image.
- **Kept in `build`:** the backup key, the access files, the run and log folders, the mail relay files and the static web edition, which the deployment scripts use.
- **Removed from the local database:** the local test account used for the browser tests.
- **Kept:** `scripts/capture_academy.py`, so the screenshots can be taken again for any future review.
