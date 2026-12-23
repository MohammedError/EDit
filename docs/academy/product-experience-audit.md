# Product experience audit

Date 23 December 2026
Scope: the public pages, the employee pages and the administrator pages of EVE'S ARTS Academy

## Method

- **Real screenshots** of every main page: local copy of the code on this branch, with the four courses built from the same program files as production.
  - Arabic and English, at 390 px and 1440 px, 48 images, reviewed by the owner and then removed with the other development artifacts before deployment.
  - Taken with `scripts/capture_academy.py` and the local test accounts only, so no real employee account was used.
- **Production checked separately**, signed in as the administrator in the built-in browser:
  - the courses page;
  - an English lesson on a phone.
- **Code read** as each defect was traced to its cause, in:
  - the templates;
  - `static/studio/*.css` and `static/studio/js`;
  - `apps/courses/learn_views.py` and `apps/courses/covers.py`.
- Each finding records where it was seen, its cause in the code, the effect on the user, and its priority.
  - P1 breaks understanding or looks broken.
  - P2 adds effort or confusion.
  - P3 is polish.

## Findings

### A. Things that look broken

**A1. Stray numbers in the course contents** (P1)
- **Seen**: the course page and the side contents of every lesson, in both languages.
  - Each lesson row shows a lone number above it ("1" above "1 Signs of a suspicious message"), so every module seems to have its lessons counted twice.
- **Cause**: a general rule in `studio.css`, `ol:not([class]) > li::before { content: counter(item) }`. It was added so lists inside lessons would show plain numbers, and it applies to every list without a class, the contents list included.
- **Effect**: the contents, the map of the whole course, reads as a broken list.

**A2. Course covers look like empty boxes** (P1)
- **Seen**: the library on the employee home.
  - On a large screen, two of the four covers are a flat light blue box and one is a flat navy box.
  - On a phone, the same holds for every course not yet started.
- **Cause**:
  - A course not yet started is drawn as a line drawing only. Its thin 1.5 px lines are close in colour to the sheet behind them.
  - A scroll-driven animation (`.volume__art .art-lines`, `animation-range: entry 10% cover 50%`) keeps the drawing clipped away until the card has scrolled halfway into view. Until then there is nothing to see at all.
- **Effect**:
  - Courses cannot be told apart by their picture.
  - The page looks unfinished at the moment the employee chooses what to learn.

**A3. Two languages mixed on one screen** (P1)
- **Seen**: with the Arabic interface, the library showed every course title and description in English.
- **Cause**: `_library` and the waiting rows pick a course's language from `employee.preferred_language`, which was saved at sign up, not from the interface language the person has just chosen.
- **Effect**:
  - A person who switches to Arabic still sees English cards under Arabic headings.
  - The same happens the other way round.
- A course the person has already started must keep its own reading language. This mix only concerns courses not started yet.

**A4. Dates in the wrong language inside a course** (P2)
- **Seen**: an English course page in the Arabic interface showed "Enrolled on 23 2026 ديسمبر" (an Arabic month inside an English sentence, out of order).
- **Cause**: `_day` formats the date in the interface language, while the sentence around it is in the course language.

### B. Structure and order

**B1. The course in progress appears twice on the home page** (P2)
- **Seen**: the security course is the large highlight at the top, and then again as the last card of the library, with the same button.
- **Effect**: the page is longer than it needs to be, and the employee may wonder whether these are two courses.

**B2. The library is a zigzag of very large cards** (P2)
- **Seen**: each course takes almost a full screen on a large display (a cover of about 440 by 330 px, alternating left and right). On a phone, four courses run to about 4000 px.
- **Effect**:
  - The employee cannot compare the four courses at a glance.
  - Facts such as length and number of lessons are far apart.

**B3. The course page buries its action** (P2)
- **Seen**:
  - On a large screen, the title is 68 px, followed by the summary, outcomes, audience, facts, certificate rule, reading language and completion rule. The "Continue the course" button only comes at about 1200 px down.
  - On a phone it comes even later.
- **Effect**: the most common action, continue or enrol, is out of sight. The completion rule is repeated twice, once as a fact and once as a paragraph.

**B4. The phone header wraps** (P2)
- **Seen**: on a phone, the lockup wraps into four short lines ("EVES / ARTS / Academy / أكاديمية فنون حواء") beside a cramped language switch and two links. In the lesson bar, "My courses" breaks over two lines.
- **Effect**: the first 80 px of every page are untidy, and the links are under the 44 px target size named in WCAG 2.5.5 (benchmark section 2).

