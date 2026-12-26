# Design references for the creative refoundation

Date 25 December 2026. Research for the art direction of the academy. English working document, not visible product text.

## How this was done

- 27 references across the eight required groups, plus specimen and documentation pages for the five self-hosted fonts.
- Pages were read with a fetch tool (text and structure) and, where layout or behaviour mattered, opened in a real browser. Screenshots were taken and computed styles (font family, size, line height, measure, colours) were read from the live page with the browser's inspector. Those measured values are marked **measured**.
- Font metrics come from the actual font files already in the repository, read with fontTools (`apps/*/fonts/*.ttf`, `static/fonts/*.woff2`). A side-by-side render of the five families was made in a neutral page with the Google Fonts copies of the same families, to check size ratios by eye.
- No queries or requests named the company, the product, any person or any project address. Only generic terms were used. Nothing was downloaded. No forms were filled. Cookie banners were declined where a decline option existed.
- **Limits.** Screenshots show layout, not timing. Motion claims come from published documentation (Carbon) or from controls seen on the page (pause buttons, scrubbers). They are not timing measurements. Where a claim comes from a search result snippet and not from a page I read, it says so.

### Pages that would not load or were not usable

| Page | What happened | What was used instead |
|---|---|---|
| Stripe sign-in (`dashboard.stripe.com/login`) and Stripe Press (`press.stripe.com`) | The browser asked for a site approval and nobody was present to answer. Not retried. | Linear and Vercel sign-in, GOV.UK code and password patterns |
| Cooper Hewitt collection (`cooperhewitt.org/collection/`) | HTTP 404 | Rijksmuseum and Wellcome Collection |
| Vitsoe page on Dieter Rams' principles | HTTP 503, twice | Not used |
| IBM 2x Grid page (`ibm.com/design/language/2x-grid/`) | Too long for the fetch tool | The same grid documented in Carbon |
| GOV.UK typography page (`/styles/typography/`) | HTTP 404 (moved) | `/styles/type-scale/` and `/styles/paragraphs/` |
| CERN design guidelines | Pages read were navigation indexes. Typography and grid rules were not public in what I could open. | CERN physics page observed in the browser. Recorded as limited evidence. |
| Material bidirectionality page | Empty to the fetch tool (client rendered) | Read in the browser |

---

## Part 1. The references

Each entry gives the URL, what I observed, the one principle worth learning, why it works, fit for this academy, and how to reinterpret it without copying.

### Group 1. Engineering and scientific institutions (principle only)

#### 1. IBM Design Language and IBM Plex

- **URLs:** https://www.ibm.com/design/language/typography/typeface/ , https://www.ibm.com/plex/concept/ , https://www.ibm.com/plex/languages/
- **Observed:**
  - The typeface page treats the corporate typeface as being as important as the name or the logo. It says every detail is there for a reason.
  - Plex is one family with four subfamilies (Sans, Mono, Serif, Condensed), eight weights and two styles. Roles are assigned: Sans for interface, Serif for editorial storytelling, Mono for code and specifications.
  - Plex Mono fits every glyph into a 600-unit width, taking its cue from typewriters.
  - The concept page frames the family as a balance between the natural and the engineered, the emotional and the rational.
  - IBM Plex Sans Arabic received a D&AD Pencil in type design in 2020 (typeface page). Its Arabic designers, per Google Fonts, are Khajag Apelian and Wael Morcos, with Bold Monday and Mike Abbink.
  - The Plex microsite navigation is a top bar of numbered sections (`01 Intro`, `02 Concept` … `06 Specs`), with small numerals set above each label (screenshot).
- **Principle:** A type family is an engineered system of roles. Each face has one job, and the job never changes.
- **Why it works:** Precision is felt when the same kind of information always looks the same. A reader learns the system in one page and then reads faster.
- **Fit:** Very high. Plex Sans Arabic and Plex Mono are already self-hosted. The natural and engineered duality maps onto this academy: the lesson is the human page, the interface is the instrument.
- **Reinterpret:** Give Plex Mono one narrow job: measurements and identifiers (lesson counts, minutes, version numbers, dates in records, sign-in codes). It never sets prose. Use numbered section indices only where the number is real data, such as lesson order, not as decoration.

#### 2. ETH Zurich corporate design

- **URLs:** https://ethz.ch/staffnet/en/service/communication/corporate-design/layout.html , https://ethz.ch/en.html (observed in the browser), colour and font pages found by search: https://ethz.ch/services/en/service/communication/corporate-design/farbe.html , https://ethz.ch/services/en/service/communication/corporate-design/font.html
- **Observed:**
  - Layout rules (page read):
    - The image stage must sit inside the layout area. Images that bleed to the page edge are prohibited, with narrow exceptions such as small adverts.
    - White space is named as an important design element. A picture does not have to fill the stage.
    - Only the seven corporate colours plus black are allowed.
    - One typeface, DIN Next, with Arial as the fallback. The two are never mixed in one application (font page, from the search snippet).
    - Ideally no more than two corporate colours are combined (colour page, from the search snippet).
  - Home page (screenshot):
    - A black utility bar, then the wordmark top left and one row of plain text navigation.
    - The 2026 review image is contained inside the margins, not full bleed.
    - Each news item has a photo. A small white notch is cut into the lower start corner of the photo, and it carries an uppercase teal category label (`PERSPECTIVES`, `CIVIL ENGINEERING`). Below it come a bold headline and the date as `15.12.2026`.
    - Square corners and no shadows throughout.
- **Principle:** Restraint written down as rules, then actually enforced: contained images, a capped palette, one family.
- **Why it works:** The rules remove whole classes of decisions. What is left looks deliberate because it is the only option.
- **Fit:** High. The owner's brief asks for exactly this kind of discipline.
- **Reinterpret:**
  - Write our own short rule sheet (see Part 3) and enforce it in tokens and lint, not taste.
  - Take the idea of a brand shape cut into the image, not ETH's label. A caption or category could sit in a notch that echoes the ring's opening. Use it sparingly, on course artworks only.

#### 3. CERN (limited evidence)

- **URLs:** https://design-guidelines.web.cern.ch/node/31 , https://design-guidelines.web.cern.ch/node/47 , https://home.cern/science/physics (screenshot)
- **Observed:**
  - The design guidelines pages I could open were navigation indexes: Logo, Colours, Presentations, Signage, Technical recommendations. They held no typography or grid detail.
  - A search result snippet (not a page I read) says CERN web pages share a base theme and component set for typography, grids and breakpoints, and names Source Sans Pro and Open Sans as web fonts.
  - The physics page has a dark hero filled with a particle event display: glowing tracks on black. It is followed by a large light-weight lead paragraph, then smaller body text.
- **Principle:** One shared base theme serves many sites. The lead paragraph is set larger than the body to give an entry point.
- **Why it works:** A shared base keeps hundreds of pages consistent. A large lead paragraph tells the reader what the page is about before the detail.
- **Fit:** Low to medium. The event-display imagery is exactly the science-fiction look the owner rejects. It is recorded as a pattern to avoid.
- **Reinterpret:** Keep the lead paragraph idea for course and lesson openings. Our real imagery is the company's own approved material, never abstract technology imagery.

