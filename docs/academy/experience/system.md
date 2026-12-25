# Designed experiences: the system (25 December 2026)

A lesson can show its own content through a designed interaction, built by an author in the Creation Center and
published by whoever may publish courses. Nothing here changes what a lesson says, asks or records: scoring,
attempts, retakes, completion, versions, history, certificates and their emails stay exactly as they were.
Research and earlier decisions: `docs/academy/experience-research.md`, `docs/academy/experience/verification-lab.md`.
Which lesson carries what, and why: `docs/academy/experience/lessons.md`.

## The data contract

One `LessonExperience` row per lesson (`apps/courses/models.py`), keyed by the draft lesson's key, which every version
published from that draft keeps. It lives outside course versions on purpose: a published version never changes, and
an experience can be improved without republishing the course.

| Field | Meaning |
| --- | --- |
| `config` | What employees see: `{"parts": [...]}` |
| `draft` | What the author is building: same shape |
| `published_at`, `published_by` | Who published the current `config`, and when |
| `active` | Off switch for an experience without deleting it |
| `kind` | `designed` (the first experience was `channels`; migration 0016 converted it) |

A part is one of a registry of types (`apps/courses/experiences.py`). Each points at the lesson's own blocks by key:

| Type | Data | What the employee gets |
| --- | --- | --- |
| `decisions` | `blocks`: two or more question keys, in order | A path of decisions: a node per situation under the lesson title, "Situation n of N" on each, a way on after each decision, and a closing summary of what was decided (right, to rethink, not decided yet), each line leading back |
| `explorer` | `block`: a details key with two items or more | The items as a set of titles and one reading panel, with how many were read; without script the native details stay |
| `channel` | `block`: a question in a situation; `routes`: each option to `known`, `same` or `act`; `real`: the real party per language | The channel map: the message arrives through its channel, the chosen option is drawn as its route, told with that option's own feedback |
| `compare` | `blocks`: two notice keys; `real` | Both ways of checking explored on the map, in the notices' own words |
| `rule` | `block`: a notice key; `real` | The notice that settles the map |
| `card` | `block`: this lesson's notice; `earlier`: notice keys from earlier lessons, in order | One card for the course: the rules of the earlier lessons (each the last paragraph of its notice, in the same version and the reader's language), and this lesson's notice joining them, marked new |
| `rewrite` | `block`: a single answer question with a situation; `line`: the situation line that is the draft | Once the right wording is chosen, the draft line is shown struck and the chosen wording in its place |

A card reaches other lessons, so its checks and its words use every block of the same version (or, in the Creation
Center, of the draft): `experiences.course_blocks`. A draft line must exist in every language the situation is
written in. At most 12 parts, one path of decisions per lesson. `real` names the party in the lesson's own words, in every
language the course is offered in, without punctuation or symbols.

## Validation

`experiences.problems(parts, lesson, languages)` returns codes, each tagged with its part, and the same check runs in
three places:

1. In the Creation Center, on every save: the author reads the problems in words under the part (`e_problem_*`).
2. On publishing: `experience.publish` refuses while any problem remains (409 `experience_problems`).
3. On every page an employee opens, against the lesson as published: a part that no longer fits (a later version
   changed the lesson) is left out on its own, and the rest still shows. Nothing broken is ever shown.

`experience.save` also cleans what it stores: unknown types and fields are dropped, keys must look like keys, routes
must be one of the three, and the real party's words are kept only for the course's languages, with spaces tidied.

## Authoring in the Creation Center

Under each lesson's blocks, a "Lesson experience" panel (`static/studio/js/designer.js`):

- The types the lesson can carry are offered from its blocks (`experiences.offered`). A lesson with one question and
  no situation is offered nothing, and says so.
