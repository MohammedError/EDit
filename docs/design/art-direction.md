# Pause / تمهّل: art direction

> **Working title: "Margin notes" (هوامش).** Pause is about the moment between seeing something and acting on it.
> This direction treats the product like a printed long-read that the reader marks up with an editor's red pen.

## 1. Why the previous design looked generic

The 2026-12-06 screens worked, but they read as a template. In detail:

| Symptom | Why it reads as "template" |
|---|---|
| Fog-grey background, dark-teal buttons, one saffron accent | This is the default "trustworthy SaaS" palette. Everything sits in the same mid-tone, so no contrast does any work. |
| One geometric sans everywhere: Readex Pro, plus Reem Kufi for headings | There's no typographic voice. Reem Kufi's Latin is set too tight ("Beforeyou"), so the English headline looks like a logo, not a sentence. |
| Hero split into headline left and a list right, then the same footer | This is the most common landing layout on the web. The page has no idea of its own. |
| Each scene: a rounded tinted panel, a rounded phone card, a yellow circle | The same three boxes on all five pauses, as nested cards. The phone mock-up is a cliché, and the circle button is a toy. |
| A row of saffron "bars" icons beside every list item | The decoration repeats until it means nothing. |
| Rounded filled and outlined buttons, boxed notices with a coloured side | These are stock component-library defaults. |
| Certificate: an image in a bordered box, stacked buttons, a URL in a grey box | It reads like a settings form, not a moment of achievement. |
| Arabic: a mirrored copy of the English layout in a Kufi face | Arabic was handled, not designed. |

## 2. The idea

**The reader is the editor.** Every scam is a piece of copy written to rush someone. Pause hands the reader a pen.

- **The rush is dark:** a situation arrives on a full-bleed ink band, with a thin vermilion line running out like a
  fuse. It's the only dark surface in the product, kept for the moment of pressure.
- **The pause is light:** pressing Pause turns the band to paper. The clock stops, and the situation becomes a
  document the reader can mark up. Warning signs get circled in red pen, wrong answers are struck through, and notes
  appear in the margin.
- **The habit is a pull quote:** each pause ends the way a chapter of a good magazine story ends, with one sentence
  set large.

Everything else is typography, space and rules, the way printed matter is made.

## 3. Typography

| Role | Latin | Arabic | Why |
|---|---|---|---|
| Display and reading | **Newsreader** (Production Type, OFL), variable optical size and weight, plus an italic | **Markazi Text** (Borna Izadpanah, OFL), variable weight | Both were drawn for news reading on screens. Markazi is a modern Naskh with real editorial authority, not a mirrored sans. |
| Interface: labels, buttons, fields | **IBM Plex Sans Arabic**, which carries matching Latin | **IBM Plex Sans Arabic** | One interface voice designed for both scripts. It is quiet and technical next to the serif. |
| Evidence: addresses, numbers, codes, certificate IDs | **IBM Plex Mono** | **IBM Plex Mono** | The look-alike link is easier to catch when every character has the same width. The mono face also marks found evidence. |

Rules:

- **Contrast comes from family and size, not colour.**
  - Headlines are serif: light weight in Latin, medium weight in Arabic.
  - The interface is a small sans; evidence is mono.
- **Arabic is set about 12% larger than Latin, with more leading** (1.75 against 1.55 for running text), because
  Naskh has a smaller apparent x-height.
  - Arabic is never letter-spaced and never set in capitals-style tracking.
  - Kashida is never used for justification.
- **Line length:** 34–40em for reading text, and headlines balanced (`text-wrap: balance`).
- **Latin emphasis uses the italic;** Arabic emphasis uses weight and the pen colour.
- **Chapter numbers use Arabic-Indic digits in Arabic** (١–٥) and old-style figures in English. Codes, dates,
  certificate numbers and scores stay in Western digits in both languages, because people type and compare them.

## 4. Colour

| Token | Value | Use | Contrast |
|---|---|---|---|
| `--paper` | `#F3EFE7` | the page: uncoated paper, warm, never white | – |
| `--sheet` | `#FBF9F4` | a document placed on the page (a situation, a field) | – |
| `--ink` | `#17150F` | text, rules, the rush band | 15.9:1 on paper |
| `--ink-2` | `#55504A` | secondary text | 7.0:1 |
| `--ink-3` | `#6B655C` | metadata | 5.0:1 |
| `--rule` | `#CDC7BB` | hairlines | decorative |
| `--control` | `#8A8377` | field and control edges | 3.3:1 (non-text, WCAG 1.4.11) |
| `--pen-night` | `#F06A4E` | the fuse and marks on the ink band | 6.0:1 on ink |
| `--pen` | `#C2321A` | the editor's pen: marks, strikes, errors, the fuse | 4.9:1 on paper (text in the pen colour is set at 600 weight) |
| `--pen-wash` | `#F3D8CD` | the highlighter behind a found sign | – |
| `--go` | `#1F5F3E` | a correct answer, a valid certificate | 6.6:1 |

- **Two colours do almost all the work: ink and paper.**
  - The pen colour is for marks the reader makes and for things that go wrong.
  - Green is used in exactly two places: a correct answer and a valid certificate.
- **No gradients, no glows, no shadows.**

## 5. Composition

- **A 12-column page with generous outer margins.**
  - On wide screens a margin column (3 columns) on the reading-start side holds chapter numbers, labels and notes;
    the reading column takes 7.
  - In Arabic the margin is on the right because Arabic reads from the right. That follows from the reading
    direction; it isn't mirroring for its own sake.
- **Hairline and heavy rules replace boxes.**
  - A heavy 3px ink rule opens a section; 1px hairlines separate rows.
  - Nothing sits in a rounded container.
  - Border radius is 0 across the product. The one exception is the SMS bubble, which depicts a real object.