### Group 2. Product interfaces and official design systems

#### 4. GOV.UK Design System

- **URLs:**
  - https://design-system.service.gov.uk/styles/type-scale/
  - https://design-system.service.gov.uk/styles/paragraphs/
  - https://design-system.service.gov.uk/patterns/question-pages/
  - https://design-system.service.gov.uk/patterns/confirm-a-phone-number/
  - https://design-system.service.gov.uk/patterns/passwords/
- **Observed:**
  - **Type scale.**
    - Every line height is a multiple of 5 px, which gives a steady vertical rhythm.
    - Body text is 19 px on a 25 px line. Large sizes shrink below 640 px, but 19 and 16 stay the same on every screen.
    - CSS is written in relative units so text scales when zoomed.
    - The lead paragraph is 24 px, used at most once per page. Small text is 16 px, used sparingly.
  - **Question pages.**
    - Start with one question per page. The page heading is the label or legend, so a screen reader hears it once.
    - The button says Continue, not Next, and sits on the start side.
    - Test without a progress indicator first. If one is needed, a simple "Question 3 of 9" is enough.
    - Avoid indicators that list every step and let people jump between them.
    - One service removed a 12-step indicator with no effect on completion rates or times.
  - **Security code.**
    - The page is headed "Check your phone".
    - The input uses `autocomplete="one-time-code"` and `inputmode="numeric"`, and accepts spaces and hyphens.
    - There is a link for people who did not receive the code, which leads to a "Request a new code" page.
    - Error messages are exact: wrong code, expired code (a new code is sent), too few digits, too many digits.
    - Codes expire after 15 minutes. There is a delay after repeated wrong entries.
  - **Passwords.** Let users paste. Never reveal whether the username or the password was wrong. Explain any password rules the same way everywhere.
- **Principle:** One decision per screen, and evidence decides what chrome survives.
- **Why it works:** Non-expert users fail on pages that ask several things at once. Removing an elaborate stepper had no cost and freed space.
- **Fit:** Very high for the five-step course creation, sign-in with 6-digit email codes, and every employee form.
- **Reinterpret:**
  - Each of the five creation steps is one page, and its heading is the single question. Progress is stated as plain text, for example `الخطوة ٢ من ٥` or `Step 2 of 5`, not a clickable stepper.
  - The code screen uses the same input attributes and exact error messages, written in our own words, without punctuation.

#### 5. IBM Carbon: 2x Grid and motion

- **URLs:** https://carbondesignsystem.com/elements/2x-grid/overview/ , https://carbondesignsystem.com/elements/motion/overview/
- **Observed:**
  - **Grid.**
    - An 8 px mini unit. Breakpoints have 4 columns at 320 px, 8 at 672 px, and 16 at 1056 px and wider.
    - Padding is 16 px at every breakpoint. Type sits against the padding edge, never on it.
    - Gutters are optional. Boxes are held to fixed aspect ratios (1:1, 2:1, 2:3, 3:2, 4:3, 16:9) so different products look related.
  - **Motion.**
    - Two registers. Productive motion is fast and efficient, for task moments. Expressive motion is visible and is reserved for occasional important moments.
    - Duration tokens: 70 ms, 110 ms, 150 ms, 240 ms, 400 ms and 700 ms. Duration grows with the size of the change.
    - Productive standard easing is `cubic-bezier(0.2, 0, 0.38, 0.9)`.
    - Exit easing speeds up as the element leaves, which implies it is gone for good.
    - Linear motion is avoided as unnatural. Reduced-motion alternatives are required.
- **Principle:** Motion has two registers. Productive is the default. Expressive is rationed to moments that matter.
- **Why it works:** When expressive motion is rare it carries meaning. Fast productive motion feels like responsiveness, not decoration.
- **Fit:** Very high. This gives a precise vocabulary for the owner's "purposeful movement".
- **Reinterpret:** Define our own tokens (for example `--move-quick`, `--move-settle`, `--move-moment`) on a similar non-linear scale. Allow exactly three expressive moments (see the art direction).

#### 6. Linear: UI redesign and sign-in

- **URLs:** https://linear.app/now/how-we-redesigned-the-linear-ui , https://linear.app/login (screenshot)
- **Observed:**
  - **Redesign article.**
    - Themes moved to the LCH colour space, where colours of equal lightness look equally light.
    - Each theme went from 98 variables to three inputs: base colour, accent colour and contrast. The contrast input generates high-contrast themes for accessibility.
    - Blue "chrome" was reduced for a more neutral look. Inter Display is used for headings and Inter for the rest.
    - Labels, icons and buttons were aligned to each other in the sidebar and tabs, which the author says users feel more than notice.
    - The team evolved the product rather than rebuilding it, and tested the change internally behind a flag.
  - **Login page.** A centred small mark, one short heading, four stacked method buttons with only the first filled, and one line for sign-up. Nothing else. The page was blank for a moment before it appeared. That may be loading or a fade; I did not verify which.
- **Principle:** Generate the whole palette from very few inputs in a perceptual colour space, and keep the chrome quiet so content leads.
- **Why it works:** Three inputs cannot drift into 98 inconsistent values. A contrast input makes accessibility a setting, not a redesign.
- **Fit:** High for the token system. Low for Linear's visual surface: pill buttons and marketing gradients are on the unwanted list.
- **Reinterpret:** Build every neutral from the navy hue in OKLCH (CSS `oklch()`, fine under the strict CSP), with one contrast parameter. Navy and red are the only chromatic inputs.

### Group 3. Editorial and long-form publications

#### 7. Quanta Magazine

- **URLs:** https://www.quantamagazine.org/ , https://www.quantamagazine.org/disproof-of-a-flagship-hypothesis-leaves-computer-scientists-reeling-20261221/ (measured and screenshot)
- **Observed:**
  - **Home page.** Each entry has a lowercase topic tag, a bold headline, a byline and a deck of one or two sentences. Explainers are a separate format in their own section.
  - **Article (measured).**
    - Headline in Noe Display, 40 px on a 46 px line.
    - Body in Merriweather, 16 px on a 30 px line (1.875), on a 560 px measure, in near-black `rgb(26,26,26)` on a warm cream ground.
    - A red drop cap opens the text.
    - The commissioned illustration turns an abstract idea into one physical metaphor: a logic problem drawn as a wall of real on/off switches.
    - The caption is followed by a credit line, separated by a short rule.
- **Principle:** Give an abstract idea one concrete metaphor, and give long reading generous leading.
- **Why it works:** A single physical image anchors an idea the text then explains. Generous leading lowers the effort of long reading for non-specialists.
- **Fit:** Medium to high. Our lessons are short, but the metaphor rule suits course artworks.
- **Reinterpret:** Course artworks already follow a rule: built only from the four shapes inside the symbol. Each artwork should be one metaphor for the course's subject, built from those shapes. Captions keep a source line separated by a hairline, without punctuation.

