# Experience decisions (24 December 2026)

Kept short on purpose: each entry says what was decided, why, what was rejected, and the accessibility and
performance points. The owner's directive gave the initiative full ownership. These decisions do not reopen what was
settled before: the content structure, registration by personal email with a code, one Administrator, transactional
email only, no AI inside the product, and no punctuation in visible text.

## D1. What makes this academy different, and what that rules out

The academy belongs to one company and its people, and it already has a visual signature that no other product has:
each course has a painting built from the four shapes of the EVES ARTS mark, and it fills only with real progress. The
experience grows from that signature and from real records, never from effects or invented content.
- **Rejected:** card grids, dashboards of numbers, gradients, glass, decorative icons, stock or generated people,
  slogans. The company already turned down work that looked machine made.

## D2. The welcome before registration (`apps/core/views.welcome`, `templates/welcome.html`, `static/studio/welcome.css`)

- **What:** the home address shows visitors a welcome instead of a bare sign-in page. It says what the academy is,
  how to join in three steps, what happens after joining, and what is in the library now.
- **The composition:** a gate in the shape of the dome in the mark, made of the ten course paintings. When an employee's
  portrait is approved for this page it takes a place in the gate (D5), so the gate becomes the people and their
  courses.
- **Motion:** once per visit the gate paints itself in, tile by tile, the way a course picture fills. It is static with
  reduced motion.
- **Privacy:**
  - Before sign-in only public facts are shown: course titles and paintings.
  - How many people have joined is said only from 10 up, so a small number never points at anyone. It counts the
    same colleagues as presence (D4) whose account is active, so former employees and public sign-ups are not in it.
  - No names, no addresses, and no match of a visitor to an employee.
- **The old rule it replaces:** the redirect of visitors at `/` to the retired awareness site (LegacyPortalMiddleware).
  Its other redirects stay.
- **Rejected:**
  - A full-screen video hero: no video, by the owner's rule and the upload link.
  - A WebGL scene: no learning purpose and costly on phones.
  - An employee directory: it is not what a first page is for, and it is a privacy risk.

## D3. The personal journey (`apps/courses/journey.py`, `/learn/journey/`)

- **What:** the learner's own dated milestones, read only from records the platform keeps:
  - joining;
  - starting, completing and passing a course (with the score it recorded);
  - a valid certificate;
  - coming back after at least 14 days away, seen in a lesson opened or a question answered (a lesson is recorded as
    opened only the first time, so a return to one opened before shows in its answers).
- **Layout:** newest first, by month, on one continuous line. Each milestone wears the lesson state mark (empty,
  half, full), and the course picture is shown as it was at that moment: a drawing when the course began, painted when
  it was completed.
- **Privacy:** only the person sees it. There is no route to anyone else's journey.
- **Before any learning:** joining is the only milestone, so the page invites to a first course and shows no row of
  zeros.
- **Rejected:**
  - Skills, levels, badges and streaks: nothing in the records supports them, and they would be invented.
  - Rankings: competition between colleagues is not the goal.

## D4. Presence without surveillance (`learning.presence`)

- **What:** counts only, never who.
  - "N of your colleagues are learning this week" on the learner's home.
  - "N of your colleagues are taking this course" in the library (the last 30 days).
- **Who counts (`learning.colleagues`):** current employees with an active academy account, never the person asking.
  Former, disabled and switched-off accounts and public sign-ups are left out on both sides.
- **When a number is said (`learning.safe_count`, revised 25 December 2026):** only when at least 5 colleagues were
  learning **and** at least 5 who could have been were not.
  - **Why both sides:** colleagues know who works with them. With four employees, "3 of your colleagues" meant every
    other person, and "all but one" names the one. The rule follows the CMS cell suppression policy: no group from 1 to
    10 is shown, and no figure is shown from which such a group can be worked out.
  - **Why 5:** a common minimum group size. With the complement rule it already needs eleven people with the one
    asking, the same scale as CMS's eleven, while staying useful for a company of about thirty.
  - **The first rule (3, one side only) was replaced** because it exposed individuals at the current size.
