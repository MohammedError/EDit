# Creative refoundation: final report

Directive: "The final creative refoundation", its "Execution excellence protocol" and the HTB Academy reference
(25 December 2026). This file is the durable copy of the handover; the owner also receives it in Arabic.

## 1. Research

| Study | File | What it decided |
|---|---|---|
| World class design references (27, eight groups) | `research/design-references.md` | the instrument and the page: rules not cards, a story voice, an action voice and a measure voice, the ring, stem and dome given jobs |
| Learning science and editorial craft | `research/learning-and-editorial.md` | eight lesson personalities, predict then reveal, option specific feedback, cutting what does not serve, writing in lines |
| Authoring tools and motion technology | `research/authoring-and-motion.md` | the five steps refined, the sheet that looks like the lesson; motion with the browser alone (GSAP licence, Rive and dotLottie CSP and weight ruled out) |
| Application audit | `research/app-audit.md` | 30 live screens, two visual systems, legacy and duplication |
| Content audit of the four courses | `research/content-audit.md` | ten ranked editorial problems, what to keep, the constraints |
| HTB Academy | `research/htb-academy.md` | public pages and official help only, no account; what was taken and what was refused |

## 2. Creative direction and design system

`creative-direction.md` (with the corrections made during the work, section 11 and 12) and `tokens.css`. White ground,
Rubik for actions, Markazi Text and Newsreader for the story, IBM Plex Mono for measures in English, a night stage for
occasions, hairline rules, square corners, motion in two registers. Every token pair passes its contrast threshold
(`docs/design-rationale/`).

## 3. Employee platform

Bar, home (next step on the night stage, library as an index, what is finished), course dossier, lesson player
(opening plate, lead, decision points, reveal, scenario, card, closing, next lesson plate, course map), results with the
ring of completion, certificate check, journey, account, entry pages, welcome, errors. Every sentence is its own unit.

## 4. Creation Center and the five steps

The course, Lessons, Completion and passing, Review and preview, Publish and share: a numbered rail, never locked;
only a name and a goal required; the pass mark preset to 75; the writing area in the reading serif; the reveal option
after a practice question; experiences for the kept types; publish unchanged under `courses.publish_course`.

## 5. Courses

`lessons.md` holds each lesson's presentation. All four courses rewritten as v3, blind reviewed, revised, claims
checked; scored items identical to v2 by script. Loaded into the live database as drafts on 26 December at the owner's
request, with their experiences (the card, five channel maps carried from v2, the improving draft); not published. The
owner confirms the six checks and publishes each course.

## 6. Interaction and motion

Functional motion everywhere (answers, reveals, the way on), expressive only for a lesson done, a course passed and a
version published; reading text never moves; reduced motion stops everything in one place.

## 7. Removed or replaced

Situation path, explorer and rule layers (retired in code, rows kept), scenes layer, `learner.css`, `journey.css`,
`decisions.js`, `explorer.js`, `scenes.js`, the pill language switch, pill badges, the dotted stepper.

## 8. Verification (classes: production, production equivalent, local, automated, not verified)

| Claim | Class | Evidence |
|---|---|---|
| Released and running | production | MohammedError/EDit#44 as `11828de`, then the final pass MohammedError/EDit#46 as `c24b33f` (`academy.ps1 deploy before-final-pass`); web and worker healthy |
| Every application file equals the merged code | production | 439 files hashed in the container against `git show c24b33f` |
| No record changed | production | users 6, employees 4, enrolments 6, attempts 12, records 9, visits 19, certificates 1, versions 16, portraits 0, identical before and after; the 30 experience rows identical by fingerprint |
| Every page renders | production | 93 pages in a rolled back transaction (every lesson of the four courses in Arabic and English, home, journey, account, results, Creation Center, public pages), no problem; the one existing certificate verifies on its public page |
| Public addresses and static files | production | public pages 200; the employee platform, the Creation Center and the course pages redirect to sign in with the return path; hashed stylesheets and the Arabic reading font served |
| Authenticated journeys (sign in, learning, answering, passing, certificate, five steps, publishing) | production equivalent and automated | browser suites in Edge 159 and Chrome 158 (45 each, again after the final pass); all four v3 courses completed on the replica in Arabic on desktop and English on a phone |
| The four rewritten courses | production | loaded as drafts after a backup; drafts equal their last versions first; no lesson shared with the published versions; only the owner's six checks outstanding; not published |
| Experiences mount | production and production equivalent | 68 draft previews in production delivered all 34 parts; on the replica 64 pages, 34 parts, no console error |
| Reveal | production equivalent | answered and announced in 21 v3 lessons |
| Human usability with real authors and employees | not verified | no participants were available |
| iOS Safari, Firefox | not verified | WebKit and Firefox not installed (a download needs the owner) |
| Sign in with a real account on production | not verified | passwords are never entered by Claude |
