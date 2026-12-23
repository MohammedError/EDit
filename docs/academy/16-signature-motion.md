# Signature motion: the circle of the EVES ARTS symbol as the source of movement

2026-12-22. A creative pass on motion and interaction. The product, its content and its rules are unchanged. Hosting untouched. Nothing committed or pushed.

## Starting point (what already existed and was kept)

The academy already had a careful motion base:
- one motion system (`static/studio/js/motion.js`): three speeds, two curves, and a reduced-motion switch on the account page;
- cross-document view transitions in which a course's artwork **travels** from a list to the page it opens;
- course artworks built **only from the four shapes inside the EVES ARTS symbol** (ring, dome, lens, stem). They fill honestly as lessons are completed.

This pass did not repeat any of that. It looked for what was missing.

## Research done

- Current platform capability, from official and standards sources: scroll-driven animations (Chrome and Edge since 115, Safari 26, Firefox 159 per web.dev's October 2026 roundup), registered custom properties (`@property`, Baseline since July 2024), and cross-document view transitions (already in use).
- Principle taken: motion that is **tied to something real** (the scroll position, the reading direction, the logo's own geometry, a real answer) instead of to a clock or to decoration.
- Not inspected: award galleries and studio sites by hand in this pass. No external visual work was copied.

## Direction chosen, and why

**The circle at the heart of the symbol is where movement comes from.** The artworks already grow from the symbol's shapes, so the motion should come from the same place. Each movement has one job, and stillness is the default.

## What was built

| Moment | What happens | Why it earns its place | How |
|---|---|---|---|
| **Arrival** (sign-in and the employee home) | Once per visit, the real logo appears through a sweep around the centre of its own symbol, like a pen drawing the ring. Clockwise in English, counter-clockwise in Arabic. | Identity in the first second, from the logo's own geometry. The logo file is untouched: only what is shown of it moves. The form works from the first moment. | A conic-gradient mask driven by a registered `--sweep` angle, 1 s, even curve. `sessionStorage` limits it to once per visit. |
| **Sketch** (the library) | An unstarted course's line drawing draws itself across the picture as its card scrolls into view, from the side the language reads. | The library unfolds like a sketchbook, tied to the reader's own scroll. Only the outlines move: the paint, which reports real progress, never animates for show. | A CSS scroll-driven animation on a named view timeline on the card's frame. The outlines are now one SVG group so a single sweep crosses the whole drawing. Pure CSS, guarded by `@supports`. |
| **Paint** (a right answer) | The chosen answer fills with navy from the side its sentence starts, like the course picture filling | The same metaphor as progress, at the scale of one answer. Wrong answers stay still: no shaking. | A background-size keyframe, linear, 0.52 s. The words turn light exactly at half, so they stay readable. |

## Results, measured in a real browser (Edge, Playwright)

| Check | Result |
|---|---|
| Arrival, normal motion | Present. The sweep is at 128 degrees at 520 ms in English and 194 in Arabic, and ends at 360. The email field is editable throughout. It does not run again on the next page. |
| Arrival, reduced motion | Not started. The logo is shown at once (sweep 360). |
| Sketch, normal motion | The clip goes from fully hidden, to 44 percent when the card is halfway in, to 3 percent near the end, tied to the scroll |
| Sketch, reduced motion | No animation. The drawing is simply there. |
| Paint-in | Running at 200 ms (91 percent wide in English, 90 in Arabic). At the end: full navy with white text. |
| Frame rate while scrolling the library | 60.5 frames per second (390 px phone viewport) |
| Accessibility | Every movement respects the system setting and the academy's own "less motion" choice. Nothing essential waits for an animation. |
| Regression | Backend **548 passed** (the cover files were regenerated with `scripts/build_covers.py`, as the existing test requires). Browser suites studio, refinement and learner **all passed**, with axe scans. |

Frames are saved in `build/motion/` (logo at 300, 560 and 800 ms; library mid-sketch in Arabic and English; a right answer).

## Second round (same direction, extended across the journey)

### Sites inspected in a real browser this round
Motion read from the live pages themselves (`document.getAnimations()` and their style sheets), not from screenshots alone:

| Site | What was observed | Principle taken (not the look) |
|---|---|---|
| linear.app | The headline is split into word spans for an ordered reveal. View transitions are used. **63** reduced-motion rules in its styles. The product itself is the illustration. | Restraint, and every movement has a reduced-motion answer |
| apple.com AirPods Pro | No canvas, 16 videos, CSS scroll timelines, 13 sticky sections | Story told by the reader's own scroll |
| stripe.com | WebGL canvases for the brand wave and a carousel. No reduced-motion rule found in its readable style sheets. | A material that belongs to the brand. Also a warning: spectacle can forget people who ask for less motion. |

### Built
| Moment | What happens | How |
|---|---|---|
| **Turn** (lesson to lesson) | The next lesson arrives from where the sentence ends and the old one leaves toward where it began, like a page turned in that language. "Previous" turns the other way. | Cross-document view transition **types**: the old page reads which link was followed (`rel="next"` or `rel="prev"`, now on the lesson links) and the new page reads it back. 320 ms. |
| **Ring while saving** (studio) | While the studio saves, the symbol's ring draws itself round beside "Saving". With reduced motion it stays still as a quarter ring. | A border circle shown through a conic mask driven by `--sweep`. No radial gradients: the project's own visual rule forbids them, and its test caught the first version. |
| **Sending ring** (broadcast status) | Navy for what the mail server accepted, red for what did not go, and the count inside ("3 of 3"). It draws once on open. The label says the same in words for screen readers. | SVG circles with `pathLength` and `stroke-dasharray` (presentation attributes, so the strict style policy needs no exception) |
| **Focus** (everywhere) | The keyboard outline closes in around the element in 140 ms. The outline is fully visible from the first frame: only its distance moves. | A short `outline-offset` keyframe |

### Measured (Edge, real browser, both languages)
- **Turn:** next carries the type `turn-forward` and previous `turn-back`. With reduced motion there is no transition at all.
- **Saving ring:** animates while saving ("جار الحفظ", "Saving"). Still with reduced motion.
- **Sending ring:** labelled «قبلها خادم البريد 3 من 3» and "Accepted by the mail server 3 of 3". It animates once and is still with reduced motion.
- **Defect caught and fixed:** in Arabic the drawing value was written "100,0" by the page's number formatting, which breaks the SVG. Plain machine numbers are now passed, and a test checks both languages.
- **Regression:** backend **549 passed**. Browser suites studio, refinement and learner **all passed**.

## Not done, and why

- A logo motion inside emails: email clients do not run CSS animation reliably, and a moving logo in an inbox would distract.
- WebGL or WebGPU scenes: nothing in this product needs depth or particles. A 3D layer would add weight and battery cost without meaning.
- Animating progress paint on scroll: it would turn an honest indicator into decoration.

## Worth exploring next

- A finishing moment on the course result page that joins the painting's last piece to the certificate preview, using the existing traveling artwork.
- In the studio, the review page could show the cover painting itself as checks are resolved.
