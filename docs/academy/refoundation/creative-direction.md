# Creative direction: precise craft

The academy of an arts company that teaches people to get better at their work. Its tagline is فن الإتقان, the art of
getting better. The direction joins the two halves of that phrase: the precision of an instrument and the warmth of a
made thing. Someone entering should feel an exact system at work (a grid that holds, measured type, hairline rules,
numbers set like readings) carrying things made with care (paintings, an editorial serif, warm paper). Nothing in it
is borrowed from an institution: the standard is borrowed, the form comes from EVES ARTS.

**A correction made during the work.** The first version of this direction used a warm paper ground and IBM Plex Sans
Arabic. The project's own design record of 20 December 2026 had set both aside: warm paper recalled the design the
company rejected, and Plex is the face of government platforms, so it does not distinguish the company. The direction
now uses white and Rubik (the face of the owner approved redesign) for the interface, and adds what is new: the serif
for the story, the mono for measures, the night stage, the rule based layout and the motion moments.

Research behind each decision: `research/design-references.md` (D), `research/learning-and-editorial.md` (L),
`research/authoring-and-motion.md` (A), `research/content-audit.md` (C), `research/app-audit.md` (P).

## 1. What the product must feel like, and what it must never feel like

| It is | It is not |
|---|---|
| Exact: aligned to one grid, every number in its place | A dashboard of cards and widgets |
| Calm: one action at a time, space instead of boxes | A marketing page with slogans |
| Editorial: titles and lessons set like a good publication | A form with text pasted in |
| Alive where it matters: an answer, a reveal, a passed course | Animated for its own sake |
| Two native languages, each set as itself | English mirrored into Arabic |

## 2. Identity drawn from the brand