- Adding a part fills it sensibly (every question for a path, the first details, the first situation). Each part is
  configured with plain controls: checkboxes for the situations on the path, menus for the block, a menu per option
  for its route (labelled with the option's own words), and a field for the real party in the language being written.
- Parts move up and down, are duplicated (a path cannot be duplicated) and removed. The keyboard stays where the
  author was, or goes where the action leads.
- Switching the writing language (the Studio's own switch) shows the real party for that language; choices made in
  one language hold in every language, and blocks not yet translated are named in the first language.
- Problems show under the part, in words. The state reads: no experience published, the draft has changes, published
  and seen by employees, or published and shown once the lesson is published.
- The preview (the Studio's own preview of the lesson) shows the draft exactly as the employee will see it.
- Publishing needs the same permission as publishing a course (`courses.publish_course`); an editor who may not
  publish is told so. "Discard the draft" goes back to what is published. Each publication is written to the audit log
  (`experience.published`).

Operations (`apps/courses/services.py`, through the same `services.apply` as every Studio change):
`experience.save`, `experience.publish`, `experience.discard`. The Studio state carries `experiences` per lesson:
draft, published, changed, offered, problems, live, published_at, and the first-language names of its blocks.
The editor uses `quietly()` (`static/studio/js/store.js`), which redraws only the panel, so typing is never interrupted.

## Authoring coverage: what the Creation Center maintains without a developer

| Experience | Where it is authored | What the author controls | Evidence |
| --- | --- | --- | --- |
| Path of decisions | Lesson experience panel | Which situations, their order follows the lesson | `e2e/test_experience.py` (author builds, previews, publishes, discards) |
| Details explorer | Lesson experience panel | Which details block | same |
| Channel map, compare, rule | Lesson experience panel | The situation, the route of every option, the real party in every language, the two notices, the closing notice | same, and `e2e/test_channels.py` (built through the same operations) |
| Card that grows lesson by lesson | Lesson experience panel | This lesson's notice, which earlier lessons' rules it gathers | `e2e/test_card_and_draft.py` |
| Draft improves | Lesson experience panel | The question, the line of the situation that is the draft | same |
| Branching scenario | Lesson blocks (a content block, published with the course version) | Scenes, choices, what each choice leads to, consequences, endings, publishing checks | `e2e/test_motion.py`, `tests/test_scenario.py` |
| Procedure practice | Steps block | On or off for each steps block | `tests/test_practice.py`, `e2e/test_motion.py` |

Drawings (the channel map's geometry, the card's stem) are the platform's, like a font. Everything a lesson shows in
them is configured in the Creation Center.

## Design language

The shapes of the EVES ARTS mark do the work in every experience, so the courses share one identity:
- **The stem** carries order and progress: the lesson bar, the path of decisions, the card's rules, the draft's edge.
- **The ring** marks focus: the current decision, the rule that has just joined the card.
- **Navy** is a decision that came out right, or what the employee chose.
- **Red** is something to rethink, or a struck draft.

Lines are continuous, with no dots or dashes.

Each course has its own signature, taken from its design, so they never look like four copies:
- Security Awareness: the card and the channel map.
- Marketing Basics: the draft that improves.
- Work Devices: practice on its steps and its checklists for the real place.
- AI at Work: the worked example explored before it fades.

Motion follows `docs/academy/visual/learning-motion.md`. It is used only where something joins, arrives, is chosen or
is corrected. It animates transform, opacity and clip-path only. Nothing moves with reduced motion or when less
motion is asked for.

## Rendering for employees

`learn_views.lesson` and the Studio preview put `{"parts", "words"}` into the page (`json_script`, allowed by the
Content Security Policy). One module entry, `static/studio/js/experience.js`, loads only the modules the lesson
uses: `decisions.js`, `explorer.js`, `channels.js`, `card.js`, `rewrite.js`. Styles: `static/studio/experience.css`, `static/studio/channels.css`.
Every part reads the lesson's own markup as it is: the question forms, their results, the details. No part stores
anything or talks to the server; the lesson's own activities answer and count as always.

## Accessibility, motion and screens

- Every control is a real button, link, checkbox or menu with a name. The path is a `nav` with each node's state in
  its name ("Situation 2 of 4 To rethink"), the current one marked `aria-current="step"`. The explorer panel is a
  polite live region. The map's drawing is hidden from screen readers; its words are the lesson's own.
- Focus moves with intent: the way on and the summary lines move focus to the situation they lead to.
- Motion follows `docs/academy/visual/learning-motion.md`: transform, opacity and clip-path only; nothing moves with
  reduced motion or when the learner asks for less.
- Phones: the path wraps (the stem between nodes shows only where it cannot wrap), the explorer stacks, summary lines
  fold. Checked at 320 and 390 wide with no sideways scroll. Forced colours keep every state visible.

## Version compatibility

Experiences are keyed by the draft lesson, so a new version of a course keeps its lessons' experiences. Each page
checks every part against the version the employee is reading. A version that changed a lesson drops only the parts
that no longer fit; the Creation Center names what to fix. Lessons of superseded versions keep their presentation.

## Scoring, progress and assessment

Deliberately untouched. The path reads results from the page and never adds a question, a mark or a requirement. The
explorer does not make reading the details required. Assessments keep their rules; the path only shows what the
assessment page already shows after each answer.

## Tests

- Unit: `tests/test_experiences.py` (the registry, every problem code, rendering in both languages, the Studio
  operations including permissions and other courses, the learner page and preview, migrations 0015 to 0017).
- Browser (Edge and Chrome): `e2e/test_experience.py` (an employee through the path and explorer in Arabic and
  English, a phone with less motion, an author building, previewing, publishing and discarding without code),
  `e2e/test_channels.py` (the map, now built through the Studio operations). Every page is scanned with axe.

## Release check: the four courses as employees take them (25 December 2026)

The published versions of the four courses and their experience configurations were exported read only from
production, with no employee record, and replayed on a throwaway database with this release (migration 0018 applied).
A synthetic employee went through every lesson in order, in Microsoft Edge 159 and in Google Chrome 158. The check
script depends on that export and is not kept in the repository.

| | Edge | Chrome |
| --- | --- | --- |
| Lessons opened, in order | 32 | 32 |
| Questions answered, checklists ticked | 96, 4 | 96, 4 |
| Parts found where configured | 28 paths, 3 explorers, 7 cards, 10 channel map parts, 3 drafts | same |
| Courses completed and passed, certificates valid, certificate emails queued | 4, 4, 4, 4 | 4, 4, 4, 4 |
| First and last lesson of each course: axe, and a phone 390 wide with no sideways scroll | clean | clean |

Performance of the richest lessons, measured while scrolling for 2.5 seconds (Security 3 with a path, two maps and the
card; Security 7 with the complete card; Marketing 2 with a path and the draft; AI 1 with the explorer and a path):
- The median frame was 16.7 ms on every lesson in both browsers, so 60 frames a second.
- Layout shift was at most 0.019.
- The only long task was the first page of a session in Edge, 67 to 70 ms while its scripts load.
- Single frames of up to 200 ms appeared at random between runs with no long task behind them. The same pages measured
  17 ms in other runs. That is the PC's load (8 GB, three browsers and a server), not the page.

## Adding a part type

1. Its data and checks in `experiences.part_problems`, its menu condition in `experiences.offered`, its cleaning in
   `services._clean_parts`.
2. Its module in `static/studio/js/` with `export function mount(part, words)`, named in `experience.js`.
3. Its controls in `designer.js` (`fresh` and `partView`), its words (`x_*` for employees, `e_*` for authors).
4. Tests in both suites. Text that employees see has no punctuation, symbols or tashkeel.
