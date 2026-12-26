# Authoring tools and motion technology research

Date of research: 2026-12-25. Written in English for the refoundation team. This is an internal working document, so the
no-punctuation rule for employee-visible text does not apply to it.

## How to read this document

- **Finding** means what a cited page says or what was observed on it. Every finding has a URL.
- **Inference** means my reasoning from findings. It is labelled as such and should be tested before it is relied on.
- **Recommendation** means what I propose this product does.
- Sizes are uncompressed file sizes from the jsDelivr package listing unless stated otherwise. Transfer size after gzip or
  brotli is smaller; I could not obtain compressed figures because bundlephobia refused automated requests (HTTP 403).
- Privacy: no search query or request contained the company name, the product name, a person's name or any project address.

### Pages that would not load or were not usable

| Page | Result |
|---|---|
| Articulate community knowledge base (blocks guide) | HTTP 403 |
| Webflow help article on content editing | HTTP 403. Facts below come from search result text only |
| Canva help on brand template locks | HTTP 403. Facts below come from search result text only |
| Typeform help on draft and preview mode | HTTP 403. Facts below come from search result text only |
| bundlephobia API (gsap, three, lottie-web) | HTTP 403 |
| m3.material.io token pages, m2.material.io bidirectionality | Rendered empty (client-side app). Material 3 values were taken from the Android Material Components docs instead |
| Apple HIG HTML pages | Rendered empty. The HIG JSON data endpoints were readable and are cited |
| Elucidat guide and support pages | Redirected to a different company site (apparently a rebrand or acquisition). Not followed. Elucidat facts come from search results only |
| Ghost publishing-and-scheduling, Tally getting-started, Notion template buttons guide, Framer how-to-publish, one GSAP forum thread | HTTP 404 |

One observed page, `https://linear.app/method`, contained text addressed to automated agents asking them to connect to an
MCP server. It was ignored and nothing was connected.

---

# Part A. Authoring experiences

## A1. Tools studied

Fifteen tools. For each: what it does well for non-technical people (finding), the principle, and how this product could
reinterpret it (inference and recommendation). The product's rules apply to every reinterpretation: no AI features, no
video, no invented content, visible text without punctuation, Arabic first.

### 1. Articulate Rise 360 (learning authoring)

- URLs: https://www.articulate.com/360/rise and https://www.articulatesupport.com/article/Rise-360-Preview-Content and
  (search result only) https://www.articulatesupport.com/article/Rise-Creating-Sharing-and-Reusing-Block-Templates
- Findings
  - Courses are built by stacking blocks from a library of media, text and interactive options, reordered and edited in
    place. The product page says "Guided, form-based authoring applies learning best practices, so there's no steep
    learning curve".
  - Blocks and their content can be saved as block templates and shared with a team. Brand colours, fonts and logo are
    defined once and applied across courses.
  - Preview is a separate mode opened from the upper right of the editor. Icons switch between computer, tablet and
    smartphone. Clicking Edit leaves preview and returns the author to where they were in the editor. Courses adapt to each screen size
    and orientation without per-device authoring.
  - The product page also advertises AI drafting. That is out of scope here because the product forbids AI features.
- Principles: structured content, reusable components, intelligent defaults, faithful preview.
- Reinterpretation: keep the stacked block model. Offer saved lesson patterns (for example a rule, then an example, then a
  check question) as empty structures with writing prompts, never with prefilled text, so the no-invented-content rule
  holds. Preview should switch phone and laptop widths and Arabic and English, and leaving preview must land on the exact
  block the author was looking at.

### 2. Notion (block document editor)

- URL: https://www.notion.com/help/writing-and-editing-basics (page history facts from a search summary of
  https://www.notion.com/help/duplicate-delete-and-restore-content)
- Findings
  - Every piece of content is a block that can be dragged. Typing `/` opens the block menu, which the help page calls
    "the easiest way to both add content to your page or apply any of the actions above".
  - Hovering the left margin reveals a `+` button and a drag handle. The handle menu has "Turn into", which changes a
    block's type while keeping its content. Markdown shortcuts and a selection toolbar format text.
  - Page history records versions while editing and allows restoring an earlier version.
- Principles: direct manipulation, contextual editing, progressive disclosure (controls appear only near the block in use).
- Reinterpretation: one insertion gesture in the lesson editor (a visible add control plus a typed shortcut that searches
  block names in both languages). A "change into" action between compatible blocks (text and notice, steps and checklist)
  that keeps the words. Inference: phones have no hover, so the handle must appear on focus or tap, not on hover only.

### 3. Framer (visual site builder)

- URLs: https://www.framer.com/help/articles/on-page-editing/ and https://www.framer.com/help/articles/staging-and-versions/
- Findings
  - On-page editing lets collaborators with content permission edit text, images and CMS content on the published page
    itself. After "Finish Editing", collaborators with publishing permission are emailed, review the change and publish.
    Edits are not visible to visitors until then.
  - Each publish creates a version. Each version has its own link that stays fixed to that version and is not
    affected by later publishes. A site can be rolled back to an earlier version.
- Principles: contextual editing, draft and publish workflow with roles, immutable versions.
- Reinterpretation: let the author click a block inside preview to jump to that block in the editor. Give every published
  course version a permanent read-only view. An editor who may not publish hands the draft to a publisher, which the
  product's existing permission model already supports.

### 4. Webflow (content editor role)

- URL: https://help.webflow.com/hc/en-us/articles/33961251014931 (HTTP 403, facts from search result text)
- Finding: content editors update copy, media and CMS content but "cannot make design changes such as structural, style,
  or element settings changes".
- Principle: separation of content from design, enforced by role.
- Reinterpretation: authors fill and choose, they never lay out. Colours, spacing, type and motion live in code. The
  lesson experience designer offers a choice among designed experiences, not a freeform canvas.

### 5. Canva (brand templates and locks)

- URL: https://www.canva.com/help/brand-template-locks/ (HTTP 403, facts from search result text) and
  https://www.canva.com/en_gb/help/brand-control/ (search result)
- Findings: templates support a full lock and a "Lock position only" lock. Canva's guidance is to lock logos, key brand
  colours, required legal text and layout structure. Brand controls can restrict designs to approved colours and fonts
  and require approval before publishing.
- Principle: guardrails by construction, reusable templates.
- Reinterpretation: each lesson experience is a template whose structure is fixed and whose content slots are the only
  editable parts. Approval before publishing already exists as the six review checks.

### 6. Figma (components)

- URL: https://help.figma.com/hc/en-us/articles/360038662654-Guide-to-components-in-Figma
- Finding: "Instances are linked to the main component and receive any updates made to the component."
- Principle: reusable components with a single source of truth.
- Reinterpretation (inference): material that recurs across courses, such as an approved source reference, could be
  defined once and referenced from drafts. A change would update drafts only. Published versions never change, which
  matches the product rule.

### 7. Ghost (publishing editor)

- URLs: https://ghost.org/help/using-the-editor/ and https://ghost.org/help/publishing-content
- Findings
  - Cards are inserted with a `+` on an empty line or by typing `/` and searching. A toolbar appears on text selection.
  - The editor shows which teammates are in a post. The person who starts typing owns the edits; others can read and
    can take over.
  - Preview shows the post on desktop and mobile, as a public visitor, a free member or a paid member, and as the email
    version, with a shareable preview link. Publishing can go to the site, to email, or both, now or scheduled.