- **Now (four employee records):** nothing is said anywhere. The feature stays and speaks by itself once the academy
  grows.
- **What remains possible, and is accepted:** watching the number change day by day can show that someone started,
  never who. Two colleagues who compare their numbers learn whether the other is counted, because each excludes
  themselves; that needs both to share.
- **Rejected:** online status, last seen, live activity feeds, and anything before sign-in except the joined count (D2).

## D5. Employee portraits (`apps/people/portraits.py`, `Portrait`, `prepare_portraits`)

- **Snipe-IT:**
  - The academy has no connection to Snipe-IT. None exists in the code, and project memory says the academy must not
    connect to company systems.
  - Photographs come only from a folder the Administrator provides, with a manifest that states each employee's
    consent: hidden, academy or public.
  - An address that does not match an employee record exactly is skipped, never guessed.
- **Approval:** nothing is shown before the Administrator approves it in the admin, and a new photograph needs
  approving again.
- **The identity rule:**
  - Only global, measured steps are allowed: white balance of at most 8 percent per channel, a bounded gamma, half a
    levels stretch, light sharpening (never on heavy compression), the same 4 by 5 crop around a focus point, and
    enlargement of at most one and a half times.
  - No generated or restored faces, no AI upscaling, no smoothing and no reshaping.
  - Every step is recorded with its values.
- **Originals:** the original is stored exactly as received, and the derivatives can be made again (`--regenerate`).
- **Fairness:** everyone gets the same frame and the same sizes.
- **Quality (the owner, 25 December 2026):** no low quality picture is shown. Each photograph gets a verdict (ready as
  it is, improved, needs a better original); one that needs a better original (too small, heavily compressed, grainy at
  the size shown, blurred) is not approved, and the employee does not appear until a better copy replaces it. Grain is
  never smoothed away, because denoising a face changes it.
- **Snipe-IT, asked again (25 December 2026):** the owner asked for the photographs to be taken from Snipe-IT directly,
  then asked for the rule to be pinned down before anything connects.
  - **The rule:** `CLAUDE.md` line 5, "This is the owner's own project, not the company's: never use evesarts.com,
    GoDaddy or any company system." It was written on 23 December, when the company's domain was about to be moved
    for the academy and the owner said the project has nothing to do with the company; the reason recorded then is
    that the company's domain, DNS and accounts belong to the company, so using them is out of bounds.
  - **Read only does not escape it:** the rule says "use", with no line between reading and writing, and its reason is
    who the system belongs to, which is the same for a read. Signing in to Snipe-IT, or calling its API with a token,
    to take photographs out is using a company system.
  - **What does not conflict:** a file the owner exports from Snipe-IT as an authorised user and places on this PC.
    The academy and Claude then never touch Snipe-IT; that is the path the runbook describes.
  - **What would lift it:** only the owner can change the rule, and changing it does not by itself make the use
    permitted by the company, which owns Snipe-IT and holds the photographs for IT administration. A narrow exception
    would name Snipe-IT, read only, photographs only, a token the owner places in an environment file that Claude never
    opens, nothing stored in the project, and the consent rules unchanged.
  - **Consent is separate either way:** a photograph in an IT record is not consent to show it. Every imported
    photograph stays hidden until the owner records the employee's consent.
  - **Existing access, checked without connecting (25 December 2026):** the owner says the photographs are in each
    employee's Snipe-IT record and asked whether this PC already has authorised access. Nothing here points to it: the
    built-in browser has no Snipe-IT tab or address, no environment variable or project file names a Snipe-IT address or
    setting, and no Snipe-IT export is in the owner's usual folders. Confirming a signed-in session would mean opening
    Snipe-IT in a browser, which is the use line 5 forbids, so it was not opened; no cookie store or saved credential was
    looked at. Records seen: none. Photographs counted: none. The owner decides the route.