**B5. The sign in page has no word about what the Academy is** (P2)
- **Seen**: half of the screen is a light blue panel of thin circles, a course picture drawn at zero progress that fills as the fields are typed. Nothing on the page says what the Academy is for.
- **Effect**:
  - A new visitor sees no purpose and no identity beyond the logo.
  - The circles say nothing about the Academy.
- **Inferred**: the fill as you type is a novelty that adds no meaning. It also uses up the place where a first-time visitor would look for what this is.

### C. Forms

**C1. The show password control reads as a typed value** (P2)
- **Seen**: in Arabic, «إظهار» sits inside the empty password field with no edge or icon, so it looks like text already typed.
- **Benchmark**: GOV.UK places Show as a distinct button.

**C2. A second password field on sign up and on new password** (P3)
- GOV.UK advises against a confirm field once a show button exists.
- It was kept, because removing it changes the sign up and recovery rules on the server. The decision belongs to the owner.

**C3. The language switch sits at the very bottom of the sign in form** (P3)
- A visitor who does not read the page language must scroll to find it. On a phone it is below the fold.

### D. Lesson pages

**D1. Progress is told three times on one page** (P3)
- The lesson page says "Lesson 1 of 8" with a bar at the top, then "This lesson is done" and "1 of 8 completed" at the bottom, then the course picture on the side shows progress again.
- The bottom sentence is useful because it confirms completion. The top text and bar are enough for position.

**D2. The lesson heading is a softer colour than body text** (P3)
- The h1 uses a slate tone, so the strongest heading on the page has the weakest contrast.

### E. Administrator pages

**E1. The course editor works but is dense** (P3)
- The editor and the nine stages work, as tested live in the previous phase.
- The sources element shows five stacked fields per source with no visual grouping between sources, so three sources make fifteen fields in a single column.

**E2. "Saved at 17 و39"** (P3)
- **Seen**: the save status in the editor header writes the time as "17 و39".
- **Cause**: the owner's rule against punctuation removed the colon. The time is therefore written as hours and minutes joined by «و».
- It follows the owner's rule, so it is recorded here and not changed.

### F. Code and system

- **F1. Global rules leak into components.** Rules on `ol:not([class])` and `:where(p, …) { white-space: pre-line }` apply everywhere. A1 is the visible result.
- **F2. Sign in markup duplicated.** `registration/login.html` copies the whole sign in frame instead of extending `accounts/frame.html`. Any change to the frame has to be made twice.
- **F3. Values outside the tokens.** The tokens in `tokens.css` are sound: one navy, one red with one meaning, a 4 to 72 px spacing scale and three motion speeds. However, the larger files use their own values:
  - `learner.css` has 1613 lines, with transitions of 0.35 s and `cubic-bezier(0.2, 0.7, 0.2, 1)` next to the tokens;
  - colours repeat the token values in some places, written out as fallbacks;
  - some sizes are written in raw pixels.
- **F4. Motion.** The shared motion rules are consistent and respect `prefers-reduced-motion` and a "less motion" setting. These were checked in code:
  - the logo sweep;
  - the scroll sketch, which causes A2;
  - the page turn between lessons, which slides;
  - the ring while saving.

  The page turn slides the whole page sideways by 6%. Fluent 2 advises a fade, not a slide, for navigation (benchmark section 4).
- **F5. Not found page.** Production shows the designed page (`templates/404.html`). Locally, debug mode shows Django's technical page instead. That is a property of debug mode, not a defect.

## What already works and is kept

- The single navy and single red with one meaning, which follow the logo.
- The one typeface (Rubik) for both scripts.
- The calm white pages.
- Course content is wrapped in `bdi` and carries `lang`, and each course text runs in its own direction.
- The sources element on every lesson, numbered and dated.
- Reduced motion is respected everywhere.
- In the console, the start page, the courses list with its filters, and the nine stages with their review checks.

## Priorities taken into the redesign

1. P1: A1, A2 and A3. These are fixed first.
2. P2: A4, B1 to B5, C1 and C3.
3. P3: D1, D2, E1 and F1 to F4, as far as the time allows.
4. C2 and E2 are left for the owner to decide.