- Principles: faithful preview by audience and device, single-editor ownership, deliberate publish.
- Reinterpretation: preview "as an employee" in both languages and both device widths. Show who else has the draft open,
  and give one person the pen at a time.

### 8. Sanity Studio (structured content)

- URLs: https://www.sanity.io/docs/studio/validation and https://www.sanity.io/docs/content-lake/drafts and
  https://www.sanity.io/docs/visual-editing/configuring-the-presentation-tool
- Findings
  - Validation rules (required, min, max, custom) run on document updates. Errors "block the draft from being published
    until they have been resolved". Warnings are a separate level. Messages are customisable and appear at the field.
  - Editing a published document creates a draft automatically. Publishing copies the draft over the published document.
    History is available.
  - The Presentation tool shows the real front end beside the editor, with click-to-edit, and can show draft or published
    content.
- Principles: structured content, validation, draft and publish workflow, faithful preview.
- Reinterpretation: the course lint rules (no punctuation, no contractions, no tashkeel) and the publish blockers become
  live, field-level checks with plain messages. Two levels only: "stops publishing" and "worth a look". Preview renders the
  draft with the same learner templates employees get, not a lookalike.

### 9. Typeform (form builder)

- URL: https://help.typeform.com/hc/en-us/articles/360052109711 (HTTP 403, facts from search result text) and
  https://help.typeform.com/hc/en-us/articles/360053660271
- Findings (search text): edits save automatically but stay offline until the author publishes; preview works as a
  sandbox with a mobile view; branching is set in a separate logic view.
- Principles: safe draft space, explicit publish.
- Reinterpretation: identical to the product's model. Employees only ever see a published version. The draft saves itself.

### 10. Tally (document-like form builder)

- URL: https://tally.so/help/create-a-form
- Findings: "Tally form builder works just like a text document — just start typing on the page to insert blocks." Typing
  `/` adds blocks. Block settings, including making a question required, sit behind the block handle.
- Principles: document first, low ceremony, settings behind the block.
- Reinterpretation: writing a lesson should feel like writing a document. Rare settings (for example whether a question
  counts toward the score) sit behind the block's handle, not on the face of every block.

### 11. Apple Keynote (Magic Move)

- URL: https://support.apple.com/guide/keynote/add-magic-move-transitions-tanff5ae749e/mac
- Findings: the author duplicates a slide and moves, resizes or rotates objects. Keynote animates the change; "Any objects
  appearing on both slides become part of the transition". Objects only on one slide fade. Options are duration, easing,
  and matching text by object, word or character.
- Principle: motion derived from states, not authored on a timeline.
- Reinterpretation: authors never animate. Experiences such as the improving draft define states (before and after) and
  the product derives the transition with view transitions or a CSS class change. Inference: this keeps authors out of
  motion design entirely and also keeps the product clear of any "visual animation builder" licence question (see B3).

### 12. iA Writer (focus and style check)

- URLs: https://ia.net/writer/support/editor/style-check and https://ia.net/writer/support/editor/focus-mode
- Findings
  - Style Check flags fillers, redundancies, clichés and passive voice inline as the writer types. "Its marks show up only
    in Editor and are omitted from Preview and exports." Writers can add their own patterns and exceptions. The help
    page says "What you change is up to you."
  - Focus mode dims everything except the current sentence or paragraph.
- Principles: inline, quiet, editable validation; focus.
- Reinterpretation: the product's banned characters and patterns are marked inline while writing, never shown in preview,
  with a plain explanation on focus. A focus mode for long lessons dims all blocks except the one being written.

### 13. Linear (opinionated defaults)

- URL: https://linear.app/docs/conceptual-model
- Findings: a small set of core objects; each team starts with a default workflow, customisable later; views are lenses
  that organise work without changing it.
- Principles: intelligent defaults, a small conceptual model.
- Reinterpretation: keep the author's mental model to four nouns: course, lesson, block, version. Ship working defaults
  (for example the pass mark of 75 that the current branch already prefills) and fold the rest away.

### 14. Easygenerator (authoring for subject matter experts)

- URLs: https://help.easygenerator.com/articles/677415-create-a-course and (search result) https://help.easygenerator.com/collaboration/review-a-course
- Findings: creating a course is "a four-step process": content (sections or a pages-only structure), settings (design,
  tracking, scoring, certificates, attempts), publish, learner results. "All changes are automatically saved." "You can
  preview your course from any step of the course editor." Reviewers comment through a link without an editor account.
  The help page warns that structure changes while learners are mid-course can lose or misreport progress.
- Principles: a short guided flow for non-designers, preview always available, review separated from editing.
- Reinterpretation: confirms that four or five steps suit this audience. Preview must be one action away from every step.
  The warning about mid-course structure changes is exactly why the product's immutable versions matter.

### 15. Elucidat (best practice templates)

- URL (search result only, site redirected elsewhere): https://support.elucidat.com/hc/en-us/articles/9085718953489
- Findings (search text, vendor material): a set of ready templates with learning design guidance built in, a
  recommendation of which template fits, and inline guidance so subject matter experts do not start from a blank page.
- Principle: start from a proven structure.
- Reinterpretation: the product's course types already act as starting structures. They should stay structure only.

## A2. Principles to adopt

1. **Document-first block editing.** One add control and one typed shortcut to insert blocks; a handle per block for its
   settings and for "change into". Sources: Notion, Tally, Ghost.
2. **Content separated from design, guardrails by construction.** Authors fill slots and choose among designed
   experiences. They never set colour, layout or motion. Sources: Webflow, Canva, Rise.
3. **Faithful preview.** The real learner rendering, at phone and laptop widths, in Arabic and English, one action away
   from every step, returning to the exact place. Sources: Rise, Ghost, Sanity, Easygenerator.
4. **Contextual editing.** Select something in preview to edit it. Sources: Sanity Presentation, Framer on-page editing.
5. **Two-level, inline validation.** Checks appear at the field while writing, in plain words. Only true blockers stop
   publishing. Sources: Sanity, iA Writer.
6. **Draft that saves itself, publish that is deliberate, versions that never change.** Every published version keeps a
   permanent view. Going back means publishing an earlier state as the next version. Sources: Typeform, Framer, Sanity.
7. **Reusable structure without invented text.** Patterns carry empty slots and prompts only. Sources: Rise block
   templates, Figma components, Elucidat.
8. **Motion derived from states.** Authors describe before and after; the product animates. Source: Keynote Magic Move.
9. **Opinionated defaults with folded details.** Sources: Linear, Rise.
10. **Progressive disclosure at most two levels deep.** Source: NN/g (A3).

## A3. Multi-step creation flows and wizards

### Findings

- **NN/g, Wizards** (Raluca Budiu, 2017-06-25), https://www.nngroup.com/articles/wizards/
  - A wizard is "a step-by-step process that allows users to input information in a prescribed order". Use it for novice
    users or infrequent processes. It is weak for repeated tasks, for comparing information across steps, for
    interruptions, and for experts.
  - Label steps descriptively; show the steps and highlight the current one; offer both back and next; let users "exit
    the wizard midway and save state"; keep each step self-sufficient; place help beside the fields; reuse earlier choices
    as defaults.