- **Serving:** images are served through a view that answers 404 to anyone not allowed. The original is never served.
- **Where they appear:** the welcome gate (public consent) and, since 25 December 2026, "The people of EVES ARTS"
  on the learner's home (academy or public consent): faces only, no names, nothing about anyone's learning, never the
  viewer's own, and nothing below five people so that no face stands alone.
- **Still to do by the owner:** provide the authorized export and the consent manifest (`portraits-runbook.md`). Until
  then no portrait exists: the welcome gate is the course paintings alone and the home shows no band.

## D6. Motion (docs/academy/visual)

- **What remains:** after an independent critique, Scenes keeps only moves no existing motion already makes:
  - a still line for numbered steps;
  - the sources' own open motion for unfolding items;
  - the explanation rising after an answer.
- **What was removed:** the frame names during the page turn (they would have moved most, because the old page is
  usually scrolled), the reading line, the title rise and the dimming of options.
- **Shared with the new pages:** the welcome's paint-in uses the same reduced-motion rules.
- **Fixed on the way:** a live painting never stated its progress, so its arrival paint never played.
- **Accessibility fixes found by the critique in the existing lesson pages:**
  - a question's situation is now read with the question;
  - focus is no longer lost when the answer button disappears.

## D7. Evaluated and not built now

| Idea | Decision | Why |
|---|---|---|
| Command palette, universal search | Later for learners | The Studio already has one: Ctrl+K in the course editor finds any lesson or step and runs a few actions (`static/studio/js/finder.js`, since 22 December). For learners, with four courses in one library, search saves nothing yet. Revisit at about twenty courses. |
| Notification inbox | No | Email stays transactional by an earlier decision, and there is nothing else to notify. |
| Installable app and offline lessons | Later | Progress is recorded on the server per answer, and offline sync of attempts would weaken their integrity. |
| AI assistance | No | No AI inside the product, by the owner's rule. |
| 3D, WebGL, magnetic or physics interactions | No | No learning job, a cost on phones, and decoration under D1. |
| Leaderboards, public achievements | No | Competition and exposure, not growth (D3 and D4). |
| Comments on lessons | Later | They need moderation and a clear owner first. |
| Painted cue: after a question, the words of the situation that should have decided it fill like a painting | Built (D8) | The independent critique's proposal: evidence-based (signaling, feedback on one's own answer) and in the academy's own paint. |

## D8. The painted cue (25 December 2026)

- **What:** once an answer is settled, the few words of the situation that should have decided the question fill with
  the academy's light paint, one phrase after another, from the side their sentence starts. A screen reader hears the
  same words with the result. Seen again, or with less motion, they are simply painted.
- **When it may be seen:**
  - A practice question shows it after every answer: a hint for the next try, then the reason for a right one.
  - A scored question shows it only once settled: passed, or no attempt left, and no retake to come. Before that it
    would be a hint that changes the assessment.
  - The learner's page never has it before an answer: the server sends it with the result, under the explanation's
    own rules (`learning._hold_back`).
- **Written by authors without code:** in the Studio, under the situation, "The words that decide it": one phrase a
  line, three at most, copied exactly. Selecting words in the situation and pressing the button copies them. A phrase
  not found in the situation is named at once, stops publishing (`question_cue`), and is checked in every language. In
  course programs: `question(..., cue=S(ar, en))`, checked by `lint.py`.
- **Learners keep their work:** the cue is not part of a block's fingerprint (`learning.NOT_ASKED`), so adding or
  rewording it never asks anyone to answer again, and data from before the cue prints exactly as before.
- **In the courses:** 88 questions of the four live courses carry a cue. A question whose situation holds no deciding
  words has none, rather than a painted line for its own sake.
- **Rejected:** painting the right option (it is already marked), painting before an answer, and painting whole lines.
