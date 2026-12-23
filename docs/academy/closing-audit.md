# Closing audit

Date 23 December 2026

The final phase was audit, cleanup and verification, with no new features. Results are given as observed. Anything that was not tested is listed at the end.

## 1 Identity, as approved

- **Phrase:** «فن الإتقان» / "The art of getting better", in every place beside the logo: account pages, employee header, console, error pages and emails.
- **Symbol and colours:** unchanged.
- **Brand spelling:** visible text writes the brand "EVES ARTS". The email logo alt text was aligned with this. The sender name stays "EVE'S ARTS Academy".
- **Kept as approved:** the email design, collapsible lesson sources and the "Training for one employee" section.

## 2 Cleanup (checked unused before removal)

- **69 interface strings, in both languages.** Each was searched for across every tracked file and for dynamic use. The `problem_*` strings stay, because the legacy assignment page builds their names.
- **Two email images** that were no longer referenced: `email-logo.png` and `email-mark.png`.
- **Two fonts and their licences.** ReadexPro and ReemKufi were referenced nowhere.
- **One template.** `core/employee_home.html` was referenced nowhere; its only mention is a comment in the translation file.
- **Dead code.** The email preview no longer rewrites an inline logo that emails no longer carry.
- **Kept on purpose:**
  - `favicon.svg`, used by the static site edition;
  - the brand's source SVGs;
  - the old program files `customer_service.py` and `workplace_technology.py`, unpublished and kept as content history;
  - `seed_preview`, a command for preview environments.
- **Legacy pages not redesigned.** Two strings still contain "EVE'S ARTS". They sit in legacy pages (`templates/base.html` and the awareness certificate check), outside this phase.

## 3 Link crawl (local copy, same code)

- **Visitor:** 15 internal addresses, with no error.
- **Administrator:** 76, with no error.
- **Employee:** 57, with no error.
- **Employee refused the console:** `/studio/`, `/studio/courses/` and `/studio/individual/` answer 403; `/manage/` and `/system-admin/` redirect.
- **External source links in the program files: 54 checked.**
  - Automated requests got 403 from the publishers: doi.org, Dell, Harvard, ISO and OSHA.
  - FTC answered 404 to the script, but a browser-style fetch found the three FTC pages and the OSHA page live (200) with the expected titles.
  - The Harvard link refused every automated read, so it could not be confirmed.

## 4 End to end through the interface (local, Playwright with Microsoft Edge)

- **The editor**, through its own controls:
  1. created from the start page;
  2. summary, aim and audience;
  3. two lessons;
  4. text, a source with all fields and a question with two answers;
  5. the second lesson.

  All of it was saved and held after a full reload. The publish stage listed what was missing until the scoring choice was made. Then:
  - the link check reported "all links work";
  - the six review checks were ticked;
  - version 1 was published from the button;
  - the course was opened to all employees as required.
- **The employee**, at 390 px:
  - the course appeared under «مطلوب منك تدريب واحد» (one training is required of you);
  - the question gave feedback, and the sources stayed closed until opened;
  - both lessons were done and the course passed at 100 percent against 60;
  - one certificate PDF (98 KB) and one certificate email record;
  - the course moved to finished on the home page.
- **Training for one employee with an account:**
  - the review said "has an account", and the email preview did not ask for an account;
  - it was sent once;
  - it was first on that employee's home page and not in the library;
  - another employee got 404 on its course, summary and certificate pages.
- **Training for one employee without an account:** tested in the browser earlier the same day (`mobile-audit.md`, `individual-training.md`).
- **No console errors** appeared in any of these runs.

## 5 Security review

- **Permissions:**
  - one Administrator in production;
  - employees refused the console on the server (403);
  - training for one employee private on the server (404 for others);
  - covered by automated tests.
- **Links and tokens:** tests cover expiry, single use and replacement for sign up, reset and administrator links. Live: a used confirmation link was refused, and an old password stopped working after a reset.
- **Sessions:**
  - they last 8 hours;
  - cookies are HttpOnly, SameSite Lax and Secure;
  - sign in locks after 5 failures (axes);
  - debug is off and `check --deploy` reports no issues;
  - strict headers are in place: CSP, X-Frame-Options DENY, nosniff, Referrer-Policy and Permissions-Policy.
  - **HSTS:** Django sends no HSTS header. Every `.dev` domain, `workers.dev` included, is on the HSTS preload list built into browsers, so HTTPS is forced anyway.
- **Dependencies:** the 47 packages installed in production were checked against OSV.
  - **cryptography 46.0.7** had six advisories, fixed in 48 to 50. The requirement capped it below 47; it was raised to `>=51.0.1,<52`. msal accepts up to 53. 601 tests passed, including backup encryption (`test_offsite_backup`) and webhook signatures (`test_outbox`), and production now runs 51.0.1.
  - **Pillow 13.0.0** has one advisory in `ImageMath`, with no fixed release yet. The Academy does not use `ImageMath`.
- **Secrets:** the 31 commits pushed were scanned for key, token and password patterns, and none matched.
  - No `.env`, key or credential file is tracked.
  - The owner's real addresses appear nowhere: the docs use `<name>@<account>` placeholders.
  - The addresses in the tests are made up.
- **Server logs** since the final deployment: no 500 and no unhandled error. The only traces are the expected Permission denied warnings from the test of employee access.

## 6 Automated tests

601 passed, 0 failed. This includes the tests added in this phase for the password rules, the training for one employee, email pictures and the experience fixes.

## 7 Release

- **Backup:** `academy-manual-20261223-090248.dump`. It was restored into a scratch database, where users, employees, courses, versions, enrolments, certificates, blocks and audit rows all matched production. The scratch database was then dropped.
- **Migrations:** none new (0013 was already applied).
- **Rollback:** the image `academy-app:before-closing-20261223` and that backup.
- **Deployed:** the code of commit `17d8654`. The commits after it change documentation only (`docs/`), which is not part of the server image.

## 8 Live smoke test on production

A temporary account on the owner's Gmail (plus address) was used and deleted afterwards with everything it created.

- **Routes:** the public pages answer 200. The console and the employee pages redirect to sign in. The email pictures and `/healthz` answer 200.
- **Sign up:** a weak password was refused, naming the capital letter and the digit it lacked. The sign up then went through.
- **Confirmation email:** only it was in the inbox before confirming. It survived two scanner opens, and confirming signed the person in.
- **Account:** 4 library cards. The employee was refused the console (403). Sign out works. A wrong password gets a generic message. Sign in works.
- **Course:**
  - the security course was completed, with 8 lessons and 11 activities;
  - the summary page opened and the certificate PDF was 96 KB;
  - the course showed as finished on the home page.
- **Reset:** one field. A password without a digit was refused. The new password was saved; the old one was then refused, and the new one signs in.
- **Emails:** five arrived, all in the inbox with SPF, DKIM and DMARC passing.
  1. confirmation;
  2. welcome, once;
  3. certificate, with its PDF;
  4. reset;
  5. password changed.
- **After the cleanup:** 4 users, one Administrator and 5 courses, as before the test. `manage.py check` reported no issues.

## 9 Not tested or not complete

- **Mail apps:** Outlook on a phone, Apple Mail and Outlook for Windows were not opened. Gmail on the web was checked visually earlier the same day.
- **Accessibility:** no screen reader session was run.
- **Training for one employee on production:** not sent live, to keep production free of test courses. It was tested end to end on the local copy, and its pages are live and protected.
- **Harvard link:** the source link in the AI course could not be confirmed by an automated reader.
- **Legacy pages:** the two legacy strings in section 2.
