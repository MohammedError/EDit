# Scenes: the visual and motion system of the learning pages

**Since 25 December 2026 the lesson follows `learning-motion.md`, the motion language of the lesson itself.** What
follows is the research and the earlier, smaller scope it grew from.

**Current scope after review:** the moves listed in `validation.md`, under "After the independent critique". The direction and the evidence below still hold. The earlier list of moves in section 2 is kept as the starting point it was.

Branch `visual/motion-system`, started 24 December 2026, under the owner's direction for an advanced visual
experience and motion design. Built on the identity and motion system already in the academy (`static/studio/js/motion.js`
and `docs/design-rationale/`), not beside them. It is switched off unless `ACADEMY_SCENES=true`, so nothing on the live
site changes until it has been validated and is switched on on purpose.

## 1. What the evidence allows

| Finding | Source | Consequence here |
|---|---|---|
| Animation beats static pictures overall only a little (g about 0.23). It helps clearly when the learner must grasp the change itself (g 0.34 simple, 0.65 complex), and not at all otherwise (g about 0.04). | Berney and Bétrancourt 2016, *Computers and Education* 101; Ploetzner and others 2021, *Instructional Science* | Motion only where the content is change, order or relation. Never on reading text for its own sake. |
| The congruence principle: the form of a graphic should match the structure of the idea. The apprehension principle: motion that is too fast or complex is not perceived. Animation suits real-time reorientation. | Tversky, Morrison and Bétrancourt 2002, *IJHCS* 57(4) | Sequence moves in sequence and comparison brings things together. Moving from one lesson to the next keeps the reader oriented (continuity). Short, single moves. |
| Signaling (cues that point to structure or to what matters) helps retention and transfer. Reported pooled effects are g 0.53 and 0.33. | Schneider, Beege, Nebel and Rey 2018, *Educational Research Review* 23. Figures are from secondary summaries and should be checked against the paper. | The focus move (the ring) points to one thing: the answer chosen, or where the reader is. |
| Segmenting into meaningful, paced parts helps and lowers load (56 studies). | Rey and others 2019, *Educational Psychology Review* 31 | Reveal belongs to the learner's action: an unfolding item, an explanation after an answer. No automatic timed reveals of reading text. |
| Interesting but irrelevant additions lower learning (58 studies). | Sundararajan and Adesope 2020, *Educational Psychology Review* 32 | Nothing decorative moves. Every move has a job in the table in section 3. |
| Predicting before seeing the answer changes how the feedback is processed. A related meta-analysis found a moderate specific effect (g 0.54). | Brod 2021, *Psychonomic Bulletin and Review*; "Guessing as a learning intervention" 2024 | The question comes before the explanation (already the course standard). The motion of the feedback lands on the learner's own choice. |
| Motion in the periphery grabs attention reliably, and some kinds of motion distract and irritate. | Bartram, Ware and Calvert 2003, *IJHCS* 58 | Nothing moves at the edge while the learner reads. The reading line moves only with the learner's own scrolling. |
| Interactive articles reduce load and let people read at their own pace. Scrollytelling studies show higher engagement, but comprehension mostly the same as text. | Hohman, Conlen, Heer and Chau 2020, *Distill*; scrollytelling studies 2022 to 2026 (vis.uib.no, arXiv 2603.04367) | Scroll-driven motion is used only to show position and order, never to hide content until it is scrolled to. |
| Motion triggered by interaction can cause vestibular reactions, so it must be possible to switch it off. | W3C, Understanding SC 2.3.3; technique C39 | Every move stops with the system setting and with the account setting (`data-motion="less"`). Content never depends on motion. |
| Productive motion should be quick and expressive motion kept for rare moments. Duration should grow with distance. | IBM Carbon motion guidelines | The academy's three speeds stay: 140, 280 and 520 milliseconds. Only lesson arrival and lesson change use the slowest. |

## 2. The direction

The mark of EVES ARTS is a thick ring with a half dome inside it, standing on a straight stem. The design rationale
already turned it into four shapes (ring, dome, lens and stem). It also gave each course a painting made of them, which
fills as the learner really progresses. Scenes gives each of those shapes one job in motion. The whole academy then
moves in a single language that comes from its own mark, and no move is a borrowed effect.

| Shape | Its one job | Where it acts |
|---|---|---|
| Ring | Focus: point to one thing | The answer the learner chose, drawn when it is right |
| Dome | Reveal: what is new rises from where it comes from, the same inset rise that fills a painting | An explanation after an answer, an item that unfolds, the lesson title on arrival |
| Stem | Order: one continuous line that the reader's own progress draws | Numbered steps, and the reading line of the lesson |
| Lens | Relation: two things meet | Kept for a later comparison treatment, with no prototype yet |

Continuity is the frame around all four. When the learner moves from one lesson to the next, the outline, the course
line and the progress track stay where they are, and only the lesson changes. It comes in from the side the reading goes
to, or from the other side when going back.

Different content gets a different treatment, chosen by what it is:
- **Situation:** the scene of a question, set as a framed moment.
- **Sequence:** steps joined by the stem.
- **Disclosure:** details that unfold.
- **Decision:** the question and its feedback.
- **Position:** the reading line.

Each course keeps its own expression through its own painting, which fills with the learner's real progress.

## 3. Rules for every move

1. A move has exactly one of these jobs: focus, reveal, order, relation, continuity or feedback. If it has none, it is
   removed.
2. Only `transform`, `opacity`, `clip-path` and SVG stroke are animated, so the browser does the work on the compositor.
   A colour change of a single number is the only exception.
3. Text the learner is reading never moves. Moves start from the learner's own action (answer, open, move to a lesson, scroll),
   or happen once when a lesson arrives.
4. Durations are the academy's three tokens. Nothing loops, and nothing takes longer than the painting's 1.6 seconds.
5. With reduced motion (system or account), nothing travels and every state is simply there. The content is the same
   with motion, without motion and without JavaScript.
6. Right to left and left to right are mirrored by logic, not duplicated: one `--reading` value carries the direction.
7. The owner's visual rules hold: no dots, no repeated short lines, no ornament signs. The stem is one continuous line
   that carries the order of the steps.

## 4. Technology choices

- **Native platform only:** CSS scroll-driven animations (`animation-timeline: view()` and `scroll()`), cross-document
  view transitions (`@view-transition`, `pagereveal`), the Web Animations API through `motion.js`, and SVG stroke.
  - Scroll-driven animations are available in all major engines since Firefox 159 (October 2026), Safari 26 and
    Chrome 115.
  - Cross-document view transitions are in Chromium 126 and Safari 18.2. Firefox support is partial.
  - Where a feature is missing, the page is simply still: progressive enhancement, never a broken state.
- **Rejected:**
  - GSAP and Motion One: no build step exists in this project, and every move here is native.
  - Lottie and Rive: the motion is generated from the real shapes and states, not from pre-rendered files, and there
    is no video or heavy media by the owner's rule.
  - WebGL and Three.js: there is no learning purpose that needs depth, it costs on phones, and the site is served from
    a PC on a small upload link.
- **Files:**
  - `static/studio/scenes.css`
  - `static/studio/js/scenes-boot.js`, a small classic script: `pagereveal` must be heard before the first frame.
  - `static/studio/js/scenes.js`, a module.
  - Switched on by `ACADEMY_SCENES` in `config/settings.py` and `apps/core/context_processors.py`.

## 5. Validation and integration

See `validation.md` for what was measured and seen, and for what is still open before the flag is switched on in
production.