- **NN/g, Progressive Disclosure** (Jakob Nielsen, 2006-12-03), https://www.nngroup.com/articles/progressive-disclosure/
  - Staged disclosure (wizards) works when steps have little interdependence and becomes problematic when users must
    alternate between steps (paraphrase). Designs beyond two levels "typically have low usability".
- **GOV.UK Question pages**, https://design-system.service.gov.uk/patterns/question-pages/
  - One question per page as the starting point. Headings name what that page asks. The button says "Continue", not
    "Next". A back link on every page. Progress indicators only if users struggle without them.
  - "in most contexts, add '(optional)' to the labels of optional fields" and "Never mark mandatory fields with asterisks."
- **GOV.UK Complete multiple tasks**, https://design-system.service.gov.uk/patterns/complete-multiple-tasks/ and
  **Task list component**, https://design-system.service.gov.uk/components/task-list/
  - For longer transactions completed over several sessions. Show the task page at the start and at the start of every
    returning session. Task names start with a verb. Start with the fewest statuses (Completed and Incomplete); use
    "Cannot start yet" only when another task must come first. Let users complete tasks in any order where possible.
  - Research: some users clicked statuses thinking they were buttons, which led to whole-row links; uppercase statuses
    were harder to read.
- **GOV.UK Check answers**, https://design-system.service.gov.uk/patterns/check-answers/
  - One check page before the final action. A change link per section; after a change, "Continue" returns to the check
    page and the page looks as it did. The final button names the action.
- **GOV.UK Start using a service**, https://design-system.service.gov.uk/patterns/start-using-a-service/
  - Before starting, tell people what the task does, roughly how long it takes and what they will need.
- **USWDS Step indicator**, https://designsystem.digital.gov/components/step-indicator/
  - Use for three or more high-level steps. Do not use when the number of steps changes with input or for nonlinear
    processes. "Use short or single-word labels." The indicator is not navigation on its own; pair it with back and next.
    Each step needs a heading with a "[step] of [total]" counter. Mark the current step with `aria-current`.
- **USWDS Complete a complex form, progress easily**, https://designsystem.digital.gov/patterns/complete-a-complex-form/progress-easily/
  - Break questions into small, meaningful chunks; allow people to "save and resume long and potentially stress-inducing
    forms" and "tell them so up front".
- **Saving models** (search results): Primer advises not mixing explicit and automatic save on one page or form,
  https://primer.style/ui-patterns/saving ; a GOV.UK One Login recommendation returns users to the task list after saving,
  https://sign-in.service.gov.uk/documentation/design-recommendations/save-progress
- **Required fields** conflict: NN/g recommends marking every required field, typically with an asterisk,
  https://www.nngroup.com/articles/required-fields/ (2019-06-16). GOV.UK says never use asterisks and mark optional
  fields instead.

### Inferences for this product

- A course is created rarely by each author, by novices, so a short guided flow fits (NN/g). But writing lessons is
  interdependent work with going back and forth, which NN/g says staged disclosure handles badly. So the five steps
  should behave like a task list that never locks (GOV.UK), with the step indicator as orientation, not a gate.
- Asterisks and the GOV.UK "(optional)" suffix both use symbols the product bans. The cleanest answer is structural: put
  only required fields on the face of a step and fold optional details behind one plainly named disclosure. Where a label
  must say it, use the word optional as a separate small tag, styled not punctuated.
- Primer's warning matters because the Creation Center saves through server operations: pick automatic saving
  everywhere and show one quiet saved state. Never add a Save button beside autosave.

## A4. Recommendation: what the five creation steps should hold

The count of five is fixed. The current branch (commit 72c473b, observed in the repository) already uses five steps:
the course, lessons, completion and passing, review and preview, publish and share. The research supports that shape.
These are the refinements I recommend, with sources.

| Step | Short label | What it holds | Required on its face | Folded or defaulted |
|---|---|---|---|---|
| 1 | The course | Name and goal, phrased as what employees will be able to do. Choice of starting structure (course type) | Name and goal in Arabic | English name and goal (needed before publishing, checked in step 4), audience, cover (generated artwork by default), estimated time (computed from content, inference) |
| 2 | Lessons | Outline and lesson editor in one workspace: add, reorder, write blocks, attach sources where a fact is written, choose a designed experience for a lesson | At least one lesson with content | Experience choice, block settings, saved patterns |
| 3 | Practice and passing | Which questions count, the completion rule, the pass mark | One decision when questions count | Pass mark prefilled at 75, per-activity table folded |
| 4 | Review | A check-answers summary with change links that return here; faithful preview at phone and laptop widths in both languages; the six review checks; every open problem with a link to its exact place | Owner confirms the six checks | Nothing hidden: this step only shows |
| 5 | Publish | What changes for employees compared with the last version, who will see it, a button that names the action (for example publish version 3), then sharing on the same page | Confirmation | Version note |

Rules for the whole flow:

1. **Return to the overview, not to step 1.** Opening a draft shows the five steps with what is left in each (GOV.UK task
   list), and the author continues where work remains.
2. **Never lock a step.** Steps that are not yet possible say "later", never an error (the current code already does
   this). A step indicator with a heading and an "X of 5" counter orients; back and continue move (USWDS, GOV.UK).
3. **Name steps with short nouns** in Arabic and English, no punctuation (USWDS short labels, NN/g descriptive labels).
4. **Only essentials on the face.** Step 1 needs two fields. Everything else has a working default or is folded once, never
   twice (NN/g two-level limit).
5. **Say up front that work saves itself**, then show one quiet saved state (USWDS, Primer).
6. **Preview is one action from every step** and returns to the same place (Easygenerator, Rise).
7. **Problems appear where they are fixed**, inline at the field while writing, and are gathered in step 4 with links
   (Sanity, iA Writer, GOV.UK check answers).
8. **Publishing names what happens** and is followed by sharing on the same page (GOV.UK check answers, Ghost).

---

# Part B. Motion and graphics technology evaluation

## B1. The CSP rules that decide compatibility

The product's policy allows `script-src 'self'` and `style-src 'self'` only.

- **Findings (MDN style-src)**, https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/style-src
  - Without `'unsafe-inline'`, inline `style` attributes are blocked, and so are styles set through
    `setAttribute("style", ...)` and through `element.style.cssText`.
  - "styles properties that are set directly on the element's style property will not be blocked", for example
    `element.style.display = "none"`. Inference: `element.style.setProperty("--x", value)` falls in the same allowed
    class; the existing `journey.js` already sets a custom property this way.
- **Findings (MDN script-src)**, https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/script-src
  - Without `'unsafe-eval'`, `eval()`, `Function()` and string arguments to timers are blocked.
  - Without `'wasm-unsafe-eval'`, "WebAssembly is blocked from loading and executing on the page".
- **Finding (Firefox bug 1459872, open, status NEW)**, https://bugzilla.mozilla.org/show_bug.cgi?id=1459872
  - Under `style-src 'self'`, SVG SMIL `<animate>` of `fill`, `stroke`, `stroke-width` and `stroke-dasharray` is blocked in
    Firefox; `<animateTransform>` is not. A commenter reports no workaround without `'unsafe-inline'`.
- **Finding (Safari repro)**, https://gist.github.com/CGamesPlay/f1bc9608a519cf0dc0fe37f886e859dd
  - `Animation.commitStyles()` triggers a CSP violation in Safari under `style-src-attr 'self'`. The `element.animate()`
    call itself runs.