#### 8. The Pudding

- **URLs:** https://pudding.cool/ , https://pudding.cool/2026/12/santa/ (screenshots)
- **Observed:**
  - **Home page.**
    - A single-column list. Each entry has an issue number (`#230`), month and year, a lowercase title and a one-line description.
    - Filter tabs: All, Our Faves, Popular and others.
    - The header tagline is cut off with an ellipsis.
  - **Story.**
    - A split layout: a narrow text column on one side, a large visual panel on the other.
    - The visuals are the source material itself: scanned children's letters, and dozens of real hand-written greetings cut out and tiled. Personal names are covered with a grey bar.
    - Short paragraphs state one finding each, and a "Read letter" disclosure opens the full scan.
    - A pause button sits in the top corner. The byline is in a monospaced face.
- **Principle:** Show the evidence itself, not an illustration of it.
- **Why it works:** Readers trust what they can see. The artefact proves the claim beside it.
- **Fit:** Very high. It is the visual consequence of the no-invented-content rule.
- **Reinterpret:**
  - A lesson about a real company form, file or screen shows that approved artefact, cropped and annotated, beside the sentence that explains it.
  - Personal data is covered with a solid navy bar.
  - Any moving figure gets a pause control.

#### 9. Financial Times Visual Vocabulary (and Reuters Graphics)

- **URLs:** https://github.com/Financial-Times/chart-doctor/tree/main/visual-vocabulary , https://reuters-graphics.github.io/docs_onboarding-guide/graphics_department/graphics_101
- **Observed:**
  - The FT poster sorts charts by the data relationship they show: deviation, correlation, ranking, distribution, change over time, part-to-whole, magnitude, spatial and flow.
  - Its stated aim is to help people see when a chart works well alongside words, not to teach everyone to make charts.
  - The Reuters onboarding page asks for important data shown clearly and accessibly, for a broad audience. It gave no specific style rules.
- **Principle:** Choose a chart by the relationship you mean, not by its look.
- **Why it works:** It prevents decorative charts. Every visual answers one stated question.
- **Fit:** High for authors' reports and the employee's own progress.
- **Reinterpret:** The academy needs only three relationships:
  - part-to-whole: completion of a course
  - ranking: courses or teams by completion
  - change over time: completions per week

  Everything else is a plain number with a label. No gauges, no pie charts, no KPI tiles.

### Group 4. Digital exhibitions, museums and archives

#### 10. Rijksmuseum

- **URLs:**
  - https://www.rijksmuseum.nl/en (screenshot)
  - https://www.rijksmuseum.nl/en/collection/object/The-Milkmaid--42dd0e658c2979aec8e144d2357c55c0 (screenshots and page text)
  - https://www.rijksmuseum.nl/en/stories/operation-night-watch
- **Observed:**
  - **Home page.** The wordmark spans the full width of the page over a full-bleed photograph.
  - **Object page.**
    - The painting fills the whole first screen as a zoomable image, with zoom controls in a small dark strip.
    - On scroll comes a neutral slate panel with sticky About and Data tabs.
    - On the start side is a short narrative of about five sentences. On the end side are bold label and value pairs: Artwork type, Object number, Dimensions, Physical characteristics. A "View all data" link sits below them.
    - Then a Stories row with uppercase headings.
  - **Operation Night Watch.**
    - A long restoration is shown as dated updates (monthly video updates) and named treatment steps.
    - Format labels such as "Inzoomer", "Watch and compare" and "New discovery" tell the reader what kind of item each one is.
- **Principle:** Object first, then two registers side by side: a short human story and a precise data sheet.
- **Why it works:** The story invites, the data reassures. Neither crowds the other because each has its own column.
- **Fit:** Very high for the course page, and for versioned courses shown openly.
- **Reinterpret:**
  - Course page: the course artwork first. Then, on the start side, two or three short lines on why the course matters. On the end side, a data sheet: lessons, minutes, languages, version, published date, the author's role.
  - The version history can borrow the dated-update idea: each published version listed with its date and what changed.

#### 11. Wellcome Collection

- **URLs:** https://wellcomecollection.org/stories , https://wellcomecollection.org/stories/seizures-on-the-streets (measured and screenshots)
- **Observed:**
  - **Stories page.** A warm grey ground, a small coloured format tag (`Interview`), and a dark text panel overlapping the edge of the photograph. Square corners.
  - **Article (measured).**
    - Body in Inter, 17.76 px on a 26.64 px line (1.5), on a 750 px measure.
    - Ink is a dark teal-grey `rgb(34,52,56)`, not black, on `rgb(250,251,247)`.
    - Headings use a bespoke display face named Wellcome (h1 28 px bold, h2 24 px bold). A drop cap opens the text.
- **Principle:** One distinctive display voice for headings, a quiet legible text face, and ink tinted toward the brand instead of pure black.
- **Why it works:** The display face carries identity in a few words per page. The text face stays out of the way. Tinted ink lowers glare and still reads as black.
- **Fit:** Very high.
- **Reinterpret:** Tint the ink from the brand navy (a very dark navy, not `#000`) on a paper ground with a trace of the same hue. In Arabic, Markazi Bold is the distinctive display voice.

### Group 5. Creative studios with exceptional typography and layout

#### 12. Experimental Jetset

- **URLs:** https://www.experimentaljetset.nl/ , https://www.experimentaljetset.nl/archive (screenshots)
- **Observed:**
  - **Home page.**
    - One line of tiny monospaced navigation (Archive, News, About, Appendix), with a live clock in seconds at the far end.
    - Large single words in a grotesque ("time", "space", "word") placed on a grid. The words change over time.
  - **Archive.**
    - A six-column index. Each entry is a date above a dotted rule, an image, a bold title and a plain category line.
    - An Image or Text toggle, a Filters control and a Search field sit above the grid.
- **Principle:** An archive is an index, not a wall of cards. The date and the rule do the organising.
- **Why it works:** Rules and alignment carry the structure, so no boxes, shadows or backgrounds are needed. The Image or Text toggle respects two kinds of readers.
- **Fit:** High for the course library, the Creation Center list of drafts and versions, and records.
- **Reinterpret:**
  - Lists become rule-separated rows aligned to the grid, with a pictures or text toggle on the library.
  - Hairlines should be solid, not dotted. The dotted rule and the typewriter face are their signature, not ours.
  - The live clock is decoration and stays out.

#### 13. Pentagram

- **URL:** https://www.pentagram.com/work (screenshots)
- **Observed:**
  - A small serif wordmark, plain text navigation, a large "Work" heading and a count line ("Showing the latest 40 projects").
  - An asymmetric image grid. Each project has a title and one plain line of description below it.
  - A sticky filter at the foot of the screen reads as a sentence, "We design Everything for Everyone", where "Everything" and "Everyone" are menus inside the sentence.
- **Principle:** Controls can read as plain language.
- **Why it works:** A sentence explains the filter and its current state at once. Nobody has to decode a row of chips.
- **Fit:** Very high for non-technical employees.
- **Reinterpret:** A library filter that reads as a short sentence, for example `اعرض الدورات [كلها] [بالعربية]` or `Show [all] courses in [English]`. It needs no punctuation, which suits the text rule.