- **Colour.** Navy `#0D4170` (the logo's) is the ink of the brand: every action and every done state. Red `#BE202F`
  (the logo's second colour) means one thing only: now, or needs attention. The page is pure white, the ground the logo is shown on
  (`docs/design-rationale/source.md`); quiet bands are a navy tint. A deep night navy is reserved for the few moments that are a stage: a lesson opening, a passed
  course, the certificate. No gradients, no glass, no decorative shadow.
- **Geometry.** The symbol is a ring with a stem holding a dome. The logo itself is never redrawn, recoloured, cropped
  or repeated. Its three shapes become three jobs in the interface:
  - **Stem, a straight line:** where you are and what comes next. It marks the current item on the edge where the
    sentence starts, joins numbered steps, and is the short line a button grows toward where the sentence goes.
  - **Ring, a circle:** completion. A course's progress closes like a ring, clockwise in both languages (circular
    progress and the logo are never mirrored: W3C, Material, D); passing closes it.
  - **Dome, a half disc:** what is finished and kept: a passed course, a certificate, a published version.
  - What is revealed rises from its baseline; that is a movement, not a fourth shape.
- **Paintings.** Each course keeps its painting (the covers). A painting fills as the employee progresses: the art
  is the progress, which is the one idea of the old design worth keeping as it is.
- **Rules, not boxes.** Structure is drawn with hairlines mixed from the navy and with space. Corners are square with a
  hair of softening (2px).

## 3. Type: three voices, three jobs

| Voice | Arabic | English | Job |
|---|---|---|---|
| Serif, the story | Markazi Text | Newsreader | course and lesson titles, lesson reading text, the certificate name |
| Sans, the action | Rubik | Rubik | controls, questions and options, forms, the Creation Center |
| Mono, the measure | IBM Plex Mono figures with Rubik | IBM Plex Mono | counts, durations, positions, dates, certificate numbers |

All four families are already in the repository under the OFL, so nothing is downloaded and the CSP stays `self`.
Latin words inside Arabic reading text are set in Newsreader, not in the small Latin of Markazi (a composite family).
Western digits everywhere (sign in codes must match the keyboard; D). Arabic is set one step larger and looser than English; no letter spacing on Arabic; reading lines of about 9 to 12
Arabic words or 60 to 70 English characters. A specimen with real lesson text compared four pairings before the choice.
The serif makes reading feel like a page someone set, and the switch to the sans marks the moment the employee acts.

## 4. Layout

- One 12 column grid, 1200px at most, gutters that grow with the screen. Reading column 36rem.
- Wide screens give lessons a margin column for what supports the reading (where you are, the course map), like the
  margin of a well made book; phones fold it into the flow.
- No card grids. Collections are ruled indexes with numbers, titles in the serif and measurements in the mono.
- Every page has one filled action at most, and it names what it does.

## 5. Motion

Two registers (D): functional and fast everywhere, expressive only when a lesson is done, a course is passed and a
version is published. Browser only (A): CSS transitions and keyframes, view transitions between pages, the Web Animations API through
`motion.js`, SVG drawn with CSS. No library: GSAP's licence forbids visual animation builders, Rive and dotLottie need
`wasm-unsafe-eval` and over a megabyte, lottie-web uses eval. Three speeds (120, 200, 320ms) and a 480ms reveal, a
decelerating curve for what arrives. Only transform, opacity and clip-path move. Reading text never moves once it is in
view. Under reduced motion every state is simply there.

| Moment | Motion and meaning |
|---|---|
| Arrival in the academy | the logo appears once per visit by a sweep around its own ring |
| Lesson to lesson | a view transition: the course line stays, the page turns in the reading direction |
| Answer marked | the chosen option is underlined by a drawn stem (right) or outlined in red (wrong); the verdict rises |
| Reveal after an answer | the waiting paragraph rises from its baseline |
| Lesson completed | its mark in the course map fills; the painting gains its part |
| Course passed | the ring closes around the result; the certificate rises on the night stage |

## 6. The employee platform

| Screen | Concept |
|---|---|
| Entry (sign in, sign up, code, recovery) | A two part stage: the paintings on night on one side, one precise form on paper on the other. One field at a time where it can be; errors in words beside the field. |
| Home | Not a grid. First the next step in one sentence with one action and the painting of that course filling. Then the library as an index: number, title in the serif, lessons and minutes in the mono, state in words. Then what is finished, with its certificate. |
| Course | A dossier: the painting and title on a night plate with the one action; what you will be able to do as numbered lines; the contents as a book's contents page by module, with each lesson's state. |
| Lesson | An opening plate (number, module, title, the lesson's first paragraph as its lead in large serif). The reading column with a progress stem on the side where the sentence starts. Each block with its own form (section 7). The last idea set as the lesson's closing. A next plate naming the next lesson. |
| Results | The ring closes around the score when passed; what is left is a numbered list of links to the exact place. |
| Certificate | Presented on the night stage as an object: name in the serif, number in the mono, verification line. PDF, QR and email unchanged in function. |
| Journey, account | Same index language: rows, measures, one action. |
| Errors and empty states | One sentence, one way on, the same type and grid; never a dead end. |

## 7. The lesson as a designed sequence, not a page with a Next button

Lesson personality follows its objective (C, L). Every lesson has an opening that gives a reason to continue, makes the
employee commit to something before it explains, and ends on an idea worth keeping.

| Block | Its form |
|---|---|
| Lead (first paragraph) | Large serif under the title, the hook |
| Text | Serif reading text in short lines |
| Practice question | A decision point: the situation set apart as a document or message, the prompt in the sans, options as full width rows; the verdict and why stand inside the chosen option |
| Reveal (new) | A paragraph that waits until the practice question before it is answered: predict, then see what happened (L) |
| Notice | A ruled rule card: the one thing that must not be missed |
| Details | Questions the employee opens, set as an index of prompts |
| Steps | A procedure joined by a stem, with practice of the order |
| Checklist | A check done at the real desk, each tick filling the stem |
| Scenario | A branching situation played on the page, its ending named |
| Sources | Folded at the end, set as a reference list in the mono and sans |
| Closing (last notice or paragraph) | Set apart as what to keep |

Designed experiences (the layers kept outside versions) are reviewed one by one in `experiences-review.md`; a layer
stays only if it adds meaning the new forms do not already carry, and appears once per lesson at most.

## 8. The Creation Center

| Area | Concept |
|---|---|
| Home | One line to begin a course, then the author's courses as a ruled index: title, state in words, version, last edit, what is left. |
| Five steps | The course, Lessons, Completion and passing, Review and preview, Publish and share. A numbered rail (01 to 05), never locked, a returning author lands on what is left. Only a name and a goal are required; everything else has a working default and is folded. |
| Lesson editing | The sheet looks like the lesson: same serif, same sizes, so writing is already seeing. One add control and a typed shortcut; each block can change into another; checks at the field at two levels, stops publishing or worth a look. |
| Experiences | Chosen from designed forms, built by filling slots, never laid out; previewed in the real lesson. |
| Preview | The real employee pages, phone or computer, Arabic or English, one action from every step. |
| Publish | What changes for employees, then a button that names the action; publishing still needs the publish permission. |

## 9. Accessibility built in

Contrast from the tokens (text 4.5 to 1, controls 3 to 1), a 2px navy focus outline with a gap on every control, 44px
targets on touch, landmarks and headings in order, every state in words as well as colour, reduced motion honoured,
Arabic and English each tested with a screen reader pass in the browser tests.

## 10. What this direction refuses

Card grids, gradients, glass, big radii, decorative shadows, floating shapes, icons that repeat a word, slogans,
mirrored layouts, animation that does not report a change, any new outside service, anything AI in the product, video.

## 11. Decisions added after the independent plan review

| Item | Decision | Reason |
|---|---|---|
| Painted cue | kept, restyled as a navy underline that fills from where its sentence starts | owner decision D8; it shows the words that decide a question |
| Welcome page, portraits, presence counts | kept in behaviour, restyled; portraits stay behind consent; presence keeps its thresholds | owner decisions D2, D4, D5 |
| Required, optional, due, late, assignment note, personal course | kept on the home page as index rows and the next step | the employee's obligations come first |
| Retake states on the result page | kept: waiting, can retry, no more tries | `learning.py` rules unchanged |
| Scenes layer (`ACADEMY_SCENES`, scenes.css, scenes.js) | retired; its answer motion lives in learn.css | one system; it styled lessons in the old look |
| Situation path, explorer, rule layer | retired in code; rows untouched | `experiences-review.md` |
| Night stage | text and actions on it are light; focus outline light; the logo never on night; paintings keep their own ground | contrast and the logo rule |
| Expressive motion | three moments only: a lesson done, a course passed, a version published; the ring may animate `stroke-dashoffset` | research D and A; everything else is functional |
| Arrival sweep of the logo | clockwise in both languages, once per visit | circular motion is never mirrored |
| Certificate PDF | unchanged fonts and layout; the page around it is redesigned | names typed by employees need full glyph coverage; validity, QR and email unchanged |
| Emails | unchanged in this release | redesigned and deliverability tested on 23 December; listed in the report |
| Mixed directions | the interface language sets the page; the course language sets the lesson; tested in all four pairs | app audit 7.2 |
| iOS Safari | not tested (no WebKit installed); every feature degrades without the newest CSS | stated in the report |
| Hidden management pages, reporting viewer role | out of scope, listed in the report | app audit F3, A3, A4 |

## 12. Decisions from the independent visual gate (`review-visual-gate.md`)

| Finding | Decision |
|---|---|
| C2 without punctuation a sentence end and a wrap look the same | every sentence is its own unit: lesson paragraphs, situations, course goals and summaries hang (1.1em hanging indent) with a breath between sentences, the way verse is set |
| H1 Arabic loses the voice system | Arabic words never in the mono face (its wide spaces split Arabic phrases); Arabic measures use Rubik with equal width figures; Markazi Text at medium for Arabic titles so it reads as a serif |
| H2 Arabic text in an English page set in Rubik | the Arabic reading voice is declared for every Arabic element, so an Arabic course in an English interface and the editor writing Arabic keep Markazi Text |
| H3 course name clipped with a fade | the course name may take a second line; nothing is clipped |
| H4 the Creation Center a second system | white page, serif step titles, the red stem for the current place, the course card on the night stage as on the course page |
| H6 the journey opens with tiles | its figures are one quiet line of measures |
| H7 identical links on the results page | each link names its question; the contents fold away |
| H8 phone wraps | the sign in word never wraps; the Creation Center bar keeps its places on one scrolling row |
| H9 a pass mark reads as progress | the course plate says Pass mark before the number |
| H10 the account chevron mirrored | it points down in both languages |
| H11 the first step squeezed | name and goal take the whole width below wide screens, the card follows |
| C1 the evidence lacked states | the states are covered by the browser suites (answers, reveals, retakes, passed results with the ring, certificates, codes, errors) and are listed in the report; the designed 404 is shown by the entry frame (the replica runs with DEBUG on) |
