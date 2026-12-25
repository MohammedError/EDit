# The channel map: one existing lesson, a different way of learning it (25 December 2026)

The owner's milestone: transform one real lesson into a visual, interactive learning experience without changing its
educational content, and prove the approach before scaling it.

## The lesson, and why this one

**Security Awareness, lesson 2 of 9: «التحقق الحقيقي والتحقق الشكلي» (real and formal verification)**, published
version 6, lesson key `a80b07d6-256c-4f73-99da-57be6f305433`. Its blocks: a question in a situation (a supplier's bank
change by email), two notices (a check that only looks careful, a real check), three steps, a second question in a
situation (gift cards for the manager), a closing notice (rule two) and its sources.

Chosen because its whole idea is a **relationship that text describes but does not show**: who controls the route a
check travels. The lesson says it in its own words: «كل ذلك يمر عبر القناة نفسها التي جاءت منها الرسالة» against «عبر
قناة تعرفها أنت من قبل», and the feedback of every option names the route («الرد يذهب إلى من أرسل البريد نفسه فإن كان
مزيفا جاءك التأكيد ممن زيفه», «رقم تعرفه أنت من قبل لا يتحكم فيه من أرسل البريد»). Other lessons are mostly lists of
practices; this one is a model waiting to be drawn.

**Learning objective (the lesson's):** tell a check that protects from a check that only looks careful, and verify an
unusual request through a channel you already know, not with the details in the message (rule two).

## The design concept

One explanatory model, the **channel map**, made of the shapes of the EVES ARTS mark, follows the lesson from its first
situation to its rule:
- **You** are the ring.
- **The source of the message is the lens:** two overlapping circles, the real party («المورد», «مديرك», «الشخص أو
  الجهة», each in the lesson's own words) and «من زيفها إن كانت مزيفة». They overlap because the message alone cannot
  tell them apart: that is the lesson's point.
- **The message's own channel** is the straight stem between them.
- **A channel you already know** is the line that goes around it, to the real party only.
- Navy is what reaches the real party; red is what goes back to whoever sent the message.

Nothing is added to the lesson's content: every sentence the map shows is the lesson's own (a situation's feedback, a
notice), and the few labels of the drawing are taken from it. The lesson's activities, answers, scoring, progress and
certificates are the lesson's own; the map only shows where each decision leads.

## The journey

| Moment | What the employee does and sees | Objective served | Why it is better than the page alone |
|---|---|---|---|
| The first situation | The map appears between the situation and the question; the message travels along its channel to "you" | Notice where the message came from before deciding | The channel becomes a thing you see, not a word |
| The decision | The employee answers the lesson's own question; the option chosen is drawn as the route it takes: a reply or the number in the email go back into the lens and the faker's circle answers in red; the saved number travels around to the supplier, which fills in navy. The caption is that option's own feedback | Judge a check by who controls its route | Prediction before feedback (the question comes first); the feedback now shows the consequence instead of only stating it |
| A second attempt | "Try again" returns the map to the message; a different answer takes a different route | Compare routes by doing | The contrast between two decisions is visible on the same model |
| The two notices | After reading them, the employee explores both ways on the map: "a check that only looks careful" sends three checks back through the message's channel and the answer comes from the faker; "a real check" goes around to the person or organisation. Each state is told in the notice's own words | Generalise from one case to the rule | An explorable explanation of the two notices; the learner acts on the idea |
| The procedure | The lesson's three steps, with the practice of putting them back in order from memory | Retrieve the procedure | Retrieval, not rereading |
| The second situation | The same map with "your manager"; buying the cards goes straight to whoever sent the message; asking a question by email goes back through their channel; the saved number reaches the manager | Transfer the rule to a new case | The same model, a new situation: transfer made visible |
| The rule | The map settles: the channel you know stands in navy, the message's channel steps back, under rule two | Hold the rule | A closing image of the whole lesson in one picture |

## Architecture

- `apps/courses/models.py` `LessonExperience` and `apps/courses/experiences.py`: a designed experience over one
  lesson, keyed by the draft lesson's key (the same in every version published from it). Its configuration names the
  lesson's blocks and each option's route; it is checked against the lesson as published every time the page opens,
  and anything that no longer fits shows the lesson as usual.
- `apps/courses/migrations/0015_channel_map_for_verification.py`: attaches the map to this lesson in production, only if
  the lesson has exactly the shape it was designed for; reversible.
- `static/studio/js/channels.js` and `static/studio/channels.css`: the model, generated as SVG from the lesson's own
  text, in two geometries (wide: across; narrow: upward), mirrored for right to left; routes animated with the Web
  Animations API (a pulse along the path, the path drawn by its stroke). Loaded only on a lesson that has a fitting
  experience; also shown in the Studio's preview.
- Data passes as JSON (`json_script`), so the content security policy is unchanged; no author code is run.

## Technologies weighed for this lesson

| Option | Decision | Why |
|---|---|---|
| SVG generated from the lesson, Web Animations API | **Chosen** | The model is a diagram of relations with text in two scripts; SVG keeps the text real, crisp at any size and mirrored for Arabic; no dependency; 12.4 KB of script and 4.6 KB of styles (uncompressed) |
| Rive (MIT runtime, about 261 KB WASM) | Not chosen here | Rive shines for authored character or illustration animation; here the drawing must be generated from the lesson's words and both directions, which a pre authored file cannot do without duplicating the text into the artwork |
| GSAP | Not chosen | Its timeline would help long sequences; these routes are one or two moves, and its licence restricts use inside visual no code animation tools, which the Creation Center may become |
| Canvas or WebGL | Not chosen | Text in a canvas is not selectable or readable by assistive technology; no depth is needed |
| Scroll linked storytelling with a sticky model | Tried in design, not chosen | On a phone a sticky model takes a third of the screen under the lesson bar; the model instead appears where each moment happens |

## Validation

Local throwaway copy, the real lesson's content, the installed Microsoft Edge 159:

| Check | Result |
|---|---|
| Arabic and English, desktop and phone (390 by 844, touch) | Every scene in order: arrive, a reply (same channel), the saved number (known channel), both ways explored, buying the cards (act), the rule; no console error; no sideways scroll |
| Keyboard | The compare buttons are reached with Tab and pressed with Enter; the lesson's own questions work as before |
| Reduced motion | Every state drawn at once, no running animation |
| Screen readers | The drawing is hidden from assistive technology; everything it says is the lesson's own text, read where it stands; the explore captions are a polite live region |
| Accessibility scan (axe, WCAG 2.2 A and AA, best practice) | Clean. It found a defect that was already live: every notice was an identical "تنبيه" landmark, so a lesson with three notices had three identical landmarks. Notices are now notes (`role="note"`), not landmarks |
| Performance, scrolling the whole lesson | 60 frames per second (median 16.7 ms, 95th percentile 17.1 ms), no frame over 50 ms, layout shift 0; first paint 136 ms without the map and 188 ms with it on the local development server; one long task while the four maps are first drawn |
| Recording | Not possible here: Playwright's video recorder needs a download (ffmpeg) that was not made. The walkthrough is shown as frames instead |
| Real phone | Not tested: no device here |

## What authoring can and cannot do yet

- **Can, without code:** everything the map shows comes from the lesson as written in the Studio. Rewording a
  situation, an option's feedback or a notice changes the map's words in the next version.
- **Needs a developer today:** attaching the map to a lesson and naming each option's route (a migration or a row in
  `LessonExperience`). The next authoring step is a Studio choice of "designed experience" per lesson with, for the
  channel map, a route picker beside each option (known channel, same channel, acts on the message), checked by the
  same validation. It is not built yet, on purpose: one proven experience first.
