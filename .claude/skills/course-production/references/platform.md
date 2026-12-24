# The platform as it really is

Verified against the code on 24 December 2026 (`apps/courses/blocks.py`, `learning.py`, `services.py`,
`docs/academy/programs/build.py`). If the code changes, check it again before relying on this page.

## Contents
1. Structure
2. Elements
3. How answers are marked
4. Completion, score and certificate
5. Writing a program file
6. Limits that shape design

## 1. Structure

Course > Module > Lesson > Block. One course carries both languages with one shared structure: the English version
cannot have a different number of questions, options or steps. Publishing copies the draft into a version that never
changes; a correction is a new version. Learners stay on the version they began.

## 2. Elements

| Kind | Holds | Notes |
|---|---|---|
| text | rich text: paragraphs, level-3 headings, lists, links, bold | lessons over 1200 words get a quality note |
| image | asset, alt text (or decorative), caption | PNG, JPEG, WEBP up to 10 MB; **no helper in build.py yet** |
| file | PDF, Word, Excel, PowerPoint without macros | **no helper in build.py yet** |
| notice | highlighted rich text | one point that must not be missed |
| steps | numbered lines | up to 40 |
| details | titled items that open on click (HTML details) | the only way to hide something until the learner acts |
| sources | title, publisher, link, date, note per source | **required in every lesson** |
| divider | nothing | no helper in build.py |
| question | mode (single, multiple, truefalse), situation (up to 2000 characters), prompt, options each with feedback, explanation, points, attempts (1 to 20 or unlimited), required or practice | the core activity |
| checklist | prompt and items the learner ticks | done when every item is ticked |
| acknowledgment | one statement the learner confirms | no helper in build.py; not a learning activity on its own |

Not available: video, audio, branching, ordering or matching, sorting, free-text answers, question pools, confidence
ratings, hiding part of a lesson until a question is answered. All blocks of a lesson show on one page in order.

## 3. How answers are marked

- Marking happens on the server; the page never knows the right answer beforehand.
- After every answer the learner sees: right or wrong, the feedback of the options they chose, and **the explanation,
  even after a wrong answer**. With two attempts, the second attempt comes after reading the explanation.
- **One-attempt scored questions** (since 24 December 2026, `docs/academy/production/retakes.md`): a wrong answer shows
  the verdict and the feedback of the option chosen. The explanation stays hidden until every single-attempt scored
  question has had its attempt. A learner then one question short of the pass mark may answer each missed question once
  more, three days after its attempt, and sees its explanation after that; anyone further away sees the explanations at
  once and gets no retake. The feedback of the wrong option stays on the page until the retake, so it must not give
  away the right option.
- Single and true-or-false questions keep only the first option marked correct. Multiple questions pass only when the
  chosen set equals the correct set.
- Every attempt is stored and never changes. An administrator can grant one more attempt.

## 4. Completion, score and certificate

- Completed: every lesson opened (with its current content) and every required activity done.
- Score: points of passed required questions over all required points, rounded down. Practice questions never count.
- Passed: completed and score at or above the pass mark (when the course has one).
- A course with required questions cannot be published until the author says whether they are scored and, if so,
  sets a pass mark. There is no default pass mark, on purpose.
- The certificate is issued once on passing when the course gives one.

## 5. Writing a program file

A program file defines `PROGRAM` with the helpers of `build.py`, which are loaded into its namespace:

```python
PROGRAM = {
    "title": T("عنوان", "Title"), "summary": T("سطور", "Lines"), "goal": T("سطور", "Lines"),
    "audience": T("الفئة", "Audience"), "purpose": "", "minutes": None, "pass_mark": 75,
    "cover": "horizon", "certificate": True,
    "modules": [module(T("وحدة", "Module"), lesson(T("درس", "Lesson"), ...blocks...))],
}
```

| Helper | Signature | Notes |
|---|---|---|
| `T` | `T(ar, en)` | words in both languages; line breaks kept |
| `S` | `S(ar, en)` | situation or explanation text |
| `text`, `notice` | `text(ar, en)` | a line starting with `## ` becomes a heading; `[[https://link label]]` makes a link |
| `steps` | `steps(ar, en)` | one step per line; both languages need the same number of lines |
| `details` | `details((title_ar, title_en, body_ar, body_en), ...)` | |
| `option` | `option(ar, en, feedback_ar, feedback_en, correct=False)` | |
| `question` | `question(prompt, options, explanation=None, situation=None, mode="single", points=1, attempts=None, required=True)` | `prompt` is `T(...)`; `explanation` and `situation` are `S(...)`; `mode="truefalse"` takes two options |
| `practice` | `practice(prompt, options, explanation=None, situation=None, mode="single")` | not required, unlimited attempts, never counted |
| `checklist` | `checklist(prompt, items_ar, items_en, required=True)` | items one per line |
| `sources` | `sources((title, publisher_ar, publisher_en, url, date_ar, date_en), ...)` | **always pass both dates**; without them the helper writes the launch courses' date |
| `lesson`, `module` | `lesson(T(...), *blocks)`, `module(T(...), *lessons)` | |

Covers: horizon, gate, current, summit, compass, bridge, leaf, spiral, mosaic, relay. `build.py` sets `purpose` to
empty and offers both languages. It balances the right answer's position across single questions before building, so
do not arrange positions by hand. It refuses to build when `check()` finds a banned character, and it refuses to
replace a course that was ever published.

## 6. Limits that shape design

- One page per lesson: a reveal lives inside a details element or inside option feedback.
- No branching: a decision with consequences is one question whose option feedback tells what happened, or a linear
  chain of questions that continues one story.
- The explanation shows after a wrong answer: in a scored question with a retry, write it so it states the principle
  without restating the right option, or use one attempt.
- No images from program files yet: plan visuals as a later addition, or ask the owner whether `build.py` should get
  an image helper (planned as a separate approved change).
- Taken once: spacing can happen only inside the course; there is no follow-up after it.
- Visible text has no punctuation at all; see `writing.md`.
- Limits: 60 modules, 300 lessons, 120 blocks per lesson, 40 items per list.
