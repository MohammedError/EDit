# Independent visual and interaction review of the gate screenshots

Reviewer: independent, did not design or build the product. Date: 26 December 2026.
Evidence: the 80 screenshots in the session scratchpad `gate/` folder (Arabic and English, desk 1440 and phone 390), read
one by one and cropped at 2x to 3x where a detail mattered. Read before: `creative-direction.md`, `quality-bar.md`, the
synthesis of `research/design-references.md` and `research/htb-academy.md`, and the project rule that visible text
has no punctuation.

File names below drop the `.png` and use the gate names (`ar-desk-10-home` and so on). `*` means both languages, or
both devices where the language is given.

**What changed after capture (reported by the coordinator, not re-verified here).** The phone bar now fits two rows,
library paintings now align to the top of their row on phones, and the certificate check page no longer takes a painting
colour. Findings that these fixes touch are marked *reported fixed*.

**How the Arabic serif was judged.** The coordinator confirmed that the Reading family (Markazi Text for Arabic) loads
and is the computed face. I checked the file too: `static/fonts/MarkaziText.woff2` covers the Arabic block. So the
Arabic below is judged as it renders: real Markazi that, at the weights and sizes used, looks very close to Rubik.

---

## Verdict in one paragraph

The **English employee side** reads as an authored system: a night plate, the geometric paintings, Newsreader titles,
Plex Mono measures and hairline indexes. Nobody would take it for Moodle or a Tailwind template. Three things keep the
whole product from being one distinctive system.

1. **The Arabic product, the primary language, loses most of the voice system.** At display weights Markazi reads
   almost like the sans. Every Arabic string set in the mono voice picks up Plex Mono's wide spaces.
2. **The Creation Center is a second design system.** It has a grey band, a bordered white sheet, boxed rows, radio
   cards and sans headings, and it reads like the old studio and a generic admin.
3. **The sentence-per-line copy has no visual line rhythm.** Soft wraps and real sentence ends look identical, so
   objectives, descriptions and situations merge into walls of text, worst on phones.

The brand geometry is also barely present. The stem appears only as the red marker in the lesson map. No ring appears
on any captured screen. The dome appears only inside paintings. So the identity rests on colour and paintings, not on
the designed geometry.

---

## Critical

### C1. The gate set cannot prove the quality bar: key screens and states are missing or wrong
- **Files:** `*-desk-06-404`, `*-phone-06-404`, and the whole set.
- **What I saw:** All four 404 captures show Django's debug page (`DEBUG = True`), so the designed `templates/404.html`
  was never captured or reviewed. The set also has no capture of:
  - an answered question (right, wrong, the verdict inside the option)
  - a reveal opening
  - a completed lesson
  - a passed result with the ring
  - the certificate on the night stage
  - sign-in code entry or email verification
  - any form error
  - an empty library or an empty journey
  - hover, focus or disabled states beyond one autofocused field
- **Why it matters:** The quality bar criteria "Memorable moments" (lesson opening, answered question, completed lesson,
  passed course, certificate) and "Detail" (every state in both languages) cannot pass on this evidence. The most
  expressive moments in the direction are exactly the ones nobody has looked at.
- **Fix:**
  - Recapture the 404, 403 and 500 pages with `DEBUG=False`.
  - Add captures, in both languages and on both devices, of: a right and a wrong answer on a single-choice and a
    multi-choice question, the reveal after an answer, the lesson-done state, the passed result, the failed result
    with retries left and with none, the certificate page, the code screen with a wrong code, sign up with each field
    error, and an empty home and journey.
- **Also:** The Arabic and English captures use different accounts with different progress (1 of 9 against 4 of 9, 25
  against 26 December), so screens cannot be compared pair by pair. Use one fixture state for both languages.