- **Finding (Svelte)**, https://github.com/sveltejs/svelte/issues/6662
  - Svelte transitions injected inline styles and needed `'unsafe-inline'`. The issue was closed on 2024-11-01 as "Fixed in
    Svelte 5 via using the web animations API". The thread does not include a formal strict-CSP test.

**Consequence:** anything that needs WebAssembly would require adding `'wasm-unsafe-eval'` to the policy. Anything that
uses `eval` would require `'unsafe-eval'`. Anything that writes style attributes or `cssText` would require
`'unsafe-inline'` for styles. SMIL colour or stroke animation is unreliable under this policy in Firefox.

## B2. Summary matrix

| Technology | Support (source, date) | Licence | CSP without unsafe-eval and unsafe-inline styles | Size cost | Reduced motion | Low-end phones | Fallback |
|---|---|---|---|---|---|---|---|
| CSS transitions and keyframes | Widely available since 2018-03-30 | Platform | Compatible when rules live in a stylesheet | Zero | Media query in CSS | Good when limited to transform and opacity | Instant state change |
| `@starting-style`, `@property`, `linear()` | Newly available 2024-08-06, newly available 2024-07-09, widely available 2026-06-11 | Platform | Compatible | Zero | Media query | Good | Ignored by older browsers |
| CSS scroll-driven animations | Newly available 2026-10-27 (Chrome 115, Safari 26, Firefox 159) | Platform | Compatible | Zero | Media query | Can run off the main thread | `@supports` guard, static result |
| View Transitions, same-document | Newly available 2025-10-14 (Chrome 111, Safari 18, Firefox 144) | Platform | Compatible (DOM API plus stylesheet) | Zero | UA default becomes a cross-fade (CSSWG resolution); author can set none | Snapshots, inference: test on low memory | Feature detect, update without animation |
| View Transitions, cross-document | Newly available 2026-12-08 (Chrome 126, Safari 18.2, Firefox 162) | Platform | Compatible (pure CSS opt-in) | Zero | As above | Skipped after 4 s in Chrome | Ordinary navigation (inference from opt-in model) |
| Web Animations API | Widely available since 2023-03-16 | Platform | Compatible; avoid `commitStyles()` (Safari) | Zero | Manual via `matchMedia` | Good for transform and opacity | Set final state directly |
| SVG with CSS stroke drawing | SVG and CSS animations widely available | Platform | Compatible with CSS; SMIL stroke or fill animation blocked in Firefox | Zero | Media query | Good for small drawings | Show the finished drawing |
| Canvas 2D | Universal; OffscreenCanvas widely available since 2025-09-27 | Platform | Compatible | Code only | Must be coded | Main-thread drawing every frame | Fallback content inside the element |
| WebGL and Three.js | WebGL2 widely available since 2024-03-20 | Three.js MIT | Inference: compatible (shader compilation is not JS eval); untested | Very large (B3) | Must be coded | GPU and battery heavy (inference) | Static image |
| GSAP 3.15.1 | Library | Proprietary Webflow licence, free | Inference: core sets CSSOM style properties (allowed); untested; plugins that build markup may not be | gsap.min.js 73,357 bytes plus plugins | Opt-in via `gsap.matchMedia()` | Good | Library-dependent |
| Rive web runtime | Library plus WASM | Runtime MIT; editor commercial, free exports show a splash screen | Needs `'wasm-unsafe-eval'` | canvas-lite: rive.js 515,280 plus rive.wasm 939,774 bytes | Not in FAQ; must be coded | Canvas rendering | Static image |
| lottie-web 5.13.0 | Library | MIT | Full build contains `eval`; light build reportedly not (unofficial) | lottie.min.js 305,704; lottie_light.min.js 168,394 bytes | Must be coded | SVG or canvas rendering on main thread | Static image |
| dotLottie web 0.85.0 | Library plus WASM | MIT | Needs WebAssembly (`'wasm-unsafe-eval'`); fetches WASM from a CDN unless self-hosted | index.js 167,628; worker 78,460; WASM about 1.22 MB | Not documented | Software renderer can saturate a core | Static image |

## B3. Details per technology

### CSS transitions and keyframes

- Support: CSS animations widely available since 2018-03-30, Chrome 43, Firefox 16, Safari 9.
  https://web-platform-dx.github.io/web-features-explorer/features/animations-css/
- Related modern pieces:
  - `@starting-style` (entry animations from `display: none`, dialogs, popovers): newly available 2024-08-06, Chrome 117,
    Firefox 129, Safari 17.5. https://web-platform-dx.github.io/web-features-explorer/features/starting-style/
  - `@property` registered custom properties (animatable custom properties, such as an angle for a sweep): newly available
    2024-07-09, Chrome 85, Firefox 128, Safari 16.4. https://web-platform-dx.github.io/web-features-explorer/features/registered-custom-properties/
  - `linear()` easing (spring-like and bounce curves in pure CSS): widely available since 2026-06-11, Chrome 113,
    Firefox 112, Safari 17.2. https://web-platform-dx.github.io/web-features-explorer/features/linear-easing/
- Performance finding (web.dev): "Where possible, restrict animations to `opacity` and `transform`". In its test, animating
  `top` and `left` dropped 50 percent of frames versus 1 percent with `transform`. Use `will-change` sparingly and only on
  a measured problem. https://web.dev/articles/animations-guide
- CSP: compatible when rules are in a `'self'` stylesheet and JavaScript only toggles classes or sets CSSOM properties.
- Reduced motion: `@media (prefers-reduced-motion: ...)`, widely available since 2022-07-15.
  https://web-platform-dx.github.io/web-features-explorer/features/prefers-reduced-motion/

### CSS scroll-driven animations

- Support: Baseline newly available since 2026-10-27. Chrome 115 (2023-07-18), Edge 115, Safari 26 (2025-09-15),
  Firefox 159 (2026-10-27). https://web-platform-dx.github.io/web-features-explorer/features/scroll-driven-animations
- What it is (Chrome docs): an animation "linked to the scroll position of a scroll container", using `scroll()` or
  `view()` timelines through `animation-timeline`. The docs say declarative timelines can run "off the main thread" and
  recommend animating `transform`. https://developer.chrome.com/docs/css-ui/scroll-driven-animations