#### 14. Studio Dumbar / DEPT (secondary sources)

- **URLs:** https://www.frontify.com/en/futures/studio-dumbar-dept-x-instagram , https://studiodumbar.com/work/cumulus-park
- **Observed:**
  - The Instagram case article describes one unified motion system covering logo animation, type movement and UI micro-interactions. It was made usable by designers of varying skill and bridged product and marketing design. No timing values are published there.
  - On Cumulus Park, letters are built from small particles that move and pass from one letter to another, driven by a custom programme.
- **Principle:** Motion is brand behaviour. It is defined once and applied from the logo down to the smallest interaction.
- **Why it works:** When the same rules move the mark and the buttons, the product feels authored rather than assembled.
- **Fit:** Medium. The idea fits. Their expressive particle motion is decorative by our standard.
- **Reinterpret:** Our motion vocabulary comes from the logo's own parts: the ring closes, the dome settles and the stem draws. It is used only where it reports a real state change.

#### 15. iA (Information Architects)

- **URLs:** https://ia.net/topics/the-web-is-all-about-typography-period , https://ia.net/topics/responsive-typography-the-basics
- **Observed:**
  - Web content is mostly written language, so typography is the main design skill. Text should be treated as interface.
  - Size type by reading distance: screens are read from further away than books, so body text is larger.
  - Line height around 140 percent is a benchmark, depending on the face.
  - Prefer dark grey text or a slightly tinted ground over pure black on white.
  - Prefer adaptive layouts with few breakpoints, so the measure stays under control.
- **Principle:** Typography is the interface.
- **Why it works:** Most of what employees do here is read short lines and make one choice. Type quality is the product quality.
- **Fit:** Very high.
- **Reinterpret:** Spend the design budget on type, measure, leading and rules before any component styling.

### Group 6. Interactive storytelling and explorable explanations

#### 16. Bartosz Ciechanowski, Mechanical Watch

- **URL:** https://ciechanow.ski/mechanical-watch/ (measured and screenshot)
- **Observed:**
  - **Text (measured).** IBM Plex Sans, 19.2 px on a 30.72 px line (1.6), on a 704 px measure, in `#444` on `#f8f8f8`.
  - **Figures.** The page has 93 canvas figures. A figure has a pause button and a scrubber slider directly beneath it.
  - **Colour key.** Part names in the text are coloured to match the same parts in the figures, and the text says so.
  - **Pause all.** A link in the opening paragraphs pauses all demonstrations at once, offered for readers who find motion distracting or want to save power.
- **Principle:** Words and figures share one key, and the reader owns the motion.
- **Why it works:** Matching colours remove the search between sentence and figure. Pause and scrub turn animation into something the reader can study.
- **Fit:** Very high for lesson figures and annotated artefacts.
- **Reinterpret:**
  - A term set in navy in the sentence matches a navy outline around the same item in the figure.
  - One page-level control pauses every moving figure, and `prefers-reduced-motion` starts them paused.
  - No figure moves without its own pause.

#### 17. Red Blob Games

- **URLs:** https://www.redblobgames.com/grids/hexagons/ , https://www.redblobgames.com/making-of/line-drawing/
- **Observed:**
  - **Hexagons page.**
    - A numbered contents list of 18 sections. Interactive diagrams sit inline under their headings and respond to hover, click and drag.
    - Explanations refine step by step, from a simple version to a better one. They show a problem, then its fix.
    - The author openly marks what he has not worked out yet.
  - **Making-of page.**
    - Build a static diagram first, then add interaction.
    - Make the inputs draggable and show the outputs.
    - Give each step its own diagram.
    - Give handles a small visible dot inside a larger invisible hit area.
    - Drop grid borders so the numbers read better.
- **Principle:** One idea per figure, and the reader changes the input.
- **Why it works:** Changing an input and watching the result is the explanation. One idea per figure keeps attention on it.
- **Fit:** Medium to high. It suits the Creation Center preview, where an author changes a setting and sees the learner's view, and simple practice.
- **Reinterpret:** In the Creation Center, every setting shows its effect on the learner's screen next to it. Touch targets are larger than they look. Each lesson figure carries one idea.

#### 18. Distill, Research Debt

- **URL:** https://distill.pub/2017/research-debt/
- **Observed:**
  - Poor explanation is a debt every reader repays. Explaining well is interpretive labour done once to save effort many times over.
  - Distillation combines understanding, empathy and design. A good explanation can reshape the idea itself.
- **Principle:** Invest once in the explanation so every learner spends less.
- **Why it works:** It moves effort from many employees to one author.
- **Fit:** High as the editorial stance of the Creation Center.
- **Reinterpret:** Guidance in the Creation Center should push authors toward one idea per lesson, one artefact per idea, and one question that checks it. Our own phrasing, no punctuation.

### Group 7. Arabic-first design and designed RTL

#### 19. W3C Arabic and Persian Layout Requirements (alreq)

- **URL:** https://www.w3.org/TR/alreq/
- **Observed:**
  - **No letter spacing (sections 7.3, 4.3.7.1 and 7.2.2).** Arabic stretching is done by lengthening joins, which is not letter spacing. Moving two joined letters closer or further apart creates undesirable results.
  - **Justification (7.2.1 and 7.2.5).** Relying only on inter-word spacing can cause rivers and uneven colour. Kashida affects colour less, but too much of it is also uneven.
  - **Numerals (6.1.2).** European digits are used in western Arabic countries. Arabic-Indic digits are listed for eastern Arabic countries, Saudi Arabia among them. The two belong to different bidi classes (EN and AN), which changes how nearby text is ordered.
  - **Direction (3.1 and 6.1.4).** Numbers are always written left to right. Numbers are weakly directional, so a sign next to them may be pulled into the number.
  - **Vertical space (7.4).** Arabic ascenders and descenders extend well beyond Latin ones, so mixed text needs care.
  - **Size.** The size issue in mixed texts is listed as a factor in choosing fonts. No ratio is given.
- **Principle:** Arabic has its own typographic rules. Latin habits (tracking, justified columns, case) do not transfer.
- **Why it works:** It is the standards body's synthesis of Arabic practice.
- **Fit:** Essential.
- **Reinterpret:**
  - `letter-spacing: 0` and no `text-transform` on any Arabic text.
  - Start-aligned, never justified, Arabic text.
  - One numeral system decided once (see Part 2).

#### 20. Material Design bidirectionality guidance

- **URL:** https://m2.material.io/design/usability/bidirectionality.html (read in the browser)
- **Observed:**
  - **Mirrored in RTL.** Layout, the order of navigation buttons, directional icons such as back and forward, and the side of text-field icons. Text is right-aligned.
  - **Not mirrored.** Numbers, untranslated text, clocks, phone numbers, charts and graphs, and icons with no direction (a camera).
  - **Circular time.** Linear time is mirrored, but circular time is not. Clocks still turn clockwise, and a circular refresh or progress indicator is not mirrored.
  - **Progress bars** fill in the reading direction. Media playback controls are not mirrored because they follow the tape, not time.
  - The search icon is not mirrored, because most people in RTL countries are also right-handed.
