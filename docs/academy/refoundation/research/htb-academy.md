# HTB Academy as a reference for experience quality

Studied on 25 December 2026 in a real browser (desktop 1024 and 1440, phone 375), without an account. Nothing was
signed in, created or submitted, and no cookie banner was answered (the sign in page was read through its structure).
The owner asked for its level of craft, not its look: no dark theme, no hacker identity, no gamified currency.

## What was examined and what was not

| Area | Examined | How |
|---|---|---|
| Landing, catalogue, module preview with its open section | yes | browser, desktop and phone |
| Sign in, sign up, password recovery | structure only | browser accessibility tree (a cookie banner covers the page; the account site answered one request with 429, so loading stopped) |
| How modules, sections, questions, progress and rewards work | from official help articles | help.hackthebox.com articles 12256202 and 12741910 |
| Dashboard, in module player, questions and hints, notifications, certificates, profile, emails, phone app | **not examined** | all need an account; none was created |

## Verifiable observations

1. **One structural vocabulary, said everywhere.** Path, Module, Section. A section is "a single, focused webpage
   lesson" with theory, examples and an assessment at its end (help article 12256202). The same three words appear on
   every page and in every help text.
2. **The module preview answers four questions in order:** what it is (one sentence), what you will learn (a list),
   what it is made of (the sections, each marked as reading or interactive), and the one action (Start Module). Tags
   for level and area sit above the title. On a phone the action is in the first screen, full width.
3. **The section list stays beside the reading** (sticky), each section marked by its type, the current one marked.
4. **One emphasis voice.** Key terms inside the reading are set in a monospaced, highlighted face; the same voice marks
   commands and values, so a learner learns to read it as "this is the term that matters".
5. **The way on is one explicit action** ("Mark Complete and Next"), announced once in a callout at the end of the
   first section, never repeated as instruction afterwards.
6. **Progress pays out as you answer, not only at the end** (help article 12741910: rewards "awarded progressively
   throughout the Module as you answer questions"). The learner sees the effect of each answer.
7. **The return path is one button.** The dashboard shows the current path with Continue (help article 12741910).
8. **Sign up asks for one thing first:** an email (the form holds one field and a Sign up button; alternatives below).
9. **Sign in details:** every field has its own alert slot beneath it; the password field carries an attached show
   control; the short link "Forgot Password" has a full accessible name that says what it does.
10. **Estimated time is stated** for modules and paths in the help texts.

## What EVES ARTS takes, and how it is reinterpreted

| HTB principle | Our form | Status |
|---|---|---|
| One vocabulary | Course, unit, lesson in Arabic and English, used the same in the bar, the course page, the lesson and the Creation Center | applied in the new templates |
| Preview answers four questions | The course dossier: measures, title, summary, one action; then what you will be able to do, then the contents | applied |
| Section type markers | Each lesson in the contents and the course map says how many questions it asks, in the mono voice, instead of an icon | applied |
| List beside the reading | The course map in the margin of every lesson, current lesson on the red stem | applied |
| One emphasis voice | The mono voice is kept for measures; inside reading, emphasis stays bold in the serif, because the courses are not technical and a code face in an Arabic sentence would read as foreign | considered, not adopted |
| One explicit way on | The next lesson plate at the end of every lesson, marked once its required activities are done | applied |
| Progress as you answer | The lesson's segment of the track fills with each answer; the course painting gains its part as lessons complete | applied |
| One button to return | The next step on the home page, on the night stage | applied |
| Sign up asks for one thing | Not adopted as a flow: our single sign up request carries the rate limits and uniform answers that protect accounts. Its principle is applied: one column, the name hint quiet, password rules only once the field is used | principle applied |
| Field level error slots | Kept as they are: sign in shows one error for the form on purpose, so it never says which of email or password was wrong | not adopted, on purpose |
| Attached show control | Already in place (`signin.js`), restyled | applied |
| Full accessible names for short links | Applied to the course index actions ("Open the course" plus the course name for screen readers) | applied |
| Phone: the action in the first screen | Course dossier and next step put the action before the painting's full height on phones | applied |

## What is refused

The dark theme and acid green, the hacker voice, cubes and tiers, streaks and points, social sign in (no outside
identity providers in this product), marketing banners inside the product.