- Secondary source only: Firefox needs a non-zero `animation-duration` on a scroll timeline (reported in coverage of the
  Firefox 159 release, https://infoq.com/news/2026/12/firefox-159-scroll-animations). Not verified on MDN.
- Accessibility: WCAG 2.3.3 names parallax driven by scrolling as a vestibular trigger (see C2).
- Fallback: wrap in `@supports (animation-timeline: view())`; without it the element shows its finished state.

### View Transitions API

- Same-document: Baseline newly available since 2025-10-14. Chrome 111, Safari 18, Firefox 144.
  https://web-platform-dx.github.io/web-features-explorer/features/view-transitions
- Cross-document (multi-page apps): Baseline newly available since 2026-12-08. Chrome 126 (2024-06-11), Safari 18.2
  (2024-12-11), Firefox 162 (2026-12-08). https://web-platform-dx.github.io/web-features-explorer/features/cross-document-view-transitions
  - Note: a search summary and an older Chrome page still described Firefox as unsupported. The web-features data above is
    the current source.
- Chrome docs, https://developer.chrome.com/docs/web-platform/view-transitions/cross-document
  - Both pages opt in with `@view-transition { navigation: auto; }`. Same-origin only. No JavaScript call is needed.
  - `pageswap` and `pagereveal` events allow adjusting names or skipping.
  - Avoid `blocking="render"` unless its cost is measured.
  - If navigation takes "more than four seconds in Chrome's case", the transition is skipped with a `TimeoutError`.
    Inference: on the small home upload link, slow navigations simply lose the animation, which is a graceful failure.
- MDN, https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API/Using
  - Default is a cross-fade; position and size changes animate smoothly.
  - Feature detection: if `document.startViewTransition` is missing, update the DOM without animation.
  - Each `view-transition-name` must be unique at a time, otherwise the transition is skipped.
- Reduced motion
  - CSS Working Group resolution, 2024-09-24: "RESOLVED: in cases of prefers-reduced-motion the UA stylesheet will define
    a cross-fade animation by default," without size or position animation.
    https://lists.w3.org/Archives/Public/public-css-archive/2024Sep/0857.html
  - Chrome's guide disables all view transition pseudo-element animations under `prefers-reduced-motion: reduce` with
    `animation: none !important`. https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/group-element-transitions
- CSP: compatible. The API is a DOM call plus pseudo-elements styled from the stylesheet.

### Web Animations API

- Support: widely available since 2023-03-16. Chrome 84, Firefox 75, Safari 14.
  https://web-platform-dx.github.io/web-features-explorer/features/web-animations
- CSP: `element.animate()` runs under a strict style policy (Safari repro, Svelte 5). Avoid `commitStyles()` because of the
  Safari violation; instead, on `finished`, set the end state with a class.
- Reduced motion: not automatic. web.dev recommends listening to `matchMedia('(prefers-reduced-motion: reduce)')` change
  events and stopping or restarting animations. https://web.dev/articles/prefers-reduced-motion
- Strengths: interruptible, reversible, promise-based `finished`, can share timing tokens with CSS. Good for reorder
  animations and for orchestrating several elements.

### SVG, including stroke drawing

- Technique (MDN): set `pathLength="1"` on the shape so dash values are measured in that unit, then animate
  `stroke-dashoffset` from 1 to 0 with `stroke-dasharray: 1`, without knowing the real length. The CSS `path-length`
  property takes priority if both are set. https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/pathLength
- CSP: drive it with CSS keyframes or WAAPI. Do not use SMIL `<animate>` for stroke or fill, which Firefox blocks under
  this policy (B1). Inference: SVG presentation attributes such as `fill` are attributes, not the `style` attribute, and
  are not blocked; inline `style="..."` inside SVG markup is blocked like any style attribute.
- Reduced motion: show the finished drawing.

### Canvas 2D

- Accessibility (MDN): canvas "must be made accessible by providing fallback text"; fallback content goes inside the element;
  a purely decorative canvas can use `role="presentation"`.
  https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API/Tutorial/Basic_usage
- OffscreenCanvas (render in a worker): widely available since 2025-09-27.
  https://web-platform-dx.github.io/web-features-explorer/features/offscreen-canvas/
- Inference: every frame is JavaScript drawing, so reduced motion, pausing and resizing are all hand-written. Useful only for
  a specific generative moment the DOM cannot do.

### WebGL and Three.js

- WebGL2 widely available since 2024-03-20. https://web-platform-dx.github.io/web-features-explorer/features/webgl2/
- Three.js licence: MIT, copyright the three.js authors 2010 to 2026. https://github.com/mrdoob/three.js/blob/dev/LICENSE
- Size: version 0.188.0 ships `build/three.module.js` at 675,006 bytes plus `build/three.core.js` at 1,500,994 bytes,
  unminified (https://data.jsdelivr.com/v1/packages/npm/three@0.188.0?structure=flat). A three.js forum answer cites about
  600 KB minified and 150 KB gzipped for the r143 entry point without tree shaking.
  https://discourse.threejs.org/t/three-js-file-size-when-importing-via-npm-and-bundling-with-webpack/8904
- Inference: canvas content needs fallback text; GPU work drains battery on low-end phones; nothing in the product needs 3D.

### GSAP

- Version 3.15.1 (jsDelivr resolved on 2026-12-25). Minified sizes: `gsap.min.js` 73,357 bytes, `ScrollTrigger.min.js`
  44,683, `DrawSVGPlugin.min.js` 4,351, `MorphSVGPlugin.min.js` 21,195, `SplitText.min.js` 7,955, `Flip.min.js` 25,596.
  https://data.jsdelivr.com/v1/packages/npm/gsap@3.15.1?structure=flat
- Licence findings, https://gsap.com/standard-license/ (effective 2025-04-30, last modified 2025-05-30, copyright Webflow)
  - Free for everyone, including commercial use. All plugins formerly for members only, named as SplitText and MorphSVG
    among others, are included at no charge.
  - Intellectual property remains "the exclusive property of Webflow"; the licence is non-exclusive.
  - Prohibited Uses: "any implementation and/or use of GSAP Products in tools that allow users to build visual animations
    without code" that "encourages, induces, or materially assists in creating a solution that competes with Webflow's"
    visual animation building capabilities. Competitive Products: software that lets users "create, edit, or manage
    animations" through "a visual interface or builder similar to Webflow".
  - "Webflow reserves the right to update or modify this GSAP License at any time". Webflow may terminate for
    non-compliance, after which all copies must be destroyed.
  - The page does not describe the licence as open source.
- Inference on fit: the Creation Center contains a visual designer in which non-technical people assemble lesson
  experiences. If GSAP powered motion configured there, the product would sit uncomfortably near the Prohibited Uses
  wording, even though it is internal and not a competitor. Combined with a licence that the owner can change at any time,
  this is a poor dependency for a long-lived product that has no need for it.
- CSP (inference, untested): the core engine writes individual CSSOM style properties, which MDN says are allowed. Plugins
  that generate markup, such as text splitting, are where style attributes could appear. A Report-Only test would be needed.
- Reduced motion: opt-in through `gsap.matchMedia()` with a `(prefers-reduced-motion: reduce)` branch; nothing automatic.
  https://gsap.com/docs/v3/GSAP/gsap.matchMedia()/

### Rive

- Runtime licence: MIT, "Copyright (c) 2020-2021 Rive". https://github.com/rive-app/rive-wasm/blob/master/LICENSE
- Pricing page: "The Rive runtimes are open source under the MIT license". Free plan includes the editor and .riv exports,
  but "Free exports play a Rive splash screen". Paid plans start at 9 USD per seat per month. https://rive.app/pricing
- CSP: the Rive FAQ says Emscripten-generated code can conflict with a policy that blocks `unsafe-eval`, and points to
  `wasm-unsafe-eval` as "a better solution than allowing any unsafe evaluation of JS". https://rive.app/docs/runtimes/web/faq
  So the product policy would have to add `'wasm-unsafe-eval'`.
- Size: `@rive-app/canvas-lite` 2.61.0 ships `rive.js` 515,280 bytes and `rive.wasm` 939,774 bytes.
  https://data.jsdelivr.com/v1/packages/npm/@rive-app/canvas-lite@2.61.0?structure=flat (the FAQ notes the WASM grew in v2
  when a text engine was added, and recommends canvas-lite as the smaller package).
- Reduced motion: not mentioned in the FAQ. The package listing includes accessibility overlay type files, so some
  semantics support exists, but I did not verify its behaviour.
- Inference: about 1.4 MB of uncompressed runtime before any artwork, a policy change, and a paid editor seat to remove the
  splash. Not justified for this product.

### Lottie (lottie-web and dotLottie)

- lottie-web licence: MIT, "Copyright (c) 2015 Bodymovin". https://github.com/airbnb/lottie-web/blob/master/LICENSE.md
- lottie-web version 5.13.0 (jsDelivr resolved on 2026-12-25). Minified sizes: `lottie.min.js` 305,704 bytes,
  `lottie_svg.min.js` 242,630, `lottie_light.min.js` 168,394. https://data.jsdelivr.com/v1/packages/npm/lottie-web@5.13.0?structure=flat
- `eval`: GitHub issue 2927 (opened 2023-01-30) reports `eval` in `build/player/lottie.js`. Users report that `lottie_light`
  avoids the warning; no maintainer has replied through May 2026. https://github.com/airbnb/lottie-web/issues/2927
  Lottie files can embed expressions, and executing malicious expressions can lead to cross-site scripting (search result
  citing https://docs.lottiefiles.com/en/tools/relottie/ecosystem/security).
- dotLottie web licence: MIT. Core is Rust and WASM using the ThorVG renderer, with an optional worker and OffscreenCanvas,
  plus WebGL and WebGPU renderers. https://raw.githubusercontent.com/LottieFiles/dotlottie-web/main/README.md
- dotLottie CSP guide (edited 2025-09-04): WASM is fetched by default from
  `https://cdn.jsdelivr.net/npm/@lottiefiles/dotlottie-web@{version}/dist/dotlottie-player.wasm` with unpkg as backup;
  self-hosting needs `setWasmUrl`; the guide notes compilation is blocked without `'unsafe-eval'` and asks readers to check
  whether `'wasm-unsafe-eval'` is needed. https://github.com/LottieFiles/dotlottie-web/wiki/CSP-and-WASM-Self%E2%80%90Hosting-Guide
  Per MDN (B1), WebAssembly does need `'wasm-unsafe-eval'` under this policy.
- dotLottie version 0.85.0 sizes: `dist/index.js` 167,628 bytes, `dist/dotlottie.worker.js` 78,460, `dotlottie-player.wasm`
  1,222,184 (WebGL build 1,358,172). https://data.jsdelivr.com/v1/packages/npm/@lottiefiles/dotlottie-web@0.85.0?structure=flat
- Performance: LottieFiles itself says CPU rasterisation struggles with many animations, matte layers, or interfaces already
  under frame pressure (paraphrase), and one matte layer can push a mid-range core to 100 percent (post dated 2026-05-08).
  https://lottiefiles.com/blog/working-with-lottie-animations/hardware-accelerated-lottie-on-the-web-dotlottie-web-now-ships-webgl-webgpu
- Inference: both Lottie paths need an After Effects or similar production pipeline, add 170 KB to 1.4 MB, and either
  `eval` or WebAssembly. Not justified.

### Other: Motion (formerly Framer Motion)

- MIT licensed. https://github.com/motiondivision/motion
- Vanilla `animate()` is 22 KB in hybrid form; `motion/mini` is 3.2 KB and animates with native browser APIs (WAAPI).
  The docs do not mention reduced motion or CSP. https://motion.dev/docs/animate
- Inference: the smallest acceptable library if hand-written WAAPI ever becomes tedious. Not needed now.

## B4. Recommendation: the smallest stack for purposeful motion

**Use only the platform. Add no animation library and no runtime.**

| Layer | Use it for | Notes |
|---|---|---|
| CSS transitions and keyframes, with `@starting-style`, `@property` and `linear()` | Feedback, state changes, entering and leaving elements, the course card filling | Everything in `'self'` stylesheets; JavaScript only toggles classes or sets CSSOM custom properties |
| View Transitions, cross-document | Continuity between server-rendered pages (a course opening from the library) | Pure CSS opt-in, now Baseline in all engines; degrades to ordinary navigation |
| View Transitions, same-document | State changes inside the Creation Center single page app and inside lesson experiences (the improving draft, reordering) | Feature detect; unique names; cross-fade or none under reduced motion |
| Web Animations API | The few moments that need orchestration or interruption | Never `commitStyles()`; finish by setting a class |
| CSS scroll-driven animations | Decorative reveals tied to the reader's own scroll | Behind `@supports`; off under reduced motion; never carries information |
| SVG with CSS stroke drawing | Line drawings drawing themselves | `pathLength="1"`; no SMIL |

Excluded, with reasons:

- **GSAP**: proprietary licence the owner can change, Prohibited Uses wording close to a visual lesson designer, and
  73 KB or more for what the platform already does.
- **Rive and dotLottie**: require adding `'wasm-unsafe-eval'` to the policy; about 1.2 to 1.4 MB of runtime; Rive's free
  exports show a splash screen; dotLottie fetches from a CDN by default.
- **lottie-web**: full build uses `eval`; even the light build is 168 KB; content needs an animation production pipeline.
- **Three.js and WebGL**: very large, GPU heavy on low-end phones, inaccessible without fallback, and nothing needs 3D.
- **Canvas 2D**: allowed, but keep it for a specific generative moment only, with fallback content.

Why this is right for this product:

1. Zero added bytes on a home upload link and zero policy changes.
2. All of it is Baseline: cross-document view transitions became Baseline on 2026-12-08 and scroll-driven animations on
   2026-10-27, so the last engine gaps closed within the past three months.
3. Every piece degrades to a correct, static result, so motion is never required for meaning.
4. Motion stays derived from states (Keynote principle). Authors never animate, which keeps the visual designer a content
   tool rather than an animation builder.
5. Reduced motion is one media query and one in-app preference applied in one place.

---

# Part C. Motion design guidance

## C1. Findings from design systems

### IBM Carbon, https://carbondesignsystem.com/elements/motion/overview/

- Two styles. Productive motion is "subtle and out of the way" for tasks; expressive motion is for "occasional, important
  moments".
- Durations: fast-01 70 ms (micro-interactions), fast-02 110 ms (fades), moderate-01 150 ms (small expansions),
  moderate-02 240 ms (expansion, toasts), slow-01 400 ms (large expansion), slow-02 700 ms (background dimming). Larger
  distance or scale takes longer.
- Easing, productive: standard `cubic-bezier(0.2, 0, 0.38, 0.9)`, entrance `cubic-bezier(0, 0, 0.38, 0.9)`, exit
  `cubic-bezier(0.2, 0, 1, 0.9)`. Expressive: standard `cubic-bezier(0.4, 0.14, 0.3, 1)`, entrance
  `cubic-bezier(0, 0, 0.3, 1)`, exit `cubic-bezier(0.4, 0.14, 1, 1)`.
- Principles: purposeful, responsive, meticulous, unobtrusive (if users notice it often, reduce or remove it), adaptive.

### Material 3, from https://github.com/material-components/material-components-android/blob/master/docs/theming/Motion.md

- Easing: standard `cubic-bezier(0.2, 0, 0, 1)`; standard decelerate `cubic-bezier(0, 0, 0, 1)` for entering; standard
  accelerate `cubic-bezier(0.3, 0, 1, 1)` for exiting; emphasized decelerate `cubic-bezier(0.05, 0.7, 0.1, 1)`; emphasized
  accelerate `cubic-bezier(0.3, 0, 0.8, 0.15)`; linear for simple non-stylised motion.
- Durations: short 50 to 200 ms, medium 250 to 400 ms, long 450 to 600 ms, extra long 700 to 1000 ms, in 50 ms steps.
  Duration grows with the area or distance travelled.
- Material 3 Expressive adds spring-based motion tokens split into spatial and effects springs (third-party and Google
  codelab sources via search; official spec page not loadable): https://codelabs.developers.google.com/codelabs/mdc-102-objc

### Apple Human Interface Guidelines, https://developer.apple.com/tutorials/data/design/human-interface-guidelines/motion.json

- "Add motion purposefully, supporting the experience without overshadowing it." Gratuitous animation "can distract people
  and may make them feel disconnected or physically uncomfortable".
- "Aim for brevity and precision in feedback animations." "generally avoid adding motion to UI interactions that occur
  frequently."
- "Let people cancel motion"; do not make people wait for an animation, especially one they see repeatedly.
- "Make motion optional"; do not use it as the only way to communicate important information.
- Right to left, https://developer.apple.com/tutorials/data/design/human-interface-guidelines/right-to-left.json:
  "Flip controls that show progress from one value to another"; flip navigation in a fixed order; flip icons that show
  forward or backward motion; do not flip universal marks such as the checkmark, or real-world objects such as clocks.

### Microsoft Fluent 2, https://fluent2.microsoft.design/motion

- Principles: functional, natural, consistent, appealing. No numeric durations or curves on the page.
- Larger elements get more time; linear easing mainly for rotation.
- Top-level navigation uses a quick fade rather than sliding large surfaces.
- Choreography: stagger with short offsets; do not stagger very large groups; important elements move more prominently.
- Accessibility: provide a no-motion setting, keep motion to the focused element, avoid flashes, and convey information
  that animation shows through alternatives such as ARIA live regions.

### Nielsen Norman Group

- Durations (Page Laubheimer, 2020-02-09), https://www.nngroup.com/articles/animation-duration/: simple feedback about
  100 ms; larger changes 200 to 300 ms; "In most cases, a range of 100–400 ms is appropriate"; beyond about 500 ms
  animations feel like a drag. Entering can be slightly longer than exiting (about 300 ms in, 200 to 250 ms out). Ease-out
  for entering, ease-in for exiting, avoid linear.
- Purpose (2020-01-12), https://www.nngroup.com/articles/animation-purpose-ux/: feedback, state change, navigation and
  spatial metaphors as a "supplemental cue", preventing disorientation, signifiers. Cautions: motion distracts;
  animations that fill waiting time frustrate; decorative delight wears thin; motion used to create urgency is a dark
  pattern. "Animation in UX must be unobtrusive, brief, and subtle."

## C2. Accessibility guidance (WCAG 2.2)

- **2.3.3 Animation from Interactions (AAA)**: "Motion animation triggered by interaction can be disabled, unless the
  animation is essential". Motion animation excludes colour, blur and opacity changes unless they change perceived size,
  shape or position. Sufficient techniques include C39 (CSS `prefers-reduced-motion`), SCR40 (the same query in
  JavaScript) and allowing users to set a preference that prevents animation. Examples include parallax with a global
  off control. https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
- **2.2.2 Pause, Stop, Hide (A)**: moving, blinking or scrolling content that starts automatically, lasts more than five
  seconds and sits beside other content needs a way to pause, stop or hide it.
  https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html
- **2.3.1 Three Flashes or Below Threshold (A)**: nothing flashes more than three times in any one second, or the flash is
  below the thresholds. https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- **C39**, https://www.w3.org/WAI/WCAG22/Techniques/css/C39: wrap motion in `prefers-reduced-motion: reduce` to disable it,
  or apply motion only under `no-preference`.
- **web.dev**, https://web.dev/articles/prefers-reduced-motion: `reduce` asks interfaces to minimise movement "preferably
  to the point where all non-essential movement is removed"; for some people with vestibular disorders, reducing
  animation "is a medical necessity". Recommends the `no-preference` opt-in pattern and listening for preference changes
  in JavaScript.

## C3. Recommendation: motion rules for this product

### What motion should communicate

| Job | Example in this product | Motion |
|---|---|---|
| Feedback | A block was added, an answer was chosen | Quick, small, at the point of action |
| State change | Draft saved, a review check passed, a step done | A short change of fill or a cross-fade, no travel |
| Spatial continuity | A course opening from the library, preview returning to the editor at the same block | View transition of the shared element |
| Causality | The improving draft moving from weak to strong | Same-document view transition between two authored states |
| Progress | The course card filling lesson by lesson | Fill from the side the language reads (flip in RTL, Apple HIG) |

### Tokens (synthesised from Carbon, Material 3 and NN/g)

| Token | Value | Used for | Basis |
|---|---|---|---|
| quick | 120 ms | Press feedback, toggles, focus, small fades | Carbon fast-02 110 ms; NN/g about 100 ms |
| base | 220 ms | Popovers, small expansions, block insert and remove | Carbon moderate-02 240 ms; NN/g 200 to 300 ms |
| calm | 360 ms | Page and view transitions, large container changes | Carbon slow-01 400 ms; Material medium 250 to 400 ms |
| exit | about three quarters of the matching entrance | Leaving elements | NN/g 300 ms in, 200 to 250 ms out |
| ceiling | 500 ms | Nothing repeated may exceed it; a once-per-visit identity moment may | NN/g beyond about 500 ms feels slow |
| enter curve | `cubic-bezier(0, 0, 0.38, 0.9)` | Entering | Carbon productive entrance; NN/g ease-out |
| exit curve | `cubic-bezier(0.2, 0, 1, 0.9)` | Leaving | Carbon productive exit; NN/g ease-in |
| move curve | `cubic-bezier(0.2, 0, 0, 1)` | On-screen moves | Material 3 standard |
| linear | `linear` | Only progress tied to scroll or to real time | Material linear; Fluent rotation |

Inference: these sit close to the existing motion system (three speeds, two curves, noted in `docs/academy/16-signature-motion.md`),
so adopting them is a tuning, not a rewrite.

### Choreography

- One thing moves at a time where possible; related items move together (Fluent hierarchy, NN/g overuse caution).
- Stagger only short lists, with short offsets; never stagger long lists (Fluent).
- Direction follows reading direction: forward is leftward in Arabic and rightward in English; progress fills flip; the
  checkmark and real-world objects do not flip (Apple HIG right to left).
- Never make anyone wait for motion: content and controls are usable from the first frame (Apple HIG).

### When to use no motion

- When the operating system asks for reduced motion, or the person chose less motion in the product (WCAG 2.3.3
  techniques). Under reduced motion, view transitions become a cross-fade or nothing (CSSWG default, Chrome guide).
- For actions repeated many times while writing: typing, autosave, moving between fields (Apple HIG frequent interactions).
  The saved state changes as text, not as an animation.
- For wrong answers and errors: no shaking; the message appears in place (existing practice, NN/g distraction caution).
- Anything that would loop more than five seconds beside other content (WCAG 2.2.2): avoid loops entirely.
- Anything that flashes (WCAG 2.3.1).
- To fill waiting time or to decorate without a job (NN/g).
- In the editor's own chrome. Inference: the Creation Center is a productive tool in Carbon's sense; keep expressive
  motion for the employee experience and for rare moments such as publishing.

### Implementation rules under the product CSP

1. All motion is written in `'self'` stylesheets. JavaScript toggles classes, sets CSSOM custom properties, calls
   `document.startViewTransition`, or calls `element.animate`.
2. Never write `style` attributes, `cssText` or inline `<style>`; never use SMIL for stroke or fill; never call
   `commitStyles()`.
3. Default static, motion opt-in: put motion inside `@media (prefers-reduced-motion: no-preference)` and inside the
   in-product preference class, so older browsers and people who asked for less get the static result (C39, web.dev).
4. Animate only `transform` and `opacity` unless a measured case needs more (web.dev).
5. Guard scroll-driven effects with `@supports` and keep them decorative.
6. Test each moment in Chrome, Safari and Firefox with the production CSP in Report-Only first, at a 390 px phone width.

---

## Appendix. All sources

Authoring
- https://www.articulate.com/360/rise
- https://www.articulatesupport.com/article/Rise-360-Preview-Content
- https://www.articulatesupport.com/article/Rise-Creating-Sharing-and-Reusing-Block-Templates (search result)
- https://www.notion.com/help/writing-and-editing-basics
- https://www.notion.com/help/duplicate-delete-and-restore-content (search result)
- https://www.framer.com/help/articles/on-page-editing/
- https://www.framer.com/help/articles/staging-and-versions/
- https://help.webflow.com/hc/en-us/articles/33961251014931 (search result, page 403)
- https://www.canva.com/help/brand-template-locks/ (search result, page 403)
- https://help.figma.com/hc/en-us/articles/360038662654-Guide-to-components-in-Figma
- https://ghost.org/help/using-the-editor/
- https://ghost.org/help/publishing-content
- https://www.sanity.io/docs/studio/validation
- https://www.sanity.io/docs/content-lake/drafts
- https://www.sanity.io/docs/visual-editing/configuring-the-presentation-tool
- https://help.typeform.com/hc/en-us/articles/360052109711 (search result, page 403)
- https://tally.so/help/create-a-form
- https://support.apple.com/guide/keynote/add-magic-move-transitions-tanff5ae749e/mac
- https://ia.net/writer/support/editor/style-check
- https://ia.net/writer/support/editor/focus-mode
- https://linear.app/docs/conceptual-model
- https://help.easygenerator.com/articles/677415-create-a-course
- https://support.elucidat.com/hc/en-us/articles/9085718953489 (search result, site redirected)

Multi-step flows
- https://www.nngroup.com/articles/wizards/
- https://www.nngroup.com/articles/progressive-disclosure/
- https://www.nngroup.com/articles/required-fields/
- https://design-system.service.gov.uk/patterns/question-pages/
- https://design-system.service.gov.uk/patterns/complete-multiple-tasks/
- https://design-system.service.gov.uk/components/task-list/
- https://design-system.service.gov.uk/patterns/check-answers/
- https://design-system.service.gov.uk/patterns/start-using-a-service/
- https://designsystem.digital.gov/components/step-indicator/
- https://designsystem.digital.gov/patterns/complete-a-complex-form/progress-easily/
- https://primer.style/ui-patterns/saving (search result)
- https://sign-in.service.gov.uk/documentation/design-recommendations/save-progress (search result)

Motion technology
- https://web-platform-dx.github.io/web-features-explorer/features/animations-css/
- https://web-platform-dx.github.io/web-features-explorer/features/starting-style/
- https://web-platform-dx.github.io/web-features-explorer/features/registered-custom-properties/
- https://web-platform-dx.github.io/web-features-explorer/features/linear-easing/
- https://web-platform-dx.github.io/web-features-explorer/features/prefers-reduced-motion/
- https://web-platform-dx.github.io/web-features-explorer/features/scroll-driven-animations
- https://web-platform-dx.github.io/web-features-explorer/features/view-transitions
- https://web-platform-dx.github.io/web-features-explorer/features/cross-document-view-transitions
- https://web-platform-dx.github.io/web-features-explorer/features/web-animations
- https://web-platform-dx.github.io/web-features-explorer/features/webgl2/
- https://web-platform-dx.github.io/web-features-explorer/features/offscreen-canvas/
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/style-src
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/script-src
- https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API/Using
- https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/pathLength
- https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API/Tutorial/Basic_usage
- https://developer.chrome.com/docs/web-platform/view-transitions/cross-document
- https://developer.chrome.com/docs/css-ui/scroll-driven-animations
- https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/group-element-transitions
- https://lists.w3.org/Archives/Public/public-css-archive/2024Sep/0857.html
- https://web.dev/articles/animations-guide
- https://web.dev/articles/prefers-reduced-motion
- https://bugzilla.mozilla.org/show_bug.cgi?id=1459872
- https://gist.github.com/CGamesPlay/f1bc9608a519cf0dc0fe37f886e859dd
- https://github.com/sveltejs/svelte/issues/6662
- https://infoq.com/news/2026/12/firefox-159-scroll-animations (secondary)
- https://gsap.com/standard-license/
- https://gsap.com/docs/v3/GSAP/gsap.matchMedia()/
- https://data.jsdelivr.com/v1/packages/npm/gsap@3.15.1?structure=flat
- https://github.com/rive-app/rive-wasm/blob/master/LICENSE
- https://rive.app/pricing
- https://rive.app/docs/runtimes/web/faq
- https://data.jsdelivr.com/v1/packages/npm/@rive-app/canvas-lite@2.61.0?structure=flat
- https://github.com/airbnb/lottie-web/blob/master/LICENSE.md
- https://github.com/airbnb/lottie-web/issues/2927
- https://data.jsdelivr.com/v1/packages/npm/lottie-web@5.13.0?structure=flat
- https://raw.githubusercontent.com/LottieFiles/dotlottie-web/main/README.md
- https://github.com/LottieFiles/dotlottie-web/wiki/CSP-and-WASM-Self%E2%80%90Hosting-Guide
- https://data.jsdelivr.com/v1/packages/npm/@lottiefiles/dotlottie-web@0.85.0?structure=flat
- https://lottiefiles.com/blog/working-with-lottie-animations/hardware-accelerated-lottie-on-the-web-dotlottie-web-now-ships-webgl-webgpu
- https://github.com/mrdoob/three.js/blob/dev/LICENSE
- https://data.jsdelivr.com/v1/packages/npm/three@0.188.0?structure=flat
- https://discourse.threejs.org/t/three-js-file-size-when-importing-via-npm-and-bundling-with-webpack/8904
- https://github.com/motiondivision/motion
- https://motion.dev/docs/animate

Motion guidance
- https://carbondesignsystem.com/elements/motion/overview/
- https://github.com/material-components/material-components-android/blob/master/docs/theming/Motion.md
- https://codelabs.developers.google.com/codelabs/mdc-102-objc (search result)
- https://developer.apple.com/tutorials/data/design/human-interface-guidelines/motion.json
- https://developer.apple.com/tutorials/data/design/human-interface-guidelines/right-to-left.json
- https://fluent2.microsoft.design/motion
- https://www.nngroup.com/articles/animation-duration/
- https://www.nngroup.com/articles/animation-purpose-ux/
- https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
- https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html
- https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- https://www.w3.org/WAI/WCAG22/Techniques/css/C39