### C2. A soft wrap and a sentence end look the same, so sentences merge
- **Files:**
  - `*-desk-11-course` and `*-phone-11-course`: "What you will be able to do" is 17 lines on desk and 26 on phone with
    no visible boundary between objectives.
  - `*-desk-10-home` and `*-phone-10-home`: library descriptions; on the phone one row runs 9 lines.
  - `en-desk-31-lesson-v3-second`: the lead.
  - `*-phone-30-lesson-v3-first`: the situation boxes and the lead.
  - `ar-phone-31-lesson-v3-second`: the reading block.
  - `*-desk-22-step-about`: the aim textarea.
- **What I saw:** The owner's rule replaces end punctuation with a line break. But when a sentence wraps, the
  continuation line has the same indent and the same leading as a new sentence. For example, on the phone the line
  "قبل أن تخرج باسم الشركة" is followed by "لمن كتبت وماذا تقول وهل يحق لها أن" and nothing shows where one thought
  ends. In the English objectives, "...even when it seems to / come from a manager or an official body / Do not open
  links..." reads as one run.
- **Why it matters:** With no punctuation, line rhythm is the only signal of where a thought ends. This is the main
  legibility risk on every content screen, in both languages, and worst on the device most employees will use.
- **Fix:** Make every authored line its own block, then pick one of these two treatments and apply it everywhere:
  - a small gap between lines (about 0.4em) and tight leading inside a wrapped line
  - a hanging indent of about 1em on continuation lines (`text-indent` with negative padding, mirrored by logical
    properties)

  Then number the objectives as the direction asks ("what you will be able to do as numbered lines"), with the numbers
  in the mono voice. Test it with the longest Arabic objective at 320px.

---

## High

### H1. The Arabic voice system collapses
- **Files:** every Arabic screen. Clearest in `ar-desk-01-welcome` (hero), `ar-desk-02-signin` (heading),
  `ar-desk-10-home` (plate), `ar-desk-11-course`, `ar-desk-14-results`, `ar-desk-31-lesson-v3-second`, `ar-*-12-journey`.
- **What I saw, problem 1 (serif against sans):** Markazi at the 600 to 700 weights used for h1 and titles renders
  almost monoline. In a crop, "تسجيل الدخول" and "أكاديمية فنون حواء" are hard to tell from the Rubik buttons beside
  them. In English, Newsreader against Rubik is unmistakable. In Arabic, story against action barely registers.
- **What I saw, problem 2 (wide spaces in mono strings):** Every Arabic string set in the mono voice falls back to Rubik
  for its letters but takes the word space from Plex Mono, which has a fixed wide space. The result is visible double
  spacing:
  - "أكملت  4  من  9" and "تتعلم  فيها  الآن" (home plate)
  - "فن  الإتقان" (welcome eyebrow)
  - "الوعي  الأمني" (results eyebrow)
  - "سؤال  واحد" (course contents)
  - "المشهد  1" and "موقف  تقرر  فيه" (lesson scenario)
  - "ديسمبر  2026" (journey)
- **Fix:**
  - Never put Arabic words in the mono stack. For `:lang(ar)` measures, use Rubik with `font-variant-numeric:
    tabular-nums`, and keep Plex Mono only for the Latin digits by wrapping them, or give a mono family only to the
    digits with `unicode-range`.
  - Give the Arabic serif a visible role: set Arabic titles and leads in Markazi at 400 to 500, where its Naskh
    contrast shows; make the Arabic lead visibly larger than body (it is the same size now); and add about 0.1 to the
    leading for Arabic display.
  - Review it again with an Arabic reader at real size on a Windows screen, which is the fallback the research itself
    flagged.

### H2. The editor sheet follows the interface language, not the course language
- **Files:** `en-desk-22-step-content` against `ar-desk-22-step-content`, and `en-phone-22-step-content`.
- **What I saw:** The same Arabic lesson sentence ("كان كشف الرسالة الاحتيالية أسهل من قبل") renders in Rubik, larger
  and with English leading, when the author's interface is English. When the interface is Arabic it renders in Markazi,
  smaller and lighter (compared side by side at 2x). The lesson preview uses the Markazi version.
