# The motion language of the lesson (25 December 2026)

The owner opened the four courses as an employee and found the lesson itself still: a motion system existed, and a
few elements moved, but taking a lesson felt like reading a page with some effects around it. This is the language
that answers it. It governs the lesson only (`templates/courses/learner/lesson.html` and its blocks). Content, the
structure of the courses, the rules of progress, the scored questions and the certificates are unchanged.

## What the employee saw before (local throwaway copy, the four courses, Edge 159)

| Question | Before |
|---|---|
| What is seen on entering a lesson | A title, then the first situation as plain lines, a list of options and a small white button. It read as a form. |
| How the experience starts and moves from scene to scene | It does not: one long column, blocks separated by thin rules, all of it already there. The page turn between lessons was the only move. |
| Motion that serves understanding | After an answer: the right choice painted, the explanation rising. Nothing else. No scroll linked move at all (0 in every lesson measured). |
| A sense of progress, or only pressing Next | Only "lesson 2 of 9" and the course line, which did not change while working. |
| Does the interface answer the learner | Only after an answer, and quietly: a grey line of feedback, a red frame. |
| Moments that break the monotony | None. Every lesson looked the same from top to bottom. |
| Motion matched to the material, or decoration | What there was matched it, but the critique of 24 December had removed most of it (the reading line, the title, the stagger), leaving the lesson static. |

The courses are made of decisions: 24 to 26 scored or practice questions per course, almost all set in a situation,
then notices, steps, short text, sources, and one scored review lesson. So the language is built around the decision.

## Research scope, and what was taken

| Area | Decision |
|---|---|
| Advanced interaction design | Taken for the decision: the choice, its ring, the button that stands up only when there is something to check. |
| Motion design systems | One system, the existing tokens (`--quick` 120, `--move` 200, `--scene` 320 ms, one curve) and the four shapes of the mark, each with one job. |
| Cinematic and spatial transitions | Kept to what orients: the page turn between lessons (existing), the arrival of a lesson. No camera moves, no depth. |
| Motion storytelling | The arc of a lesson: arrive, each scene comes into view, decide, understand, carry forward. |
| Scroll driven and context aware animation | Taken where the reading itself is the time: scenes rising at the lower edge, the stems of situations and notices, the line of the steps, the lesson bar's rule. Never to hide content until scrolled to: everything is complete at rest. |
| Progressive visual disclosure | Taken as the learner's own pacing: the explanation after the verdict, the words that decide it after the explanation, unfolding details. No timed reveal of reading text. |
| Interactive visual explanations | The lens: when the answer is settled, the words of the situation that decide it are painted and the situation's stem meets them, so the feedback points back into the scene. |
| Meaningful micro interactions | The ring closing on the chosen answer, the wash from the side the sentence starts, the button standing up, the outline of a wrong choice drawn, the ring that leaves the way on once a lesson is done. |
| Responsive and adaptive motion | Shorter distances on a phone, hover only for a fine pointer, every move off with reduced motion (system or account), right to left mirrored. |
| Attention and engagement through motion | Kept for three moments only: arrival, the answer, a lesson done. Nothing moves at the edge while the learner reads; the lesson bar changes only when they act. |

## The language

**Personality:** the hand of a master of a craft (فن الإتقان): deliberate, exact, calm. Nothing bounces, shakes,
loops or shows off. Movement always starts from the learner: arriving, scrolling, choosing, answering.

**Rhythm:** three speeds. A press answers in 120 ms; a state changes in 200; something arrives in 320; only the title
on arrival takes 520. An answer is told in under a second.

**Grammar, from the EVES ARTS mark:**

| Shape | Its one job | Where |
|---|---|---|
| Dome | Reveal: what is new rises from where it belongs | The title on arrival, a scene coming into view, the verdict, the explanation |
| Stem | Order and progress: one continuous line drawn by the learner's own progress | The lesson bar (the lesson's part fills with each answer), the line of the steps, the edge of a situation and of a notice |
| Ring | Focus | The chosen answer, and the way on once a lesson is done |
| Lens | Relation | The answer meeting the scene: the deciding words painted, the situation's stem widening once |

**Choreography:**

