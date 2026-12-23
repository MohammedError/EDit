# Design direction

Date 23 December 2026

This file builds on `docs/design-rationale/source.md`. It does not replace it.

The identity stays as it is defined there:
- the logo is the only source of identity;
- navy carries every action and every finished state;
- red has one meaning, "needs attention";
- course artworks are built only from the four shapes inside the symbol;
- one typeface, Rubik, serves both scripts.

No new identity is invented here. The Academy has no official brand guideline to cite. Everything below is a design decision taken from the logo, the research in `product-research-benchmark.md` and the defects in `product-experience-audit.md`.

## Character in one line

A quiet reading room with one strong colour. White pages and navy actions. Each course is recognised by its own picture, and every screen leads with the one thing to do next.

## Principles and what each one changes

1. **What to do next comes first.** On the home page, the course page and the lesson page, the main action sits in the first screen on a phone. The course page used to put the button about 1200 px down (audit B3).
2. **Nothing shown twice.** A course in progress appears once on the home page (audit B1). Progress on a lesson page is stated once at the top and confirmed once at the end (audit D1).
3. **One language per screen.** Course cards follow the interface language until the person has chosen a reading language for that course by enrolling. Dates are written in the language of the sentence they sit in (audit A3 and A4).
4. **Pictures are never empty.** A course not yet started shows its whole composition in a light tint. Paint still reports real progress (audit A2).
5. **Compare at a glance.** The library is a grid of equal cards rather than a zigzag of screen-sized panels (audit B2).
6. **Components own their look.** No global rule styles a component it does not know about. The number rule is limited to the lesson content area (audit A1 and F1).

## System decisions

### Spacing

The existing scale is kept: 4, 8, 12, 16, 24, 32, 48 and 72 px. It matches the 8 px base unit and the small, medium and large bands documented by Atlassian.

Raw pixel gaps in the changed components are replaced by these tokens.

### Type

The existing scale is kept, with these rules:
- **Course and lesson titles**: the course title on its page drops from up to 68 px to up to 44 px (`--text-2xl` to `--text-3xl-soft`), so the summary and the action fit in the first screen.
- **Headings**: lesson headings use `--ink`, the strongest tone, not the soft slate (audit D2).
- **Line length** stays at a measure of 680 px, about 70 to 80 characters in English. That is the limit Primer recommends.
- **Arabic**: no letter spacing anywhere on Arabic text. The lockup's secondary line had 0.02 em applied in both languages; it now applies only to English. Arabic reading text keeps the looser line height of 1.8, against 1.65 for English.

### Colour

No change to the palette.
- The sign in panel uses the navy sheet with the fully painted artwork, instead of a pale sheet with lines.
- Thin lines on pale sheets were too faint to read as a picture.

### Edges and depth

One radius of 3 px for controls. Cards use 4 px.

There is no shadow on cards. A shadow is kept only for things that float over the page, which is the existing rule.

### Focus

- **Ring:** one focus ring everywhere, a 2 px navy outline with a 2 px offset. It meets the WCAG 2.4.13 thresholds read in the benchmark.
- **Targets:** header links and the language switch are at least 44 px tall on touch screens.

### Motion

Three durations, aligned with the short and medium Material tokens read in the benchmark:
- **Quick, 120 ms**: hover and press feedback.
- **Move, 200 ms**: a section opening or a choice being marked.
- **Scene, 320 ms**: content entering, or a picture painting a step.

One curve is used, the Material standard `cubic-bezier(0.2, 0, 0, 1)`.

Changes to existing motion:
- **The page turn between lessons** becomes a short fade with a 12 px drift. It was a 6% sideways slide of the whole page. Fluent advises a fade for navigation, and a full-width slide is the kind of large motion WCAG 2.3.3 asks to keep optional.
- **The scroll sketch in the library** is removed, because it caused the empty covers.
- **The logo arrival** stays, once per visit, but now lasts 700 ms. It used to last 1000 ms.
- **Kept as they are**: the ring while saving, the paint of a right answer, the cover painting a lesson as it completes, and the course picture travelling from the list into the course page (view transition).

With reduced motion, or with the "less motion" setting, every movement stops. Colour and opacity changes remain, as WCAG allows.

## Components rebuilt

| Component | Before | After |
|---|---|---|
| App header, employee | The lockup wrapped into 4 lines on a phone; links were small underlined text | One row: the lockup in a compact form on a phone, with the Academy name on one line; links as 44 px targets; the language switch kept as a pill |
| Sign in frame | A pale panel of lines that filled as fields were typed; nothing about what the Academy is | A navy brand panel with the full artwork and one line on what the Academy is; the language switch at the top of the form; one shared frame instead of a copy in `registration/login.html` |
| Password field | «إظهار» inside the field like a typed value | A separated button at the field's end with a divider line and the label in the action colour |
| Course card | A full-width zigzag with a 4:3 cover of up to 440 px | A grid card with a 16:9 cover, state, title, two lines of summary, facts and one button; two columns from 760 px, one on a phone |
| Home | The focus course, then the library, which repeated it | Focus, then the courses asked of you, then the library without the focus course, then finished courses |
| Course page | A full-bleed navy slab holding everything | A header with the title, summary, action and progress side by side with the picture; then two columns: the contents as the main column, and the details (outcomes, audience, facts, certificate rule, reading language) beside it |
| Contents list | Stray numbers above every lesson | One number, the title and the state |

## What is deliberately not done

- No statistics dashboard for the administrator.
- No gamification.
- No new colours.
- No new typeface.
- No dependency added.
- The second password field and the time format in the editor stay as they are, pending the owner's decision (audit C2 and E2).
