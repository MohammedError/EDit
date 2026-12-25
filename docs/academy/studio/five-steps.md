# Course creation in exactly five steps (25 December 2026)

The owner found creating a course too complicated: nine stages, and questions an author could not answer or did not
need to. Course creation now has exactly five steps. Writing lessons and their experiences stays inside step 2, as
part of the Creation Center, not as more steps.

## What the research says

| Finding | Source | What it changed here |
| --- | --- | --- |
| The number of fields matters more than the number of steps. Most checkouts ask for about 11 fields when 8 would do. Optional fields should be collapsed, and sensible defaults used. | Baymard Institute, checkout research (baymard.com/blog/checkout-flow-average-form-fields) | Two fields are required (name, goal). Everything else is behind one "Optional details" disclosure. The pass mark is prefilled. |
| Wizards suit novices and infrequent tasks, but they are hard to interrupt and make comparing steps hard. | Nielsen Norman Group, Wizards (nngroup.com/articles/wizards) | Every change saves itself. The rail never locks a step. Leaving and coming back resumes at the first unfinished step. |
| Staged disclosure works when steps are distinct and do not depend on each other. Advanced options belong behind a clearly named control. | Nielsen Norman Group, Progressive disclosure (nngroup.com/articles/progressive-disclosure) | Steps follow distinct jobs. Interdependent things are on the same step: arranging and writing lessons, sources and review and preview, publishing and sharing. The optional controls are named for what they hold. |
| Choice overload has a near-zero average effect, but appears when people have no clear preference, which describes novices. | Scheibehenne, Greifeneder and Todd 2010, Journal of Consumer Research 37(3) | Choices an author has no view on (cover, duration, languages) come with values already chosen and stay folded. |
| Extraneous cognitive load comes from presentation, not content. Remove what does not help the task. | Sweller, cognitive load theory | The step that asked for the goal and the audience is gone. The per-activity points table is folded. The publish page no longer repeats settings made elsewhere. |
| Real products: TalentLMS requires only the course name. Thinkific asks for a name, then the curriculum. Rise 360 goes title, outline, lessons from blocks, settings, preview, publish. Ghost keeps settings in a side panel with one final review before publishing. Moodle's single long settings form is the counter example: authors "wanted less". | help.talentlms.com, support.thinkific.com, community.articulate.com, ghost.org/help, docs.moodle.org and a University of Sussex e-learning team account | Name first, then lessons, then the few rules, one review, then publish. Settings sit where they belong and are optional. |

## The five steps

| Step | What it asks | Required | Optional, with a sensible value already |
| --- | --- | --- | --- |
| 1 The course | Name, goal, a short summary | Name, goal | Summary. Under "Optional details": duration (estimated from the lessons), who it is for, cover (a default for each course), languages (the one the name was typed in) |
| 2 Lessons | The outline (typed or pasted as it comes to mind, arranged on a board if wanted) and every lesson: its blocks, its experience, its sources | One lesson with content | Units, arrangement, designed experience |
| 3 Completion and passing | Whether the questions decide a pass (only when the course has required questions), the certificate | That one decision | Pass mark (75, the mark every Academy course uses). Points, attempts and required for each activity, folded |
| 4 Review and preview | Every lesson names its sources, the course seen as an employee will see it on a phone and a computer, link check, notes, the six review checks | Sources, the six checks (the owner's rule, `CLAUDE.md`) | Link check, notes |
| 5 Publish and share | What is left (each a link to its place), publish, versions, then who it reaches | Publishing, by whoever may publish courses | Sharing, by whoever runs training |

Arranging the outline, the sources, the preview and sharing are parts of their step. The rail has exactly five entries
and nothing else counts as a step. Older addresses (`#aim`, `#structure`, `#sources`, `#preview`, `#share`) open
where that content now lives.

## Before and after, measured

Measured in Microsoft Edge on the same basic course: one lesson with a paragraph and a question, scored, with a source,
reviewed and published. Scripted by the browser tests (`e2e/test_five_steps.py`; the "before" run used the same script
against the release before this change). The times show how long the scripted actions take, not a person's time.

| | Before | After |
| --- | --- | --- |
| Steps in the rail | 9 | 5 |
| Pages to visit for a basic course | 9 | 5 |
| Actions from start to published | 32 | 28 |
| Course-level text fields on view across the steps | 10 | 7 |
| Course-level fields that must be typed | 3 (name, goal, pass mark) | 2 (name, goal) |
| Decisions on view (choices and checkboxes) | 12 | 11, of which 3 are optional sharing choices after publishing |
| Optional controls folded until asked for | 16 | 20 |
| Scripted time | 6.8 s | 6.7 s |

What was removed or folded: the separate aim step (its goal is in step 1, its audience optional), the separate
structure, sources, preview and sharing steps (each is now part of its step), the pass mark as a typed requirement
(prefilled), the per-activity table of points and attempts (folded), and the repeated settings on the publish page.
Nothing was taken away: every setting is still where an author looks for it.

Verified in the browser tests in Arabic, on a computer and on phones 390 and 320 pixels wide, with no sideways scroll
and an axe scan of every step:
- Start a course.
- Go through the five steps.
- Make a mistake and recover through the "what is left" links.
- Leave and come back to the draft.
- Edit after publishing: version 1 stays, and the review is asked for again.
- Preview inside step 4.
- Publish under the existing permissions. An editor who may not publish is told so and gets no publish button.

## Permissions and rules kept

- Publishing a course needs `courses.publish_course`, as before.
- Assigning a course is for whoever runs training, as before.
- The six review checks are confirmed by the owner, as before, and any change asks for them again.
- Published versions never change.
- Text has no punctuation in either language.
