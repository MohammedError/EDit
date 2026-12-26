# Quality bar of the creative refoundation

Each dimension has observable acceptance criteria. A criterion passes only with evidence named in the last column of
the verification table in `record.md`: a screenshot, a test, a measurement or a review finding. Scores are not used.

## Product

| Criterion | Observable evidence |
|---|---|
| One system | Every screen in the screen inventory uses only `tokens.css` values and the shared components; no page keeps an older look. A grep finds no colour, font or radius literal outside the token file except artwork. |
| Next action is obvious | On the employee home, the course page and the end of every lesson, one filled action exists and names what it does. |
| Nothing lost | Every route and state in `research/app-audit.md` still works or is removed on purpose and listed in the report. |
| Calm amount of text | No screen shows interface explanation the owner did not ask for; help appears where the field is used. |

## Creative

| Criterion | Observable evidence |
|---|---|
| Distinct from generic | An independent reviewer, shown the screens without context, cannot name a component library or template look, and finds no card grid, gradient, glass, pill cluster or decorative shadow. |
| Identity from the brand | Colour, geometry and type trace to the logo and the tagline as written in `creative-direction.md`; the logo itself is never redrawn, recoloured, cropped or repeated as decoration. |
| Detail | Focus, hover, pressed, disabled, loading, empty, error and success states exist for every control type, in both languages, captured in screenshots. |
| Memorable moments | At least the lesson opening, an answered question, a completed lesson, a passed course and the certificate each have a designed moment that works without motion too. |

## Learning

| Criterion | Observable evidence |
|---|---|
| Objective visible | Each lesson states what the employee will be able to do, in the employee's words, before or at its opening. |
| Personality by objective | Each lesson has a recorded presentation decision tied to its objective (`lessons-by-lesson` table); no two consecutive lessons of a course share the same opening pattern. |
| Active participation | Every lesson asks the employee to decide, find, order, check or apply something before it ends. |
| Feedback that teaches | Every option's feedback says why that option is right or wrong in its own terms; nothing says only right or wrong. |
| Transfer | Every course ends with situations that are new and close to real work, and each certificate rule is unchanged. |
| Load | No lesson shows more than one interactive device at the same time; no device repeats inside a lesson without new information. |

## Editorial

| Criterion | Observable evidence |
|---|---|
| Human writing | An independent editorial reviewer finds no machine tells from the checklist in `research/learning-and-editorial.md` in any lesson, in either language. |
| Native in each language | Arabic and English are reviewed separately; neither reads as a translation of the other. |
| Accurate | Every factual line traces to a listed source or an approved company document; examples are marked as examples where needed. |
| Rules kept | `lint.py` passes for every course; objectives and the meaning of scored questions are unchanged. |

## Authoring

| Criterion | Observable evidence |
|---|---|
| Exactly five steps | Unit and browser tests assert five steps in order. |
| Little required | A new course needs only what cannot be defaulted; the count of required fields and decisions is measured before and after. |
| Faithful preview | The preview renders through the same templates and styles as the employee lesson; a test compares them. |
| Recovery | Every validation message links to the place to fix it; leaving and returning keeps the draft; mistakes can be undone. |
| Visual experience authoring | An author can choose and build every experience type and lesson presentation without code, proven by a browser test per type. |
| Publishing clarity | The publish step states what employees will see and who is affected, and publishing still needs `courses.publish_course`. |

## Technical

| Criterion | Observable evidence |
|---|---|
| Accessibility | Axe finds no violations on every screen in both languages; keyboard paths and focus order tested; contrast of text 4.5 to 1 and controls 3 to 1; targets at least 24 by 24 CSS pixels, 44 on touch. |
| Motion | Every animation has a stated purpose, runs only on transform, opacity or clip-path, and disappears with reduced motion. |
| Performance | On the local replica: no long task over 50 ms after the first page, cumulative layout shift under 0.1, first page under 300 KB of fonts. |
| Responsive | No sideways scroll at 320, 390, 768, 1024 and 1440 pixels in both languages. |
| Data integrity | Before and after release counts of users, employees, enrolments, visits, records, attempts, grants and certificates are identical apart from real activity; certificate verification of existing numbers still passes. |
| Security | CSP unchanged or stricter; permissions tests pass; no new outside service. |
| Tests | Unit, browser (Edge and Chrome) and CI pass after integration. |