- **Why it matters:** The direction says "the sheet looks like the lesson... writing is already seeing" and "the course
  language sets the lesson". An English-interface author writing Arabic sees a different typeface from what employees
  will see.
- **Fix:** Put `lang` and `dir` of the course language on the sheet container (and on every block field). Add one test
  per interface and course language pair, four in all, that compares the computed font of a reading block in the sheet
  and in the lesson.

### H3. The course name is truncated in the lesson course line
- **Files:** `en-desk-30-lesson-v3-first` and `en-desk-31-lesson-v3-second` ("Marketing Basic" plus a faded "s" at 1440px
  wide), `*-phone-30` and `*-phone-31`, and `ar-desk-30-lesson-v3-first` (the final ي of "الأمني" faded).
- **What I saw:** A short course name is clipped with a fade even with hundreds of empty pixels beside it.
- **Why it matters:** The research recorded truncation as refused because of the punctuation rule. A clipped course name
  is also the first thing an employee reads on every lesson.
- **Fix:** Remove the fixed max-width or the mask. Let the name wrap to a second line on phones, or drop the name on
  phones because the track already shows the course.

### H4. The Creation Center is a second design system and still looks like the old studio
- **Files:** `*-22-step-about`, `*-22-step-content`, `*-22-step-assess`, `*-22-step-review` and `*-22-step-publish` (desk
  and phone), `*-21-studio-courses`, `*-20-studio-home`.
- **What I saw:**
  - A grey band (`--wash`) with a bordered white sheet: the card-on-grey admin layout.
  - Review lessons as nine bordered boxes, each with a meaningless "●" dot and an identical outlined "Open in the
    lesson" button.
  - Assessment as side-by-side radio cards.
  - Publish as boxes nested in an indented column (x=381 inside a section at x=290).
  - Step headings in Rubik bold, while studio home and courses use the Newsreader h1.
  - The active nav marked with a navy underline, where the employee side uses red.
  - Title Case nav ("Create Course", "Training for One Employee") against sentence case on the employee side.
  - "4 modules and 8 lessons" in English against "4 وحدات" in Arabic, while the vocabulary research says course, unit,
    lesson everywhere.
- **Why it matters:** The quality bar requires that "no page keeps an older look". An author moving from the preview,
  which is the employee look, back to editing changes visual worlds.
- **Fix:**
  - Drop the grey band and the sheet border; steps become ruled sections on white paper.
  - Turn bordered lists into index rows: number, title, measure in mono, and a text link for the action, aligned in
    one column.
  - Replace radio cards with full-width option rows like the lesson options, so authors and employees learn one
    control.
  - Use one heading voice for every studio h1.
  - Use one current marker (the stem or red, as in the employee bar) and sentence case in both bars.
  - Use "units" in English.

### H5. The five-step rail shows every step as done
- **Files:** `*-desk-22-step-*` and `*-phone-22-step-*`.
- **What I saw:** All five steps carry the same 4px navy bar, and the current step's bar is red. In this system navy
  means "action or done", so the rail claims that steps 3 to 5 are finished on a course where nothing has changed. The
  current step is told apart almost only by colour, red against navy at the same thickness.
- **Fix:** Use a hairline for "not yet", navy for "done", and the stem (a short thick vertical mark at the start edge)
  plus bold and `aria-current="step"` for "here". The research also warned that thick multi-bar steppers read as
  elaborate progress bars, so the hairline version is closer to the "numbered rail" in the direction.

### H6. The journey opens with KPI tiles
- **Files:** `*-desk-12-journey` and `*-phone-12-journey`.
- **What I saw:** Three ruled tiles, "Courses started 1 / Courses completed 0 / Certificates 0", with large slashed
  zeros in Plex Mono. This is the dashboard stat row that the direction refuses, and a big "0 Certificates" greets a new
  employee with a deficit.
- **Fix:** Replace the tiles with one sentence in the mono and sans voices, for example "1 course started" and
  "No certificate yet", or drop them and let the dated index carry the story. If a number stays, use a tabular figure
  without the slashed zero (`font-feature-settings: "zero" 0`).