- **Principle:** Mirror meaning, not pixels.
- **Why it works:** Readers map linear time to reading direction, but clock faces are universal.
- **Fit:** Essential, and it settles a question this academy will meet directly.
- **Reinterpret:**
  - The logo is never mirrored.
  - Progress drawn on the ring turns clockwise in both languages, like a clock.
  - Linear progress (a bar, a row of lessons) runs right to left in Arabic and left to right in English.
  - Charts keep their orientation.

#### 21. Thmanyah (Arabic-first editorial)

- **URLs:** https://thmanyah.com/ , https://thmanyah.com/post/1njsgxjcbt_1jhggnmybp (measured and screenshots)
- **Observed:**
  - **Document.** `dir="rtl"`, `lang="ar"`. The navigation starts on the right.
  - **Body (measured).** The computed font family is IBM Plex Sans Arabic, 18 px on a 32 px line (about 1.78). Letter spacing is normal and text is right-aligned, on a 668 px measure. Ink is `rgb(41,41,45)` on a warm paper ground `rgb(246,244,238)`.
  - **Headline (measured).** IBM Plex Sans Arabic Bold, 32 px on a 38 px line.
  - **Metadata.** Dates in the Arabic metadata line use European digits ("24 ديسمبر 2026"). The author's name is marked with a highlighter-style background.
  - **Mixed headline.** An English film title in guillemets is followed by a colon and Arabic text. The neutral punctuation between the two scripts is exactly where the bidi algorithm decides placement from context.
  - **Truncation.** Home page teasers are cut off with an ellipsis.
- **Principle:** Arabic-first editorial means generous line height, no tracking, start alignment, and a calm warm page.
- **Why it works:** Arabic needs more vertical room than Latin. The page was clearly designed in Arabic, not translated into it.
- **Fit:** Very high. It is also live evidence that IBM Plex Sans Arabic works for long Arabic reading at 18 px.
- **Reinterpret:**
  - Our no-punctuation rule removes most neutral-character bidi hazards (colons, quotes, brackets between scripts). English words inside Arabic still need their own direction (`<bdi>` or `dir="ltr"`).
  - Ellipsis truncation is banned for us. Short text is written to fit.

#### 22. Khatt Foundation: letter proportions in dual-script fonts

- **URL:** https://www.khtt.net/en/page/1562/letter-proportions-in-dual-script-fonts.
- **Observed:**
  - The zone that matters for reading lies between the Latin x-height and the Arabic loop height.
  - For two scripts to read as one style, x-height and loop height should match, and so should the space for ascenders and descenders.
  - The gap between loop height and tooth height should be reduced. Letter widths and stem thickness should be similar.
  - Text type keeps ascender and descender space smaller than calligraphy does.
- **Principle:** Match the reading zones, not the nominal font size.
- **Why it works:** Equal font sizes in CSS do not produce equal visual sizes across scripts. The reading zone does.
- **Fit:** Essential. It is the basis of the size ratios in Part 2.
- **Reinterpret:** Set Arabic and English sizes so that Arabic loop height is close to Latin x-height, using the measured metrics.

#### 23. 29LT (29Letters), Bukra

- **URLs:** https://blog.29lt.com/2017/06/07/29lt-bukra-type-family/ , foundry background from search results: https://typenetwork.com/type-foundries/29lt
- **Observed:**
  - Arabic and Latin are designed together. They share open counters, proportions, terminals, weight and contrast.
  - The Arabic draws on Kufic structures with large open proportions and short ascenders and descenders.
  - The slanted styles are redrawn, not mechanically slanted. The Arabic slanted follows Eastern Kufic forms.
  - The family began as a bespoke Arabic face, with the Latin built as its companion.
  - The foundry is dedicated to multi-script type with Arabic as the starting point (search results).
- **Principle:** Two scripts form one system only when each is drawn for the other. Mechanical transformations break that.
- **Why it works:** Readers sense a fake italic or a stretched weight even when they cannot name it.
- **Fit:** Medium. We cannot commission type. The prohibition on mechanical transformations applies directly.
- **Reinterpret:**
  - `font-synthesis: none` everywhere, so the browser never fakes bold or italic.
  - Emphasis in Arabic is by weight or colour, never slant.
  - Newsreader Italic is used only in English.

### Group 8. Premium onboarding and sign-in

#### 24. Linear sign-in

- **URL:** https://linear.app/login (screenshot, covered under reference 6)
- **Observed:** A centred mark, a heading of four words, four stacked method buttons with one primary, one line to sign up. No illustration, no marketing.
- **Principle:** One task, one column, one primary action.
- **Why it works:** The page has nothing to read except the decision.
- **Fit:** High for the composition. The buttons are pills, which we do not adopt.
- **Reinterpret:** Our sign-in is one column on paper. The logo is the only image. One heading, one field, one navy button.

#### 25. Vercel sign-in

- **URL:** https://vercel.com/login (screenshot)
- **Observed:**
  - The email field comes first, with a dark primary "Continue with Email" directly below it.
  - A hairline divider, then secondary methods as outlined buttons, then "Show other options" for more.
  - Sign Up sits at the top end. Terms and Privacy are small at the foot.
  - Corner radius is small.
- **Principle:** Ask for the identifier first, and disclose secondary paths only when asked.
- **Why it works:** The common path is one field and one button. Rare paths do not crowd it.
- **Fit:** High. The academy uses email and 6-digit codes.
- **Reinterpret:** Sign-in screen one asks only for the email. Screen two asks only for the code, following GOV.UK's input attributes and error discipline (reference 4). Help for a missing code is a quiet text link, not a second button.

#### 26. GOV.UK security code and password patterns

- **URLs:** see reference 4.
- **Principle:** Precise, plain error messages, generous input acceptance (spaces allowed in codes), and no hints to attackers.
- **Why it works:** People fail on vague errors and on inputs that reject harmless formatting.
- **Fit:** Very high.
- **Reinterpret:**
  - Error lines are written in our own words without punctuation, one per failure: wrong code, expired code with a new one sent, too few digits, too many digits.
  - The code field accepts spaces.

#### 27. IBM Plex microsite as onboarding into a system (minor)

- **URL:** https://www.ibm.com/plex/
- **Observed:** Six numbered chapters across the top (`01` to `06`). Each chapter is a full page, and the next chapter is offered at the foot with a downward arrow.
- **Principle:** A short, numbered, finite sequence tells newcomers how long the introduction is.
- **Fit:** Medium for a first-visit introduction to the academy, if one is wanted.
- **Reinterpret:** If the employee gets a first-visit introduction, it is at most three numbered screens, skippable, each with one sentence and one real screen of the academy.

---

## Part 2. Fonts: specimens, measurements and the recommended pairing

### Sources read

