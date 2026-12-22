# Design research: what other learning platforms teach us, applied our own way

2026-12-22. These are principles drawn from real public pages. The sources' wording, layouts and visual language were not copied. Only public pages were inspected: no account was created anywhere, so signed-in journeys are marked as not inspected.

## Assessment

| Reference | Experience inspected | What works and why | Not to adopt | Principle | How it applies to EVES ARTS | Status |
|---|---|---|---|---|---|---|
| Satr (Tuwaiq Academy), `satr.tuwaiq.edu.sa` | The public content catalogue: tracks and courses | Every course entry answers the same three questions at a glance: level, size (units) and exact duration. A learner compares without opening anything. | Long promotional paragraphs on each card. Many logos and icons competing. | **Compare before you open**: a fixed set of facts in the same place on every entry | Library cards keep lessons, minutes and languages in one fixed row, and drop the long "you will be able to" list (it stays on the course page) | Applied |
| OpenLearn (Open University) | The full free-course catalogue | Short descriptions on the listing. Level and hours are fixed facts. The detail lives on the course page. | Truncation with ellipsis (our text rule forbids it). Category labels that repeat. | **The listing sells, the course page explains** | Same as above. The course page carries the audience, outcomes, rule for completion and the certificate condition. | Applied |
| GOV.UK Design System | Form patterns (question pages, hints, error summary) | Labels above fields, hint text tied to the field, one error summary at the top that links to the fields, nothing decorative | Its visual identity | **Each field explains itself to a screen reader as well as to the eye** | Sign-up hints are now linked to their fields (`aria-describedby`). The error summary at the top stays. | Applied |
| DGA Platforms Code (Saudi unified design system) | Public descriptions only. The official documentation was not reachable in search results. | A single national reference for government interfaces: consistency, accessibility and Arabic first | Copying a government look for a company product | **Arabic first, not translated into** | Arabic and English copy are written separately. RTL layouts are built, not mirrored afterwards. | Principle only |
| National eLearning Center standards | Public standards page | Course design and quality cover the learner's clarity about objectives, structure and assessment | Licensing requirements (they apply to providers selling programs, not an internal academy) | **State the outcome, the path and the rule for success before the learner starts** | The course page states outcomes, lessons, duration, languages, the completion rule and the certificate condition. The certificate line now matches the real rule (completion plus pass mark). | Applied |
| Khan Academy, Duolingo (from general knowledge of their public experience; journeys not inspected this session) | The returning learner | One clear next step when you come back | Streak pressure and gamified guilt | **Resume, not restart** | The home page opens with the course in progress and a button that goes straight to the next lesson. The library "Continue" button now goes to that lesson too, not the course page. | Applied |

## What was decided against

- Levels such as beginner or advanced on our cards: the courses have no level defined, and inventing one would be fake data.
- Streaks, points and leaderboards: they do not fit a professional academy, and they reward clicking over learning.
- Decorative gradients, glass effects and animated counters: they add no information.

## How effectiveness will be checked

- Card length on a 375 px phone. Before the change one card was about 1.5 screens tall, now about one screen (verified visually).
- Taps from home to the next lesson: one, from the focus card or the library card (verified on the live preview).
- Screen reader output on sign-up: each field announces its hint (checked with the axe scan in the browser suite).
- Real employee feedback after launch: not available yet.

## Not inspected (no access or out of time)

Coursera, edX, FutureLearn, MasterClass, Brilliant, LinkedIn Learning and Misk Hub journeys beyond public pages. Signed-in learning screens anywhere. Their email programs.