### H7. The results page is a dump of identical links with a hole where the summary should be
- **Files:** `*-desk-14-results` and `*-phone-14-results`.
- **What I saw:**
  - About 110px of empty space between the title and the first row on desk and phone; it looks like an element that
    renders empty.
  - Eight rows of "You have not opened this lesson".
  - Nine rows of "A question you have not answered / What do you do", identical text pointing to nine different places.
  - Then the full course contents repeated underneath.
  - No count, no ring, no next step.
  - The course name above the title is set in mono as an underlined link, and in Arabic it gets the wide-space bug.
- **Why it matters:** This is where an employee learns how to pass. Nine identical link texts also fail WCAG 2.4.4 (link
  purpose).
- **Fix:**
  - Open with one line and the ring: "7 lessons and 9 questions left".
  - Then one numbered list grouped by lesson. Each item names the lesson and carries its own count, for example
    "Assessment 9 questions left", with a single link into the exact place.
  - Remove the duplicated contents, or fold them.
  - Identify where the blank band comes from and either fill it with the summary or remove it.

### H8. Phone header and nav wrap
- **Files:**
  - `en-phone-01-welcome`: "Sign in" breaks into "Sign / in" inside its button.
  - `*-phone-10` to `*-phone-14`: the employee bar takes three rows, about 140px (*reported fixed* to two rows).
  - `en-phone-20-studio-home` and `en-phone-21-studio-courses`: the studio nav wraps to three lines, "Training for /
    One / Employee", and the studio chrome plus the rail takes about 210px before any content in every phone step.
- **Fix:**
  - Use `white-space: nowrap` on bar buttons.
  - Give the studio nav shorter labels, for example "New course", "Courses" and "One employee" (Arabic
    "دورة جديدة", "الدورات" and "لموظف").
  - On phones fold the studio language toggle into the step bar, and keep only the current step name and the
    01 to 05 numbers.
  - Verify the reported two-row fix at 320px in both languages.

### H9. The course dossier sets a sentence in mono and shows an unlabelled percent
- **Files:** `en-desk-11-course` and `en-phone-11-course`; `ar-*-11-course` for the second problem.
- **What I saw:**
  - "Every employee who uses email or a phone or work accounts with no technical background needed" is set in Plex
    Mono in a 170px column and wraps to six lines. That is prose in the measure voice.
  - The hero measures read "9 lessons 43 minutes 75 percent" right above a learner who is 1 of 9 done. "75 percent" is
    the pass mark but reads as progress.
- **Fix:**
  - Set the "Who it is for" value in the sans and keep mono for the duration, pass mark and lesson count only.
  - In the hero write "pass mark 75 percent" ("درجة النجاح 75 بالمئة"), or move the pass mark to the facts column and
    put the learner's ring in the hero.

### H10. The account chevron is mirrored the wrong way in Arabic
- **Files:** `en-desk-10-home` (down caret) against every Arabic employee screen, `ar-desk-10` to `ar-desk-14` and the
  phone versions (left-pointing caret "<").
- **What I saw:** A disclosure that opens downward is shown pointing sideways in Arabic. This is mechanical mirroring.
- **Fix:** Use the same down caret in both directions (it is not directional). Mirror only icons that mean reading
  direction.

### H11. Step 1 squeezes the author's main field beside a preview of a component employees never see
- **Files:** `*-desk-22-step-about` and `*-phone-22-step-about`.
- **What I saw:** The course aim textarea is about 268px wide, with the Arabic aim wrapping to 15 or more lines and
  running below the fold. Next to it, a 420 by 520 navy card labelled "The finished card" takes most of the width. No
  captured employee screen shows this card: home uses the index row and the next-step plate, and the course page uses
  the dossier.
- **Fix:**
  - Give the field the reading width.
  - Show the preview below, or in the margin column at a small size, and show what employees actually get: the home
    library row and the dossier header, rendered through the employee templates.
  - If the card is a real employee surface that is not in this set, capture it.

---

## Medium