- Markazi Text: https://fonts.google.com/specimen/Markazi+Text/about , https://github.com/BornaIz/markazitext
  - Arabic by Borna Izadpanah with design direction by Fiona Ross, Latin by Florian Runge. A University of Reading and Google project inspired by Tim Holloway's Markazi.
  - The Arabic is a text face with moderate contrast. The Latin is described as open and clear, with a compact stance.
  - Four weights, for print and screen.
- Newsreader: https://www.productiontype.com/font/newsreader
  - Production Type, commissioned by Google Fonts, for long-form reading on screen.
  - Three optical sizes (Caption, Text, Display) in seven weights with italics.
- IBM Plex Sans Arabic: https://fonts.google.com/specimen/IBM+Plex+Sans+Arabic/about and the IBM pages in reference 1.
  - A neutral but friendly grotesque. Its Latin is IBM Plex Sans.
- IBM Plex Mono: IBM typeface page (reference 1). Every glyph is 600 units wide. Meant for code and specifications.
- Rubik: https://fonts.google.com/specimen/Rubik/about , https://github.com/googlefonts/rubik
  - Described as a sans with slightly rounded corners, from the Chrome Cube Lab project. Arabic by Daniel Grumer and Omaima Dajani.

### What the served files contain (read from `static/fonts` and `static/studio/fonts`)

| File | Variable axes | Scripts | Notes |
|---|---|---|---|
| `MarkaziText.woff2` | wght 400 to 700 | Arabic and Latin, Arabic-Indic digits | Figures are proportional. No `tnum` feature. |
| `Newsreader-Roman.woff2` | wght 300 to 700, opsz 14 to 72 | Latin only (subset, 267 glyphs) | Default figures are equal width. `tnum` present. |
| `Newsreader-Italic.woff2` | wght 300 to 600, no opsz | Latin only | Display italic is not available as an optical size. |
| `IBMPlexSansArabic-{Regular,SemiBold,Bold}.woff2` | static | Arabic and Latin (Plex Sans), Arabic-Indic digits | Default figures are tabular (equal advance, measured). |
| `IBMPlexMono-{Regular,Medium}.woff2` | static | Latin only | No Arabic-Indic digits. |
| `Rubik.woff2` (Studio) | wght 300 to 900 | Arabic and Latin | Used everywhere today. |

### Measured metrics (em units, from the repository TTF files)

| Font | Latin x-height | Latin cap | Arabic tooth (beh) | Arabic loop (heh) | Alef top | Deepest letter descender | Letter extent without marks |
|---|---|---|---|---|---|---|---|
| Markazi Text | 0.366 | 0.483 | 0.280 | 0.388 | 0.515 | minus 0.359 (yeh) | 1.09 |
| IBM Plex Sans Arabic | 0.516 | 0.698 | 0.380 | 0.411 | 0.740 | minus 0.440 (yeh) | 1.34 |
| Rubik | 0.520 | 0.700 | 0.384 | 0.405 | 0.750 | minus 0.350 (ain) | 1.21 |
| Newsreader (Text) | 0.455 | 0.682 | | | | | |
| IBM Plex Mono | 0.516 | 0.698 | | | | | |

"Letter extent" runs from the lowest letter descender to the top of alef with hamza, which is a letter form, not tashkeel. Harakat are excluded because visible text has no tashkeel.

What the numbers mean:
- **Markazi is small on its body.** Its Arabic loop (0.388) is close to Plex Sans Arabic's (0.411). Its teeth (0.280 against 0.380) and ascenders (0.515 against 0.740) are much shorter, so it looks smaller and more compact at the same CSS size. It needs about 1.2 times the size to match.
- **Markazi's own Latin is very small.** Cap height is 0.483 against Newsreader's 0.682. Mixing Markazi's Latin with Newsreader on one page would look like two sizes.
- **Inside IBM Plex Sans Arabic, the Arabic is optically smaller than its own Latin.** The loop is 0.411 against an x-height of 0.516. The render confirmed it: in an Arabic line with an English word, the English looks larger.
- **Markazi's compact vertical extent** (1.09 em against 1.34 for Plex) means it needs less line height than Plex Sans Arabic for the same air between lines.

### What the side-by-side render showed

A neutral test page set the same Arabic and English sentences in each family.
- **Markazi 22 px beside Newsreader 18 px:** the two read as the same size. At equal sizes (18 and 18) the Arabic looked clearly smaller.
- **Markazi Bold 48 px beside Newsreader 600 at 40 px, optical size 72:** a well-matched pair of display voices. Both have calligraphic contrast and similar darkness.
- **Plex Sans Arabic 18 px with its own Latin:** the Latin appeared larger than the Arabic, as the metrics predict.
- **An Arabic Markazi line with an English term:** the term sat more evenly when set in Newsreader at about 82 percent of the Arabic size than in Markazi's own Latin, which looked heavier and more compressed. The `dir="ltr"` span kept word order correct.
- **Plex Mono uppercase labels with slight tracking** read as instrument labelling. Arabic labels in Plex Sans Arabic SemiBold needed no tracking.

### Recommended pairing