| Moment | What happens | Job | Reduced motion |
|---|---|---|---|
| Arrival | The module name rises, the title is revealed from its baseline, then the first scene | Orientation | Simply there |
| The lesson bar | Course, lesson number and the course line stay in sight; the current lesson's part fills with each activity answered | Progress | The same, without the glide |
| A scene comes into view | It rises 16 px (10 on a phone) over its first 140 px of scroll; the stem of a situation or notice is drawn | Rhythm, order | Simply there |
| Steps | The line grows with the reading, each number lands as its step arrives | Order | Simply there |
| Choosing | The ring closes, the row is washed in from the side the sentence starts, the button stands up in navy | Focus, feedback | The same states, at once |
| The answer | The verdict rises; a right choice is painted, a wrong one outlined from where its sentence starts; the deciding words are painted one beat later and the situation's stem meets them; the explanation follows | Feedback, relation | Every state at once |
| A lesson done in this visit | A ring leaves the button to go on, once | Focus | None |
| To the next lesson | The page turns in the direction of reading (existing) | Continuity | No transition |

**Rules:** only `transform`, `opacity` and `clip-path` move (a test reads every keyframe); reading text never moves
once it is in view; nothing loops; content is the same with motion, without it and without script; every move waits
for motion to be welcome, by the system and by the account (a test reads every rule); no view transition is named by
the layer; the owner's visual rules hold (no dots, no repeated short lines, no ornament signs, no ellipsis sign).

**Why the moves the critique removed are different now:** the reading line moved at the edge on every scroll; the
lesson bar's line moves only when the learner answers. The title rise needed a blocking script; it is now CSS from the
first frame. The dimmed options lowered contrast; nothing is dimmed, the chosen one is washed in instead.

## Technology

Native platform only, as before, now used fully:
- CSS scroll driven animations with `view(block 0px)` (the root's 96 px scroll padding would otherwise hold every scene
  back by 96 px: found while measuring) and a named view timeline per step; `scroll(root)` for the bar's rule.
- The Web Animations API through `motion.js` for the answer's sequence; cross document view transitions for the turn.
- `appearance: none` inputs drawn as the ring, with a forced colours fallback.
- Everything guarded: without scroll driven animations the page is simply still and complete.

Considered and not taken: GSAP (free since 2025, but about 70 KB and plugins to do what the platform does here, and the
project has no build step); Motion (motion.dev), the same; Lottie and Rive (pre rendered motion, against generating
movement from the real shapes and states); WebGL and Three.js (no learning purpose needs depth, phone cost, a small
upload link). The content security policy (`style-src 'self'`) refuses style attributes, so per element values are set
through the CSSOM (`style.setProperty`) or in stylesheets; the welcome page's tile order was moved into `welcome.css`
for that reason (its style attributes had been refused, and every tile started at once).

## Verified (local throwaway copy and the browser suites, 25 December 2026)

| Check | Result |
|---|---|
| The four courses, before and after | Scroll linked moves per lesson: 0 before, 11 to 16 after. Running animations after an answer: 2 to 4 before, 9 to 21 after. |
| The answer sequence, sampled | Verdict from 0.5 to fully there in 350 ms; a wrong choice's outline drawn from the start side within 350 ms (mirrored in Arabic); the situation meets its words wherever a cue exists; the lesson's part of the line moves from 0 to a half or a third |
| Steps | The line grows with scrolling (0, then 0.28, then 0.74 of its length) and the numbers land |
| Reduced motion | 0 animations, every block fully visible, every state final at once |
| Keyboard alone | Tab reaches the choices with a visible focus, the arrows choose, Enter checks |
| Phone (390 by 844, touch) | The bar sticks at 63 px, no sideways scroll, the same sequence |
| Performance, scrolling the longest lesson of each course | Median frame 16.7 ms, 95th percentile at most 17.1 ms, no frame over 50 ms, layout shift 0 |
| Console | No error |
| Browser suites | `e2e/test_motion.py` (arrival, steps, the bar, the sequence, the ring, reduced motion) with the rest, in the installed Edge 159 and Chrome 158 |

Not verified here: a real phone, Safari and Firefox (not installed), a screen reader in a person's hands.

## Files

- `static/studio/scenes.css`: the language.
- `static/studio/js/scenes.js`: the answer's sequence.
- `static/studio/js/learner.js`: the lesson's part of the line (`--done`) and the way on (`data-ready`).
- `templates/courses/learner/lesson.html`: the lesson bar.
- `tests/test_scenes.py`, `e2e/test_motion.py`.