### M1. Every page shouts
- **Files:** `en-desk-04-password` ("Choose a new password" on two lines), `en-desk-03-signup` ("Create an account" on
  two lines), `*-desk-05-check`, `*-desk-10-home` ("Good morning Local" at about 72px), `*-desk-12-journey`,
  `*-desk-13-account`, `*-desk-21-studio-courses`, and the 96px lesson titles.
- **What I saw:** The display h1 is 64 to 96px on utility pages as well as on stage pages. On entry pages the heading
  pushes the form down. On home the greeting outranks the next step, which the direction says comes first.
- **Fix:**
  - Add a utility heading size of about 36 to 40px English and 44 to 48px Arabic for entry, account, check, journey
    and the studio.
  - Keep the large display only for stages: the welcome, the course dossier, the lesson opening and the certificate.
  - On home make the greeting a small line and let the next-step plate carry the page.

### M2. No shared left edge between pages
- **Files:** `en-desk-02-signin` (form at 177, lockup and footer at 48), `en-desk-05-check` (352), `en-desk-13-account`
  (400), `en-desk-14-results` (147 on a 1262px render), `*-22-step-*` (290), `en-desk-30-lesson-v3-first` (opening at
  168, reading column at 504).
- **What I saw:**
  - Inside the lesson, the opening block does not align with the reading column below it, in both languages.
  - The reading column holds three widths: details and notice at about 556px, question rows at about 710px, text at
    36rem.
- **Fix:**
  - Put every page on the 12-column grid with two named starts, the page start and the reading start, and align the
    lesson opening to the reading column.
  - Inside the reading column, use one measure for text, notice and details, and let questions run to the column edge
    on purpose.

### M3. Index rows are not as exact as the direction promises
- **Files:** `en-desk-10-home`, `*-desk-11-course`, `*-desk-14-results`, `*-21-studio-courses`, `*-12-journey`.
- **What I saw:**
  - In home library rows the number aligns to the top, the painting to the middle, the text to the top and the
    button to the middle. On phones the painting is *reported fixed*; desk is still mixed.
  - In course contents the "2 questions" column shifts by about 40px between "Done" and "Not opened" rows in both
    languages, because the state word sets the end edge.
  - State is shown with small squares that look like checkboxes: empty for not opened or published, filled for done
    or open to employees. In the studio list the empty square means "Version 4 published", which reads as "not done".
- **Fix:**
  - Use a fixed-width state column and align every row element to the first baseline.
  - Replace the squares with the direction's own shapes: the ring for progress or completion, the dome for finished
    or published. Keep the words.

### M4. The two lessons open the same way, and the night stage is spent elsewhere
- **Files:** `*-desk-30-lesson-v3-first` against `*-desk-31-lesson-v3-second`, and the phone versions.
- **What I saw:**
  - Both openings are an eyebrow, a giant title, plain lead lines and a hairline. The quality bar asks that no two
    consecutive lessons share an opening pattern, and here the difference only starts in the block after the opening.
  - The lead is the same size as body text, although the direction calls for a large serif lead.
  - The night stage, reserved for the lesson opening, the passed course and the certificate, is not used for the
    opening. It is used for a scenario block in the middle of Arabic lesson 2 (`ar-*-31`).
- **Fix:**
  - Set the lead one step larger than the reading text.
  - Give the opening its declared variants, for example a document-first opening for lesson 2 that starts on the
    supplier email.
  - Either put the opening on night or keep night out of lesson bodies; set the scenario on paper with the ruled
    situation frame.

### M5. More than one filled action per page
- **Files:**
  - `*-desk-30` and `*-desk-31` lessons: two "Check answer" buttons plus "Next lesson", all filled.
  - `*-desk-01-welcome`: two filled calls to action.
  - `*-desk-11-course`: a filled language segment beside the cream main action.
- **Fix:** Leave "Check answer" outlined, or disabled with its words, until an option is chosen. Fill only "Next lesson"
  once the lesson is complete. Make the language segment's selected state a navy underline or a stem, not a fill.

