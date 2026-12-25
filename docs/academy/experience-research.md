# Reimagining the learning experience: research decision report (25 December 2026)

Written for the owner's master directive of 25 December 2026. It decides what the academy builds, in what order, and
what it does not build. Sources marked **checked** were opened or confirmed through a search on 25 December 2026;
sources marked **cited** are standard published references named exactly, not re-opened today. Nothing here is a
marketing claim offered as evidence.

## 1. What the evidence says, and what kind of outcome it is about

The directive asks to separate engagement, immediate comprehension, retention, practical performance and transfer.
They are kept apart below.

| Approach | Finding | Outcome it concerns | Source |
|---|---|---|---|
| ICAP (passive, active, constructive, interactive) | Interactive > constructive > active > passive engagement predicts learning, defined by what the learner overtly does. Contested: a 2023 critique argues overt behaviour is not a reliable sign of cognitive engagement. | Comprehension and transfer | Chi and Wylie 2014, *Educational Psychologist* 49(4) 219-243 (checked); critique in *npj Science of Learning* 2023 (checked) |
| Practice testing (retrieval) | Practice tests beat restudy across 272 effect sizes; a later review reports g of about 0.70 (not confirmed against the paper itself) | Retention, some transfer | Adesope, Trevisan and Sundararajan 2017, *Review of Educational Research* 87(3) 659-701 (checked) |
| Spacing | The gap that gives the best retention grows with how long it must be retained (839 assessments) | Retention | Cepeda, Pashler, Vul, Wixted and Rohrer 2006, *Psychological Bulletin* 132(3) 354-380 (checked) |
| Feedback | Medium overall effect (d 0.48), very heterogeneous; feedback that carries information helps most; more on cognitive and motor outcomes than on motivation | Comprehension, performance | Wisniewski, Zierer and Hattie 2020, *Frontiers in Psychology* 10:3087 (checked) |
| Simulation based learning | Large effect on complex skills (g 0.85, 145 studies); scaffolding and technology use help | Practical performance | Chernikova and others 2020, *Review of Educational Research* 90(4) 499-541 (checked) |
| Multimedia principles | Coherence, signalling, segmenting, pre training, worked examples; extraneous material lowers learning | Comprehension, retention | Mayer, *Multimedia Learning*, 3rd ed. 2021 (cited); Sundararajan and Adesope 2020 on seductive details (cited in `visual/README.md`) |
| Animation | Helps mainly when the content is change itself (g 0.34 to 0.65), not otherwise | Comprehension | Berney and Bétrancourt 2016; Ploetzner and others 2021 (cited in `visual/README.md`) |
| Cognitive load | Element interactivity sets load; segmenting and worked examples lower it; novices and experts differ (expertise reversal) | Comprehension | Sweller, van Merriënboer and Paas 2019, *Educational Psychology Review* (cited) |
| Scenario and decision based learning | Practising decisions in realistic situations with consequence feedback builds judgment; evidence is strongest when the scenario is close to the real task | Performance, transfer | Clark, *Scenario-based e-Learning* 2013 (cited); the simulation meta-analysis above |
| Problem based learning | Mixed for knowledge, positive for skills | Skills | Dochy and others 2003, *Learning and Instruction* (cited) |
| Experiential learning | A useful design cycle (experience, reflection, concept, trial); weak as a predictive theory | Design guidance only | Kolb 1984 (cited) |
| Microlearning | Helps access and spacing; no evidence that short units by themselves improve learning | Engagement, retention when spaced | No strong meta-analysis found; treated as a delivery choice |
| Universal Design for Learning | Version 3.0 released July 2024: engagement, representation, action and expression, with attention to belonging and executive function | Access | CAST UDL Guidelines 3.0, 30 July 2024 (checked) |

**What follows for the academy:** the courses are already built on decisions in situations, retrieval, near mark
spaced retakes and feedback per option, which is where the evidence is strongest. The gap is in the experience: the
learner did these things on a still page, with no sense of a scene, of progress through it, or of practising a
procedure rather than reading it. Engagement for its own sake is not the goal: every move below names the outcome it
serves.

## 2. Contemporary experiences, and what they teach