| Role | Arabic | English | Reasons |
|---|---|---|---|
| Display (course titles, lesson titles, the certificate name) | Markazi Text 700, 40 to 56 px, line height 1.25 to 1.3 | Newsreader, opsz 72, weight 500 to 600, line height 1.1 to 1.15 | Naskh with moderate contrast against a display serif: authority without coldness, and the render showed them matched in colour. Neither is the generic sans of AI-looking sites. |
| Reading text (lesson lines, course descriptions, emails) | Markazi Text 400 at 1.2 times the English size, for example 22 px, line height 1.6 to 1.7 | Newsreader Text (opsz about 18), 18 px, line height 1.55 | Matches loop height to x-height (Khatt), measured 0.388 against 0.455. Markazi is a text face for print and screen. Newsreader was commissioned for long reading on screen. Lessons are short lines, so a serif reading voice adds care without slowing anyone. |
| Interface (navigation, buttons, forms, tables, the whole Creation Center) | IBM Plex Sans Arabic 400, 600, 700 at 16 px | IBM Plex Sans (the Latin inside the same files) at 15 px | One family for every control in both languages, a grotesque of natural and engineered balance (IBM), and proven for Arabic at reading sizes (Thmanyah). English is set one step smaller because Plex's Latin is optically larger than its Arabic. Check by eye. |
| Numerals, measurements, identifiers (minutes, counts, versions, sign-in codes, record dates) | IBM Plex Sans Arabic, which has tabular figures by default | IBM Plex Mono 400 or 500, uppercase labels with 0.04 to 0.08 em tracking | Fixed-width figures align in columns and do not jitter when they change. Mono for labels is the instrument voice (IBM's own use). Plex Mono has no Arabic-Indic digits, so Arabic numerals stay in Plex Sans Arabic. |

**Fallback if testing fails.** If Markazi proves too delicate at lesson sizes on the owner's Windows screens, use IBM Plex Sans Arabic for Arabic reading as well. Thmanyah shows it works at 18 px on a 32 px line. Keep Markazi for display only.

**Rubik.** Retire it from learner and Creation Center surfaces. Its slightly rounded corners (Google Fonts description) soften the precision the owner wants, and it duplicates the job Plex Sans Arabic does better. One dependency to note: the certificate PDF fonts in `apps/courses/fonts/Rubik-*.ttf` are deliberately built without shaping tables by `scripts/build_pdf_font.py`, which maps Arabic presentation forms for ReportLab. A certificate font change has to go through that same kind of build. `apps/certificates/fonts/` already holds IBM Plex Sans Arabic TTFs.

### Arabic typography rules for implementation

- **Relative size.** Arabic Markazi is set at about 1.2 times English Newsreader, for example 22 against 18 for reading and 48 against 40 for display. Inside Plex Sans Arabic, English is set one step below Arabic.
- **Line height.**
  - Arabic reading: 1.6 to 1.7 with Markazi, or about 1.75 with Plex Sans Arabic (Thmanyah 1.78).
  - English reading: 1.5 to 1.6 (Wellcome 1.5, Ciechanowski 1.6).
  - Headings: Arabic 1.25 to 1.3, English 1.1 to 1.15.
  - Keep line heights on the 4 px grid. GOV.UK uses multiples of 5 for the same reason.
- **Line length.** Observed reading measures were 560 to 750 px (Quanta 560, Thmanyah 668, Ciechanowski 704, Wellcome 750). Use a maximum of about 40 rem for reading columns in both languages. Avoid `ch` units for Arabic: the `ch` unit is the width of the zero glyph and does not describe Arabic word length. Lessons already break sentences into short lines, so the measure mostly governs descriptions and emails.
- **No letter spacing on Arabic, ever** (alreq). Tracking is allowed only on English Plex Mono labels. No `text-transform` on Arabic. Arabic has no case.
- **No justified Arabic.** Browsers justify with inter-word space, which alreq warns causes rivers. Use start alignment.
- **No synthetic styles.** `font-synthesis: none`. No slanted Arabic. Emphasis by weight (Markazi 700, Plex 600) or by navy colour.
- **Numerals.** Decide once.
  - Recommendation: European digits in both languages for data, codes, versions and dates.
  - Reasons: sign-in codes must match what employees type on keyboards; Plex Mono has only European digits; and a Saudi Arabic publication uses them in its own metadata (Thmanyah).
  - Arabic-Indic digits are also standard in Saudi Arabia (alreq), so this is a decision for the owner, recorded here with both sides.
  - Whatever is chosen, use it in every Arabic surface, including emails and certificates.
- **Mixed lines.**
  - Wrap every English term inside Arabic in `<bdi>` or `<span dir="ltr" lang="en">`.
  - Use a composite `@font-face` family. Arabic ranges come from Markazi. Latin ranges come from Newsreader through `unicode-range`, with `size-adjust` of about 82 percent. Latin inside Arabic then matches automatically and stays self-hosted under the CSP.
  - Assumption to verify in implementation: `size-adjust` support in the browsers employees use. It is in current Chrome, Edge and Firefox, and in Safari 17 or later.
  - Numbers stay left to right on their own (alreq). With no punctuation in visible text, almost no neutral characters are left to misplace.
- **Direction of time.**
  - Linear progress runs in reading direction.
  - Ring progress turns clockwise in both languages.
  - The logo is never mirrored (Material).

---

## Part 3. Synthesis

### Design principles for the academy

1. **One decision per screen.** Every employee screen and every creation step asks one thing, and its heading is that question. Progress is stated as plain text, not drawn as a clickable stepper.
   *GOV.UK question pages (4), Linear and Vercel sign-in (24, 25), GOV.UK code pattern (26).*
2. **Show the real thing.** Lessons show the approved artefact they teach (the form, the file, the screen), cropped, annotated and redacted where needed. No stock imagery, no abstract technology imagery, no invented examples.
   *The Pudding (8), Rijksmuseum object view (10), CERN as the counter-example (3), the no-invented-content rule.*
3. **Object first, then story and data side by side.** The course page opens with its artwork, then a short reason on the start side and a precise data sheet on the end side.
   *Rijksmuseum (10), Wellcome Collection (11), ETH news items (2).*
4. **Typography is the interface, with a fixed cast.** A reading voice (Markazi and Newsreader), an instrument voice (Plex Sans Arabic) and a measurement voice (Plex Mono). Roles never swap.
   *IBM Plex (1), iA (15), Wellcome's display and text split (11), Quanta (7).*
5. **Arabic is designed, not translated.** Arabic sizes, leading, alignment, numerals and emphasis follow Arabic rules and are tuned from measured metrics, not inherited from English.
   *alreq (19), Khatt (22), 29LT (23), Thmanyah (21).*
6. **Mirror meaning, not pixels.** Linear time follows reading direction. Circular time, the logo, numbers and charts do not mirror.
   *Material bidirectionality (20), alreq on numbers (19).*
7. **Restraint as written rules.** Two chromatic inputs (navy and red). Red keeps its single meaning. One family per role. Images contained in the grid. Neutrals generated, not picked.
   *ETH (2), Linear (6), Carbon (5).*
8. **An index, not cards.** Lists and libraries are rule-separated rows and columns aligned to the grid, with a pictures or text toggle where pictures help. Boxes, shadows and backgrounds are not used to separate items.
   *Experimental Jetset (12), Red Blob Games contents (17), Pentagram's plain project lines (13).*
9. **Motion in two registers, and the reader owns it.** Productive motion by default. Expressive motion only at three milestones. Every moving figure can be paused, and reduced-motion settings are honoured.
   *Carbon motion (5), Ciechanowski (16), The Pudding (8), Studio Dumbar on motion as behaviour (14).*
10. **Words and figures share one key.** A term highlighted in the sentence is marked the same way in the figure. One figure carries one idea.
    *Ciechanowski (16), Red Blob Games (17).*
11. **Plain language for every control.** Filters read as sentences. Buttons say what happens. Errors state exactly what went wrong and what happens next.
    *Pentagram (13), GOV.UK (4, 26).*
12. **Precision lives in the metadata.** Dates, counts, minutes, versions and codes are set in tabular figures, in a consistent order and format, every time.
    *IBM Plex Mono (1), Rijksmuseum data sheet (10), Experimental Jetset dates (12), ETH dates (2).*

### Recommended art direction

**Character.** The instrument and the page. The interface is a precise instrument: Plex Sans Arabic, hairline rules, tabular figures, nothing that does not report something. The lesson is a calm page: Markazi and Newsreader, generous leading, one artefact and one idea at a time. Confidence comes from exactness and consistency, never from size, gloss or movement. The feeling of a world-class institution comes from small things being right every time: aligned figures, equal spacing, honest data and predictable behaviour.

**Colour.**
- The page is paper: a near-white with a trace of the navy hue, generated in OKLCH. Ink is a very dark navy, not black (Wellcome, Thmanyah and iA all avoid pure black).
- Navy `#0D4170` carries every action, every link, every selected state and every finished state.
- Red `#BE202F` appears in two places only: in the logo, and as the single signal for "needs attention" (the existing rule).
- All neutrals (rules, secondary text, disabled states) are generated from the navy hue in OKLCH with one contrast parameter (Linear). High contrast is then a setting.
- No gradients, no tints used as decoration, no second accent colour.

**Type system.**
- The cast is in Part 2.
- Sizes come from a short scale on a 4 px rhythm. Starting points:
  - English: 13 (labels), 15 (interface), 18 (reading), 24, 32, 40.
  - Arabic: 14, 16, 22, 28, 38, 48.
- Each Arabic step sits about 1.2 times the English step where Markazi is used.
- One lead size per page at most (GOV.UK).

**Grid.**
- An 8 px unit with the existing spacing tokens (4, 8, 12, 16, 24, 32, 48, 72).
- 4 columns on phones, 8 on tablets, 12 on desktop.
- Reading pages use a two-register layout on desktop:
  - a reading column of about 7 columns on the start side
  - a data column of 3 columns on the end side, holding facts, the version and the next action
  - in Arabic the reading column is on the right
- On phones the data block comes after the opening lines, never before the main action.
- Images stay inside the margins (ETH). The one exception is the course artwork at the top of a course page.

**Geometry from the logo.** The mark offers three parts, and each gets one job.
- **The ring is completion.**
  - A course's progress is a ring that closes clockwise in both languages.
  - An unfinished ring keeps an opening, cut at the same angle as the logo's open e.
  - A finished course is the closed ring.
  - The ring is used only for a single quantity. Never as decoration, never as a loading spinner.
- **The stem is position.**
  - A short vertical navy stem marks the current item in any list: the current lesson, the current creation step, the selected row.
  - It sits on the start edge: right in Arabic, left in English.
  - In the logo the stem sits at the lower right, which is the start side of an Arabic line. The Arabic interface inherits the mark's own orientation.
- **The dome is arrival.**
  - The navy half-disc is the seal of something finished and kept: the certificate, a published version, a completed course in the library.
  - It appears rarely and always means the same thing.
- **Corners.** Square everywhere: radius 0 on surfaces, 2 px at most on inputs and buttons. Circles appear only where they carry meaning (ring and dome).
- **Course artworks** keep the existing rule: built only from the shapes inside the symbol, each artwork one metaphor (Quanta).

**Surfaces.**
- Flat paper. Hierarchy comes from space, type and rules, never from elevation.
- No cards as a default container. When grouping is needed, use a heading and a hairline above the group.
- Dialogs, the only true layer, use a solid paper surface with a 1 px navy border and a plain scrim. No blur, no shadow.

**Rules and borders.**
- 1 px hairlines in a navy-derived neutral separate rows and sections (Experimental Jetset, ETH).
- A 2 px navy rule marks the start of a major section or the title block of a record, like the title block of an engineering drawing.
- Rules are solid, never dotted or dashed. Borders never appear on all four sides of content blocks, except on inputs and dialogs.

**Image treatment.**
- Real, approved artefacts only. Each is shown at true proportions inside the grid, with a caption and a source line separated by a hairline (Quanta).
- Annotations are navy outlines and the stem marker. Personal data is covered with a solid navy bar (The Pudding).
- No photographs of people from stock sources, no illustration that invents scenes, no technology or space imagery.

**Data display.**
- Facts are label and value pairs in a fixed order (Rijksmuseum). Numbers are in tabular figures, with units written as words.
- Charts are limited to part-to-whole, ranking and change over time (FT). Labels sit directly on the marks, and there are no legends.
- Navy carries quantity. Red marks only what needs attention (an overdue course, a failed check).
- Single values are written plainly, for example `٣ من ٨ دروس` or `3 of 8 lessons`, with the ring only where one completion value is the point.

**Motion character.** Measured, mechanical in the good sense, and always reporting a change of state.
- **Productive register (default).**
  - 70 to 240 ms with a standard ease, for hover, press, open and close, and moving between steps.
  - Duration grows with distance (Carbon).
  - Exits accelerate away.
  - Page-to-page movement follows reading direction.
- **Expressive register, exactly three moments, 400 to 700 ms:**
  - **Lesson finished:** the ring advances clockwise to its new value.
  - **Course finished:** the ring closes and the dome settles into it. This is the moment the certificate exists.
  - **Version published** (Creation Center): the dome stamps the new version into the history list.
- **Never.** Parallax, scroll-jacking, floating or idle animation, looping decoration, animated backgrounds, typing effects. No motion on first page load beyond content appearing.
- **Lesson figures** that move have their own pause control and a page-level pause (Ciechanowski). `prefers-reduced-motion` replaces all motion with instant state changes, and the three expressive moments become a static final state.

### Patterns to avoid, with reasons

| Pattern | Why |
|---|---|
| Card grids as the default container | Explicitly unwanted. Rules and alignment organise better (Experimental Jetset). Cards also read as generic AI-made sites. |
| Gradients, glassmorphism, blur, decorative shadows | Explicitly unwanted. They signal style over substance. Linear's redesign shows quiet chrome lets content lead. |
| Large radii and pill buttons | Explicitly unwanted. They soften the precision the owner wants (both sign-in references use them; we do not copy that). |
| Space, particle or event-display imagery, glowing lines on black | The owner rejects the science-fiction look. CERN's physics hero is the cautionary example. |
| Marketing hero headlines, split heroes with call-to-action buttons | Explicitly unwanted. The employee came to do one thing, and the first screen should offer it. |
| Clickable multi-step progress bars and elaborate steppers | GOV.UK evidence: removing one had no effect on completion. They take space and complicate conditional steps. |
| KPI tiles, gauges, pie charts, dashboard grids | SaaS dashboard look, explicitly unwanted. Use the three chart relationships and plain numbers (FT). |
| Legends and colour-only encodings | Direct labels are faster to read and accessible. Red keeps one meaning. |
| Letter spacing, uppercase transforms, justification or slant on Arabic | Breaks Arabic typography (alreq, 29LT). |
| Mixing Markazi's own Latin with Newsreader | Measured cap heights of 0.483 and 0.682 look like two sizes. Use the composite family. |
| Mirroring the logo, the ring progress or charts in RTL | Circular time and charts are not mirrored (Material). The mark is a fixed sign. |
| Truncation with an ellipsis | Breaks the punctuation rule. Seen on Thmanyah and The Pudding. Write short text to fit instead. |
| Autoplaying motion without a pause, decorative or idle motion, live clocks | Motion must report state (Carbon). Readers must be able to stop it (Ciechanowski). The live clock on Experimental Jetset is decoration. |
| Icon rows and icons beside every label | Needless icons are on the unwanted list. Most icons also need RTL decisions (Material). Words are clearer for non-technical employees. |
| Generic sans for everything, including Rubik | The soft rounded geometric look is the default AI-site look. A fixed cast of roles reads as authored (IBM, Wellcome). |
| Full-bleed decorative photography | ETH prohibits bleeding stages for a reason: contained images keep the page calm and the grid visible. |