### M6. "Optional" on every practice question
- **Files:** every question in `*-30` and `*-31`.
- **What I saw:** The label sits right under the prompt. The direction asks that every lesson make the employee commit
  before it explains, and the label invites skipping.
- **Fix:** Drop the label from practice questions and say only what counts (for example "Not scored"), or show nothing
  at all and keep the scored or not-scored distinction for the assessment.

### M7. Password recovery heading names the wrong step
- **Files:** `*-desk-04-password` and `*-phone-04-password`.
- **What I saw:** "Choose a new password" ("كلمة مرور جديدة") heads the screen that asks for an email to send a code.
- **Fix:** Head this step "Reset your password" ("استعادة كلمة المرور"), keep "Choose a new password" for the screen
  after the code, and add one line saying that a code will come to this email.

### M8. The certificate check page is the plainest page in the product
- **Files:** `*-desk-05-check` and `*-phone-05-check`.
- **What I saw:**
  - About 75% of the screen is empty, with no stage, no hint of what a valid result looks like and no footer.
  - The button is short, while every other form uses a full-width button.
  - The header differs: it has a rule, and on the phone the tagline is hidden.
  - Phone margins are 20px instead of 16px.
- **Why it matters:** It is the only page outsiders see.
- **Fix:** Use the entry layout (paper form beside the night panel) or a centred document frame, a full-width button,
  and the shared header and margins. Capture a valid result and an invalid one.

### M9. Entry pages: the stage disappears on phones and repeats on desk
- **Files:** `*-desk-02` to `*-desk-04` and `*-phone-02` to `*-phone-04`, and `*-01-welcome`.
- **What I saw:**
  - On phones the whole night stage is dropped, so entry becomes a bare white form with a small logo.
  - On desk the same six-tile mosaic appears on all four entry screens and the welcome. It crops each painting to a
    square and reads as a decorative card grid, not as works.
  - The tagline appears twice on desk: once in the lockup and once in the panel.
- **Fix:**
  - On phones add a short night band above the form with one painting and the tagline.
  - On desk show one painting whole, or rotate one per screen, instead of the mosaic.
  - Keep the tagline in one place.

### M10. The welcome page is a marketing landing page
- **Files:** `*-desk-01-welcome` and `*-phone-01-welcome`.
- **What I saw:**
  - A split hero (headline, call to action and image mosaic), a three-step "How to join", a library, then the call
    to action again. That is the "split hero with call-to-action buttons" the research lists under patterns to avoid.
  - The English eyebrow sets the tagline in Plex Mono with tracking, which is the measure voice used for a slogan.
  - Library rows use about 40% of their width.
- **Fix:**
  - Lead with the library as the object, a dossier-like index of the four courses with the paintings whole, and one
    line on how to join.
  - Set the tagline in the serif.
  - Give library rows the dossier facts column on the end side instead of empty space.

### M11. Account page loose ends
- **Files:** `*-desk-13-account` and `*-phone-13-account`.
- **What I saw:**
  - An unexplained painting, cropped to 160 by 120, hangs under "Saved on this device".
  - The bar drops "My journey" on this page only, while home and the journey show both links.
  - On the phone the email breaks at the hyphen ("learner- / en@example.test").
  - The page mixes a Save button for language with instant save for motion.
- **Fix:** Remove the painting or give it a meaning. Keep the nav identical on every employee page. Let the email
  column take the full width on phones. Label both save behaviours, or make both instant.

### M12. Studio course list details
- **Files:** `*-desk-21-studio-courses` and `*-phone-21-studio-courses`.
- **What I saw:**
  - The "Archive" link sits about 12px below "Preview" (confirmed at 2x).
  - Dates are in the sans, not the mono.
  - Time reads "8 48" in the list but "08 48" in the step bar.
  - "Continue" is ambiguous on a published course.
  - In the English interface on phones, Arabic titles align right while their facts align left in the same row.
