# Scenes: what was validated

24 December 2026. Local server from this branch with `ACADEMY_SCENES=true`, a throwaway SQLite copy holding Security
Awareness and Work Devices as published, and two test learners, one Arabic and one English. Nothing ran against the
live site.

## Measured

| Check | Result |
|---|---|
| Layer loads only with the flag | `tests/test_scenes.py`: off, the page has no Scenes file and no `data-scenes`. On, the boot script sits in the head, before the first frame. |
| Reading line | The track stays at the top (sticky, top 0). Its own segment followed the scroll: 55 percent part way down a lesson. |
| Stem | Bound to a view timeline: 35 percent drawn as the list crossed the screen. Right to left: the line sits under the numbers on the right. Left to right: on the left. |
| Reveal | An unfolded item rises once. After an answer, the lines under the verdict rise one after another. |
| Decision focus | After an answer the chosen option stays at opacity 1 and the others go to 0.6, and come back on "try again". |
| Frame during a turn | A view transition run in the page completed without error. The course line and the track were captured as their own groups, so the turn of tokens.css moves only the lesson. |
| Layout shift on load | 0 with Scenes on (layout-shift entries over 2.5 seconds after load). |
| Long tasks | None during an unfold and an answer. |
| Reduced motion (account setting `data-motion="less"`) | No animation running. The reading segment is simply full, and the stem shows its light line. |
| Phone size (375 px) and desktop | Seen in both languages: a lesson with steps, a question with its situation frame, the Work Devices cover, a lesson and a checklist. |
| Visual rules | `tests/test_visual_rules.py` covers `scenes.css`: no dotted, dashed or radial lines, and no ornament signs. |
| Full test suite | Passed on this branch. |

## Found and fixed on the way

- **A bug in production, independent of Scenes:** a live course painting never stated its progress (`data-progress`).
  - `learner.js` therefore painted from NaN on every lesson page, and the browser rejected the keyframes (console:
    "Invalid keyframe value ... inset(NaN%"). The painting looked right because the server draws it at the true
    progress, but the paint that should move from the last progress to the new one never played.
  - Fixed in `apps/courses/covers.py`, and the static covers were regenerated with `scripts/build_covers.py`. Tested
    in `tests/test_scenes.py`, and no warning appears after the fix.
  - The fix is independent of the flag, and can go out on its own before Scenes is switched on.

## Not yet seen, before switching the flag on in production

- **The cross-document turn with the still frame:**
  - In the app's embedded browser, page-to-page transitions did not run: `pagereveal` came without a transition, the
    same as without Scenes. So the turn itself has to be watched in a regular Chrome or Safari.
  - The same embedded browser logged "Transition was aborted because of invalid state. Page already revealed" on
    navigations, only while it emulated a phone. Scenes does not touch the transition. This must be checked again in a
    regular browser.
- **A real phone and a screen reader (NVDA or VoiceOver):** the design rationale already lists both as not done for
  the whole site.
- **Firefox:** its view timeline support is new (Firefox 159). Where a feature is missing the page stays still by
  design, but it was not opened in Firefox here.

**Seen since (25 December 2026):** the turn and the phone question above were checked in the installed browsers,
driven by Playwright without a window: Microsoft Edge 159.0.4402.78 and Google Chrome 158.0.8127.108 (Playwright's own
Chromium is not installed). With motion welcome the next lesson is revealed through a transition, with less motion it
is not, and on an emulated touch phone the turn runs with no console error, so the aborted transition belonged to the
app's embedded browser (`e2e/test_learner.py`, `e2e/test_compatibility.py`). Firefox, Safari, a real phone and a
screen reader are still not seen.

## After the independent critique (24 December 2026)

A separate reviewer read the whole layer against its own rules and found one blocker and six important problems:
- **The blocker:** naming the frame for the page turn would make the frame move most, because the old page is
  usually scrolled. It was removed.
- **Removed:**
  - the reading line: navy means done, and it moved at the edge while the learner reads;
  - the lesson title rise: decoration, and it added a blocking script;
  - the dimming of the options not chosen: low contrast, and redundant with Paint;
  - the stagger after an answer: now only the explanation moves.
- **Simplified:**
  - The step line is still, with no drawing, and ends at the last number.
  - Unfolding uses the sources' own `cited-open` motion.
  - The situation panel was dropped. The situation is now in the question's `aria-describedby`.
- **Fixed in the existing pages:**
  - Focus moves to the result when the answer button disappears.
  - The painting now states its exact progress, so `learner.js` compares equal values as equal.
- **Tests:** `tests/test_scenes.py` now checks that every animation in `scenes.css`, `journey.css` and `welcome.css`
  waits for motion to be welcome (system and account), and that Scenes names no view transition.