| Reference | What it does | What can be taken | What must not be copied |
|---|---|---|---|
| linear.app (inspected in this project, `16-signature-motion.md`) | Ordered reveals, view transitions, 63 reduced motion rules | Restraint, a reduced motion answer for every move | The product's look |
| apple.com product stories (inspected, same file) | Story told by the reader's own scroll, sticky sections, CSS scroll timelines | Scroll as the clock of a scene | Long scroll spectacles that hide content until scrolled |
| stripe.com (inspected, same file) | A brand material in WebGL | A material that belongs to the brand | Its lack of a reduced motion answer; WebGL cost |
| Explorable explanations and interactive articles (Hohman, Conlen, Heer and Chau 2020, *Distill*, cited in `visual/README.md`) | The reader manipulates the model to understand it | Let the learner act on the idea (arrange, decide, compare) | Free form exploration without a learning goal |
| Scrollytelling studies (cited in `visual/README.md`) | Higher engagement, comprehension mostly equal to text | Use scroll for position and order | Treat engagement as learning |

## 3. Authoring platforms

| Platform | Model | Strength | Weakness for this academy |
|---|---|---|---|
| H5P | Content types (Branching Scenario, Interactive Video, Drag and Drop, Course Presentation); core MIT licensed, self hosting through Drupal, WordPress or Moodle (checked) | Branching as a tree of nodes, each node a content type; reuse | Sources disagree on whether content types come with self hosting; it would add a PHP stack beside Django; its editor is a generic form, not the academy's |
| Articulate Storyline 360 | Slides with layers, states, triggers and variables; conditional triggers (checked) | Almost anything can be built | Power through programming concepts (triggers, variables): the opposite of what a non technical author needs; commercial |
| Genially | Interactive canvases, hotspots, templates (cited) | Fast visual interactivity | Decoration over learning structure; hosted |
| LearnWorlds | Interactive video, course player (cited) | Video interaction | Video is excluded here (owner's rule) |

**Lesson taken:** the strongest model for non technical authors is a small number of **experience types with
constrained, validated structures** (a branching tree, a sequence to arrange), edited through forms shaped like the
experience, never triggers or variables. That is what H5P content types are, without its stack.

## 4. Techniques: decisions

| Technique | Learning problem | Evidence | Benefit | Course types | Cost and risk | Decision |
|---|---|---|---|---|---|---|
| Motion language of the lesson | A still page gives no sense of scene or progress | Signalling, segmenting; animation only for change | Orientation, attention on the decision | All | Native CSS and WAAPI, no dependency | **Adopted, live** (`visual/learning-motion.md`) |
| Practising a procedure: arrange the steps | Steps are read, never retrieved | Practice testing, generation | Retention of procedures | Every lesson with numbered steps (security, devices, marketing) | Player only, from the existing steps, no new wording | **Adopted** (below) |
| Branching scenario | Judgment needs consequences that follow a decision | Scenario and simulation based learning | Performance, transfer | Security incidents, device care, customer facing decisions | A new experience type with an editor; content must come from approved sources | **Adopted and built** (below); it reaches the four courses when an author writes scenarios from approved sources |
| Decision scene for existing questions | The situation was plain text | Signalling, prediction before feedback | Comprehension of the deciding cues | All four courses | Presentation only | **Adopted, live** |
| Interactive visual explanation (explorable diagram) | Relations and processes are hard in text | Animation for change, explorable explanations | Comprehension | Device internals, data flows | Each diagram is authored art | **Deferred**: needs an illustration system and real material |
| Simulation of a tool or workflow | Practising without touching real systems | Simulation meta-analysis | Performance | Device procedures, phishing triage | Expensive per simulation; risk of faking company systems | **Deferred**; the branching type covers decision simulations first |
| Interactive video | | | | | Video is excluded by the owner's rule (site served from a PC over a small upload link) | **Rejected** |
| Audio narration | Optional for reading difficulties | Modality principle (cited) | Access | All | Recording and hosting cost, the same upload limit | **Deferred** |
| 3D, WebGL, WebGPU | | No learning job found in these courses | | | Phone cost, battery, upload limit | **Rejected for now** |
| Conversational AI tutor or feedback | | | | | The project's rule: no AI features inside the product; risk of invented policy | **Rejected by rule** |
| Gamification (points, badges, leaderboards) | | Seductive details, extrinsic motivation | | | Distracts; leaderboards expose people | **Rejected** (D7) |

## 5. Technology

| Technology | Status checked | Licence | Weight | Decision |
|---|---|---|---|---|
| CSS scroll driven animations | Baseline across engines since Firefox 159 (27 October 2026), Safari 26, Chromium 115 (checked) | Platform | 0 KB | **Used**, guarded by `@supports` |
| View transitions, Web Animations API, SVG | In use | Platform | 0 KB | **Used** |
| GSAP | Free since 30 April 2025 under Webflow's "No Charge" licence, which forbids use in visual no code animation tools that compete with Webflow (checked) | Restricted | about 70 KB and plugins | **Rejected**: an authoring centre that builds visual animations is the use its licence restricts, and the platform already does what is needed |
| Rive | Runtimes MIT; the web runtime's WASM about 261 KB brotli (checked) | MIT | about 261 KB | **Deferred**: worth it only with authored animated illustrations |
| Lottie (dotLottie) | Player MIT; WASM engine about 500 KB compressed, fetched from a CDN by default (checked) | MIT | about 500 KB | **Rejected**: pre rendered, heavy, CDN by default |
| Motion (motion.dev) | Small, MIT (cited) | MIT | small | **Not needed**: WAAPI covers it |
| Three.js, WebGL, WebGPU | Mature (cited) | MIT | hundreds of KB | **Rejected for now** |
| Canvas 2D | Platform | Platform | 0 KB | **Not used**: a canvas has no text a screen reader can read and no logical direction for Arabic; SVG and HTML carry both |
| H5P | MIT core, PHP hosts (checked) | MIT | separate stack | **Rejected as a dependency**; its content type model is adopted |

The content security policy (`style-src 'self'`, no inline script) stays: experiences are data rendered by trusted
code, never author code.

## 6. Architecture of the experience engine

- **An experience is a block** of the existing structure (Academy, course, module, lesson, activity), so versioning,
  publishing, progress and certificates stay as they are. A new kind declares in `apps/courses/blocks.py`: its default
  data, its validation (a closed schema, no HTML from authors beyond the existing rich text), whether it is an activity
  (stored answers, can be required) or content, and its text for review and the lint.
- **Rendering adapters:** a learner template and, where needed, a small module in `static/studio/js/` that reads the
  validated data, never executes it.
- **Marking stays on the server** for activities: the page never knows the right path beforehand, as for questions.
- **Authoring:** each kind gets an editor shaped like the experience (a tree of situations for a scenario), with the
  Studio's existing preview, review checks and publishing.
- **Events:** the existing answer store already records each decision with its time. A scoped extension (an
  `experienced` record per learner and block: started, path taken, finished) is the next step if the owner wants
  learning analytics; nothing beyond the activity itself is collected, in line with the privacy decisions (D4).

## 7. Order of work

1. The motion language of the lesson: **done and live** (25 December 2026, `3ea1eaf`).
2. Practising a procedure, from every numbered steps block: **done and live** (`6d4212b`).
3. The branching scenario experience type with its editor: **built** (25 December 2026). In the Studio it is
   "Branching scenario" in the content group: scenes in order, each either asking for a decision (choices, what follows
   from each, the scene it leads to) or ending well or badly; the review lists an empty scene, a decision with fewer
   than two complete choices, a choice leading nowhere, a scene nobody reaches and no reachable good outcome. On the
   lesson page the learner plays it one scene at a time, sees what follows each decision, reaches an outcome, sees the
   path taken and can try another; without script every scene, choice and consequence is listed. Practice only, like
   the procedure: nothing stored, nothing counted, so assessment and certificates are untouched. Program files can
   write one with `scenario(scene(...), ...)` in `build.py`. It reaches the four courses only when an author writes
   scenarios from approved sources and the owner publishes new versions.
4. Promoting the scenario to a scored activity (marked on the server, stored, counted for completion where the author
   requires it) is a separate step with its own decision, because it touches assessment.
5. Learning events, explorable diagrams and audio: after the above, each with its own decision.