- **Fix:**
  - Align the actions to one baseline.
  - Use one time format in the mono ("08 48").
  - Rename the action "Edit" ("تحرير").
  - Align bidi titles to the row's start with `text-align: start` on the row, not on the title.

### M13. Studio toolbar
- **Files:** `*-desk-22-step-*`.
- **What I saw:**
  - The language toggle text sits at the top of its box instead of the middle.
  - The toggle is 38px high against 40px buttons.
  - "English 100 percent" is cryptic.
  - The course painting placed right after the logo reads as a second logo.
- **Fix:** Centre the labels and give the toolbar one height. Write the toggle as "English ready" or "الإنجليزية جاهزة",
  and keep the number only when it is under 100. Move the course painting after the course name, or drop it.

### M14. Arabic course name in the studio lockup reads as misspelt
- **Files:** `ar-desk-22-step-*` and `ar-phone-22-step-*`.
- **What I saw:** At the lockup size "الوعي الأمني" renders as "الوعى الأمنى": the dots of the final ي vanish (confirmed
  at 3x). In the English interface the same string keeps its dots.
- **Fix:** Set this line in Rubik (it is interface text, not story), or raise it to at least 16px, and check final ي in
  every face and size used for Arabic names.

### M15. Phone studio rows crowd
- **Files:** `en-phone-22-step-review`, `ar-phone-22-step-review`, `*-phone-22-step-publish`.
- **What I saw:**
  - A 200px button sits beside the text, so Arabic lesson titles wrap to three lines and "Names its sources 4
    sources" wraps to three.
  - The publish states wrap to four lines.
  - The English copy itself is broken: "Names its sources 4 sources".
- **Fix:** Put actions under the text on phones. Write "4 sources named" ("4 مصادر").

### M16. Accessibility risks visible in the images
- **Lesson track:** unfilled and current segments sit near 1.3 to 1 against white, under the 3 to 1 asked for meaningful
  graphics (`*-30`, `*-31`).
- **Five-step rail:** the current step is mainly colour (H5).
- **Small touch targets:** text links are under 44px high on phones: "Forgot your password", "Archive", "Previous
  lesson", the language links (`*-phone-02`, `*-phone-21`, `*-phone-31`).
- **Focus:** the focused email field shows only a thicker border, not the specified 2px outline with a gap
  (`*-02-signin`).
- **Repeated link text:** see H7.
- **Fix:** Use darker unfilled segments, pad touch links to 44px, and draw the focus outline as specified.

### M17. Home plate details
- **Files:** `*-desk-10-home` against `*-desk-11-course`, and `*-phone-10-home`.
- **What I saw:**
  - The next lesson title in the plate is set in the sans, while lesson titles are serif elsewhere.
  - The painting sits on the start side on the home plate but on the end side in the course dossier.
  - The plate is the familiar "continue learning" banner of LMS dashboards.
- **Fix:**
  - Set the next lesson title in the serif.
  - Put the painting on the same side in every plate.
  - Make the plate feel like the course page's night plate, not a banner: drop the box edge, use full-bleed night
    across the grid, and show the painting whole with the ring and the count.

---

## Low

1. "03" beside "The course library" (`*-10-home`) is a number with no label. Write "3 courses" or remove it.
2. "Not enrolled yet" is set in navy, which means action or done (`*-10-home`). Use ink-soft.
3. Lessons show double hairlines: the opening rule plus a block rule about 40px apart (`*-30`, `*-31`). Keep one.
4. The welcome page's "How to join" joins its steps with 1 by 10px stems that are practically invisible. Make the stem
   a real connecting line or drop it.
5. The labels "Notice" and the results eyebrow are set in mono. Labels that are words belong in the sans.
6. "Enrolled on 26 December 2026" (`*-11-course`) is in the sans. Dates belong in the mono.
7. Studio home shows only the "Create a new course" line, with 75% of the page empty. The direction puts the author's
   courses below it as a ruled index (`*-20-studio-home`).
8. The step 4 heading "Review and preview" sits over a list that is only about sources. The six checks the subtitle
   mentions are not in view (`*-22-step-review`). Show the checks first or retitle the section.

