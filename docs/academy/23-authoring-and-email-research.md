# Authoring center and email: research and decisions (2026-12-23)

All pages below were read on 23 December 2026. Each decision names the problem it solves.

## 1. Authoring

| Source | What it says | Decision for the Academy |
| --- | --- | --- |
| [NN/g, Progressive disclosure](https://www.nngroup.com/articles/progressive-disclosure/) | Show the few most important options first; more than two levels of disclosure usually test poorly | The about stage asks for the title and a summary only. Cover and languages sit behind one disclosure, never deeper |
| [NN/g, Recognition and recall](https://www.nngroup.com/articles/recognition-and-recall/) | Recognition is easier than recall; contextual tips tailored to the page beat general tutorials | Each stage shows its own lead and the first things it still needs, linked to the exact place. No tour |
| [NN/g, Error prevention](https://www.nngroup.com/articles/error-prevention/) | Slips come from missing confirmation for destructive actions; offer undo | Deletions are undoable from a toast and from the recently deleted list; older versions can be restored and the restore undone |
| [NN/g, Direct manipulation](https://www.nngroup.com/articles/direct-manipulation/) | Visible objects acted on directly, with immediate feedback and easy undo | Lessons and elements are edited in place and reordered by drag or keyboard; nothing opens a separate settings page |
| [GOV.UK, Complete multiple tasks](https://design-system.service.gov.uk/patterns/complete-multiple-tasks/) | Let users complete tasks in any order; avoid an error status on a task, show errors where they happen | Stages open in any order; the rail marks done, something left or later, never red; problems are shown at the element |
| [GOV.UK, Check answers](https://design-system.service.gov.uk/patterns/check-answers/) | A last page before submitting gives a second chance to notice errors, with a change link per section | The approve and publish stage lists what stops publishing by stage, each line a link to the place |
| [USWDS, Step indicator](https://designsystem.digital.gov/components/step-indicator/) | Not for nonlinear forms; provide navigation separately; the current step most prominent | The rail is a status display with free navigation; previous and next stage are separate buttons; the current stage is the strongest mark |
| [Carbon, Forms](https://carbondesignsystem.com/patterns/forms-pattern/) | Validate when a field loses focus; for long forms do not disable the primary button | Saving and checks run continuously on the server; the publish stage explains what is missing instead of a silent disabled button |
| [Moodle, Course homepage](https://docs.moodle.org/en/Course_homepage) and [Activity completion](https://docs.moodle.org/en/Activity_completion) | Edit mode with an activity chooser and a recycle bin; completion set per activity | Elements are added from an in place palette; completion is the required flag on each activity; deleted work goes to a recoverable list |
| [H5P, Course Presentation tutorial](https://h5p.org/tutorial-course-presentation) | WYSIWYG editing; removing slides cannot be undone | Everything the author removes can be restored |

Articulate Rise 360's support pages redirected to another domain and were not read; nothing here rests on them.

**What the system works out so the author does not have to**
- The duration: estimated from the lessons (180 words a minute and half a minute per activity), shown to employees as approximate, and only stored when the author sets it.
- What stops publishing, worked out on the server from the draft (`services.review`), with the stage it belongs to.
- Quality notes and suggestions (`services.notes`), which never stop publishing: a missing summary, a course with no activity, a source without a link or date, a required question without an explanation, a very long lesson, no audience described.
- Whether each lesson names its sources, and whether the cited links answer (checked from the worker; private networks refused).
- Whether the quality review was confirmed for the draft exactly as it is now (a change asks for it again).

**What was not built, and why**
- Video: the Academy is served from a PC on a 4 to 5 Mbit per second uplink (docs/academy/08); streaming video to staff from it would be slow for everyone. Files, images and text cover the launch courses.
- An assistant that writes lessons or questions: excluded by the owner.

## 2. Email

| Source | What it says | Decision |
| --- | --- | --- |
| [GOV.UK Notify, formatting](https://www.notifications.service.gov.uk/using-notify/guidance/edit-and-format-messages) | A heading says what the email is about; numbered steps rather than bullets for a process; inset text sparingly | Every message opens with one heading; the welcome explains how to start in five numbered steps; one calm panel only for safety advice |
| [GOV.UK, Confirm an email address](https://design-system.service.gov.uk/patterns/confirm-an-email-address/) | Links expire, work once and stop when a new one is sent; let people resend | Confirmation and password links work once, expire in 30 minutes and are revoked by a newer link; the sign up page offers a new link |
| [Google, Email sender guidelines](https://support.google.com/a/answer/81126) | Valid Message-ID; visible and understandable links; one type of content per message; no hidden content | Every message carries its own Message-ID, the full link is printed under the button, and each message has one purpose |
| [Can I email, dir](https://www.caniemail.com/features/html-dir/) | dir is widely supported but buggy in Gmail and Outlook | Direction and alignment are set on every table cell, not only on the root |
| [Can I email, prefers-color-scheme](https://www.caniemail.com/features/css-at-media-prefers-color-scheme/) | Supported by about 42 percent of clients | The light design stands on its own; dark mode is a refinement where supported |
| [Mailchimp, Voice and tone](https://styleguide.mailchimp.com/voice-and-tone/) | Clarity over entertainment; plain language; consider the reader's state of mind | Short sentences, no slogans; security messages say what happened, what to do and what to do if it was not you |
| [GitHub Docs, notifications](https://docs.github.com/en/account-and-profile/managing-subscriptions-and-notifications-on-github/setting-up-notifications/configuring-notifications) | Multipart messages with HTML and plain text | Every message has a matching plain text part |

Header: the official EVE'S ARTS symbol (rendered to `email-mark.png`, since mail apps do not show SVG) beside the academy's name in both scripts.