- **Every screen has one job and one primary action.** Secondary actions are text links, not ghost buttons.
- **The running head:** inside the journey, a book-style running head ("Five Pauses · 2 / 5") replaces the progress
  widget. Five thin segments sit under it: the current one in pen, the finished ones in ink.

## 6. Screens and their purpose

| Screen | Composition |
|---|---|
| Landing | A cover. One sentence at magazine-cover size, a heavy rule, then three columns: the premise, the contents (five numbered pauses), the start. |
| Email, code, name | A form page: one large field each, with the label set like a question. The code is set in mono with wide tracking. |
| How it works | A three-step triptych with large numerals, divided by vertical rules. |
| Pause 1: the urgent message | The SMS arrives at night (ink band). Paused, its text becomes copy to circle. |
| Pause 2: the helpful caller | A transcript set like a script: speaker in the margin, lines as quotations, a call timer. |
| Pause 3: the leaked password | A breach notice set like a newspaper clipping: kicker, serif headline, standfirst. |
| Pause 4: the look-alike link | Addresses set large in mono, one per row, so the substituted character is visible. |
| Pause 5: the minute after | An address bar printed in mono, then the recovery steps, numbered as the reader orders them. |
| What to keep (each pause) | The chapter end: headline, two short paragraphs, the habit as a pull quote. |
| Questions | An exam paper: a large question numeral in the margin, options lettered (A–C / أ–ج) on hairline rows. A wrong choice is struck through in pen. |
| Result | The score at display size (`4 / 5`), the verdict beneath, nothing else competing. |
| Certificate | Like a museum label: the certificate large, a caption with number, name and date, then the downloads as a typographic list. |
| Verify (public) | A register entry: the verdict word at display size, a ruled table of facts, the search field above. |
| Errors, offline, expired link, not found | A short statement in the display face, one sentence of help, one action. The pause mark appears only here, drawn thin. |
| Loading | The two bars of the mark breathing, and nothing else. |

## 7. Motion

- **Screens enter** with a 420 ms rise-and-fade, staggered by 40 ms per block, then everything stays still.
- **The fuse:** while the rush band waits, a 2 px vermilion line drains across its top edge.
- **The pause:** a full-screen paper wipe with the two bars at the centre (520 ms). The band behind turns from ink
  to paper.
- **Pen marks are drawn:**
  - a circle scales in around a found sign;
  - a strike-through draws across a wrong option, left to right in English and right to left in Arabic.
- **Reduced motion:** with `prefers-reduced-motion`, all of this is instant. No information is carried by motion
  alone.

## 8. What we will not do

- No gradients, glows, blobs, decorative circles or badges.
- No icons beside list items. No rounded cards, nested panels or drop shadows.
- No headline followed automatically by a paragraph and a button: each screen is composed for its job.
- No sentence ends in an exclamation mark, and the copy has no marketing adjectives.

## 9. Voice and punctuation

The copy should read as if an editor wrote it. Each language is written on its own, not translated line by line.
These rules apply to the interface strings (`web/src/js/strings.js`), the scenes and questions
(`content/awareness/experience.json`) and the certificate.

- **No full stop at the end of display text and controls.** That covers:
  - headings, scene titles and headlines;
  - pull lines (the habit under each pause and on the certificate);
  - kickers, labels, buttons and links;
  - one-sentence hints, status lines and inline errors;
  - answer options and the order steps.

  A headline made of two real sentences keeps its inner full stop ("Mistakes happen. Speed matters more than
  embarrassment"), but no final one.
- **Body text keeps normal sentences.** Leads, notes, feedback and explanations end with a full stop. Two sentences
  in one message both take one.
- **No semicolons.** In English, use "and", "so", "because", or two sentences. In Arabic, connect clauses with و, فـ,
  بل, ثم or لأن, as written Arabic does, instead of ؛ or a run of short clipped sentences.
- **Colons only to introduce something:** a list ("four warning signs: …") or the right answer after a question. A
  colon is not used as a dramatic hinge between two clauses.
- **Commas only where reading needs them.** English follows British style (no serial comma: "NCSC, NIST and CISA").
  In Arabic, items joined by و take no comma unless they are long phrases.
- **No fragments for effect.** Write "You're close. Look back at these pauses…", not "Close. Revisit…". Feedback
  doesn't repeat the verdict above it ("Right" is already the label, so the text doesn't start with "Right.").
- **Situations are in-world.** The text messages, calls and emails inside a pause are written like the real thing
  and keep their own punctuation.
- **Ellipsis only for work in progress** ("Sending…").
- **Numbers and evidence:** Western digits in both languages for scores, codes and dates. In Arabic, counts that
  change avoid number agreement problems ("تبقّى لك {n} من المحاولات").

## 10. Creator credit

Pause was created by the EVE'S ARTS team. The credit is discreet on the site and distinct in email, and it never
replaces the Pause mark (the two bars and the name), which stays the only logo.

- **Site footer, both pages:** "Created by the EVE'S ARTS team" / "من تطوير فريق EVE'S ARTS", set in the footer's
  own text style. The name sits in a left-to-right isolate and is never translated.
- **Sharing a link:** `og:site_name` and `author` are "EVE'S ARTS". The shared description ends with the credit in
  both languages (`scripts/build_web.py`).
- **Every email:** a dark band (the email's own teal, `#0F2F2E`) under the message, with the label in saffron ("Created
  by" / "من تطوير") and the name set in a serif: "EVE'S ARTS *Team*" / "فريق EVE'S ARTS". The plain-text version
  has the same credit after the signature line. The instructions, codes, links and attachments are unchanged
  (`templates/emails/outbox/message.html`, `apps/outbox/copy.py`).