---

## Answers to the eight questions, per area

| Area | Generic patterns left | Hierarchy | Type | Consistency | Arabic and English | Phone | Accessibility |
|---|---|---|---|---|---|---|---|
| Welcome | split hero, mosaic, how-it-works, repeated call to action (M10) | two filled calls to action | mono slogan, Arabic hero reads sans (H1) | tagline twice | mirrored well, wide spaces in the Arabic eyebrow | "Sign / in" wraps (H8) | fine |
| Sign in, sign up, recovery | split auth with mosaic (M9) | heading too large (M1), recovery heading wrong (M7) | Arabic heading close to sans | three left edges (M2) | mirrored correctly, show control on the end side | stage lost (M9) | focus style (M16) |
| Check | plain form | empty (M8) | fine | header and margins differ | fine | short button | fine |
| 404 | not captured (C1) | | | | | | |
| Home | continue banner, button column (M17, M3) | greeting outranks the next step (M1) | lesson title in sans in the plate, Arabic mono spaces (H1) | painting side flips | chevron (H10) | 9-line rows (C2) | fine |
| Course | none major | strong dossier | mono sentence, unlabelled percent (H9) | contents column drift (M3) | good mirroring | objectives wall (C2) | state squares look like checkboxes |
| Journey | KPI tiles (H6) | rows mostly empty | slashed zeros | icons unexplained | wide spaces | fine | fine |
| Account | orphan painting (M11) | fine | fine | nav differs (M11) | fine | email break | fine |
| Results | dump of links (H7) | blank gap, no summary | mono eyebrow | duplicated contents | wide spaces | very long | link purpose (H7) |
| Studio home and courses | search-bar input, button column | empty home (L7) | serif h1 against sans step h1 (H4) | Title Case, navy marker (H4) | right-aligned Arabic titles in the English interface (M12) | nav wraps (H8) | small links |
| Five steps | grey band, sheet, radio cards, boxed lists (H4) | aim field squeezed (H11) | editor face per interface language (H2) | rail state (H5) | misspelt lockup (M14) | crowded rows, heavy chrome (M15, H8) | rail by colour |
| Lessons | bordered situation box is fine; accordions are standard | three filled buttons (M5) | lead not large (M4) | widths vary (M2) | the same openings in both languages | course name clipped (H3) | track contrast (M16) |

## Is it one coherent, distinctive system?

**Not yet.** The English employee screens come close, and they do not look like an ordinary internal training site.
The Arabic screens look plainer, because the voice system barely shows and the mono spaces read as errors. The Creation
Center looks like another product.

**The three changes that would most raise it:**

1. **Give the line-per-sentence copy a visible rhythm everywhere (C2).** It is the single most visible quality problem.
   Fixing it once in the reading and description styles improves home, course, lessons and the studio in both
   languages.
2. **Make Arabic first-class in the type system (H1, H2, M14).**
   - No Arabic in the mono stack.
   - Markazi at weights and sizes where its contrast reads, with a larger lead.
   - The sheet and every lesson set by the course language.

   Arabic is the main language of the employees, and today it carries less of the identity than English.
3. **Bring the Creation Center onto the employee system and put the geometry to work (H4, H5, H11, M3).**
   - Paper and rules instead of the grey band and boxes.
   - One heading voice, one current marker (the stem) and one vocabulary.
   - The ring for progress and completion on the home plate, the dossier and the results.
   - The dome for finished or published.

   Today the shapes the direction builds the identity on are almost absent from the interface.

## What already works and should be kept

- The course dossier hero on desk: night plate, measures, serif title, one cream action, the painting bleeding off the
  grid.
- The lesson margin map with the red stem on the start edge, mirrored correctly.
- Practice options as full-width ruled rows with large targets.
- The situation set apart as a document.
- The next-lesson plate.
- The single-sentence state words in the course contents.
- The Arabic and English entry forms, which keep the show control on the end side and the labels on the start side
  without mirroring errors.
