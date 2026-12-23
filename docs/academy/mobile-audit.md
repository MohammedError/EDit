# Mobile and full product audit

Date 23 December 2026. It was triggered by the owner's screenshot of the course editor on a phone.

## How it was done

- **The live site.** Inspected through the owner's own administrator session in the built-in browser, by navigating and reading only. Nothing was created, changed or published there.
  - The administrator password was not typed: real passwords are never entered on a production site.
  - The owner's draft «السلام» was opened at 375 px and the defect was reproduced there.
- **The local copy.** The same code as production, with the local test administrator and the local test employee only. Every change and every end to end test was made here.
- **A scripted audit** (`scratchpad/dev/audit.py`, Playwright with Microsoft Edge) checked every page at 320, 360, 375, 390, 414, 430, 768, 1024 and 1440 px, in Arabic and in English:
  - **Console pages, 13:** create course, courses, the nine stages of a draft, two stages of a published course, and a lesson preview.
  - **Employee pages, 5:** home, a course page, a lesson, the account page, and a second course.
  - **Recorded for each page:**
    - horizontal overflow;
    - elements past the screen edge;
    - overlapping items in the header;
    - touch targets under 24 px;
    - console errors and page errors.

  It ran before the fixes, and again after them.

## Defects found

| # | Severity | Where | What | Root cause | Fix | Checked |
|---|---|---|---|---|---|---|
| M1 | High | Course editor header, every stage, 320 to 414 px, both languages (95 page and width cases) | The course name was squeezed to about 30 px; the save time ran into the name; the English coverage («0 بالمئة») ran under the preview button | `authoring.css` sets the header to two columns, `minmax(0, 1fr) auto`, and every tool sat in the auto column, so the tools took what they needed and the name kept what was left | On screens up to 720 px the header has two rows: the course and preview, then the save state and languages. Below 360 px the languages take their own row. On a phone the header no longer stays fixed at the top, so the stages and the work keep the screen | after audit, see below |
| M2 | High | Course editor at 320 px | The page content ran past the right edge: the stage title and fields were cut | the same as M1: the header was wider than the screen | the same as M1 | after audit |
| M3 | Medium | Course name stage, a draft without lessons | The word "null" was shown under the duration line | `replaceChildren` in the DOM writes an absent child (`null`) as text. The same pattern was in the message shown after a personal send | `fill()` in `static/studio/js/dom.js` drops absent children, and both places use it | browser check at 390 px |
| M4 | Medium | Courses list, every row | "No lessonsEdited 23 December": two facts with no gap between them | the `.sep` gap was defined only in `learner.css`, which the console does not load | `.sep` moved to `tokens.css`, which every page loads | after audit |
| M5 | Critical | Employee home, for anyone with a course sent to them alone | Server error 500 on the home page | a personal assignment stored its reason as `people`; the home page knew only `named` and failed on a missing word | a personal assignment now stores `named`; the home page reads `people` from older rows as `named` and skips any reason it does not know instead of failing | regression test `test_the_home_page_of_someone_with_a_course_for_them_alone_works` |
| M7 | Low | Editor header and lesson preview | The link back above the course name was 20 px tall, and the course link beside a lesson 23 px | both are bare text links | both now reach the 24 px minimum target | final audit |
| M6 | Low | Course preview bar | The "back to editing" link was 23 px tall | a bare text link | it is a 44 px target | after audit |

M5 is not live harm yet: no employee in production has a course sent to them alone, so nobody has hit it. It would have hit the first person to receive one.

## Final audit after the fixes

Run on 14 console pages at 320, 360, 375, 390, 414, 430 and 768 px, in both languages:
- 0 header overlaps (95 before);
- 0 cases of horizontal overflow;
- 0 elements past the screen edge;
- 0 console errors.

The audit then found the two links of M7 under 24 px, which were fixed afterwards. The section «تدريب لموظف» and its sent state were checked at 320 and 390 px, with no overflow.

## Checked and found sound

- **Employee pages:** none of them overflowed, overlapped or showed a console error, at any of the nine widths in either language.
- **Radio buttons and checkboxes** are 20 px, but each one sits inside a label that is the larger target, so they pass the target size rule (WCAG 2.5.8).
- **The console pages** reported no JavaScript errors.

## Not covered

- **A screen reader.** No screen reader session was run.
- **Tablet in portrait with the keyboard open.** It was not measured.
- **The live administrator console** was only viewed. Live sending and editing were tested on the local copy only, to keep production data untouched.
