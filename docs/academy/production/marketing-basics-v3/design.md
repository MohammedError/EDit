# Design: Marketing Basics, program version 3 (`marketing_basics_v3.py`)

Written 25 December 2026 for the creative refoundation. Starts from `marketing_basics_v2.py` (live as version 4 of the
course). Objectives م1 to م6 (`../marketing-basics-v2/brief.md`), the module structure, the alignment matrix and the whole
assessment are unchanged. What changed is how each lesson opens, makes the learner commit, reveals and ends.

## Course-level decisions

- **Concept kept: the draft desk** (`../marketing-basics-v2/concepts.md`), made literal in every lesson instead of only
  in the summary and the last two lessons (audit Part C).
- **One recurring work situation instead of seven businesses.** The lessons follow one message of the company across its
  life: the post (L1), its headline (L2), the full ad (L3), the reviews and the creator post around the launch (L4), the
  sending list (L5), the goal (L6), launch day (L7). The offer is never named or described, so no product, result or
  incident of the company is invented (the risk that sank concept ب). Case data inside situations (two hours, 15 riyals,
  450 customers, 300 numbers, twenty thousand views) is exercise data, not company fact. Two safeguards make the
  hypotheticals read as hypotheticals: the summary now says the drafts are examples for practice and not real offers,
  and the only past event (L6) opens with «تخيل» / "Picture". No named characters.
- **Platform used:** reveal paragraphs (`reveal=True`) after practice questions, one branching scenario (L4), the lead
  (first text) and the closing (last text or notice before sources) in every teaching lesson, and the improving-draft
  convention (first line of the situation starts with «مسودة» / "The draft") in five practice questions whose options are
  rewordings: L1 Q1, L2 Q1, L3 Q2, L4 Q1, L7 Q3. No other practice situation starts with «مسودة», so a draft layer can
  never be attached to options that are not rewordings (L7 Q4 was rewritten for this). The lessons work on their blocks
  alone: no lesson depends on an experience layer, and the retired decision path, explorer and rule layers are not used.
  Only existing blocks; no image.
- **Core content is never only behind a reveal.** Every reveal is followed by visible text, steps or a closing that
  carries the same principle, because practice questions are optional.
- **The law sits in details blocks** (one reference drawer per lesson that needs it) and in the sources. The Consumer
  Protection Law always reads as published on 27 November 2026 and in force 180 days later; the wording varies per lesson
  instead of one repeated sentence. PDPL duties are written as duties of the company that sends (L5 details). "In force
  today" for the PDPL was dropped: no opened page states its in-force date (see `claims.md`).
- **Feedback** gives the consequence in the option's own terms; no line restates the choice as "You ...". Stems vary;
  no practice stem is a bare «ماذا تفعل».
- **Arabic:** Modern Standard Arabic written first, masculine generic second person as in version 2, no legal lists of
  lines starting with «وأن». **English:** written for its reader, "they" as the generic pronoun, no possessive
  workarounds ("the X of your Y" removed, including in four scored items, `scored-changes.md`).
- **The seven pre-send questions** are now exactly seven (version 2 had six lines with two ideas in one) and open L7 as
  the tool the four drafts are judged with.
- **Lint:** 0 errors, 0 warnings (`lint.txt`). The notes are explained at the end of this file.
- **Revision 1** (`revision-1.md`) applied the review cycle 1 findings: every figure marked as an example on its own
  line, ت4 English rebalanced, L5 ending on the manager line, repetition cut in L1, L3 and L6, English and Arabic line fixes.

## Lessons

| # | Objective | Personality and why | Opening (lead) | How the learner commits | Ending (closing) |
|---|---|---|---|---|---|
| 1 لمن هذه الرسالة | م1 | **Workshop**: the objective is to produce something usable, a message aimed at one reader | The artifact: the one-line «عرض لكل الناس» post, and the tension "nothing wrong, yet it tells no one it is for them" | Rewrites the draft line (improving draft), then the reveal; then writes the one-line reader description for a second offer | Notice: write for one reader you can describe; if you cannot, the draft has not started |
| 2 ما الذي يميز العرض فعلا | م2 | **Investigation**: telling a provable advantage from praise and hearsay | A question: which of what the team says could you prove to a customer who asks | Opens a case file of three notes (details), picks the headline (improving draft), reveal names each note; then answers the colleague about an award | Notice: the two questions, can I prove it and can the customer check it (kept from v2) |
| 3 كل ادعاء يحتاج دليلا | م3 | **Discovery sequence**: replaces the belief that only sentences with numbers are claims | A puzzle: three lines and two pictures, and not every claim is written | Marks the claims in the full ad (multiple choice, one decorative picture as a real non-claim), reveal: the certificate picture is a claim; then the "no fees" line is rewritten (improving draft), reveal: the price decided on is not the price paid | Text: read the draft as the customer will; whatever they will believe needs evidence before anyone reads it |
| 4 التوصيات والمراجعات | م4 | **Decision path**: the right move competes with a tempting compromise (reviews written under our own names) | A colleague's message two days before launch: ten five star reviews tonight, "nobody gets hurt" | Plays the branching scenario (good and poor endings, the compromise path shown to fail); then rewrites a paid creator post (improving draft) and reads the reveal | Notice: a reader trusts a recommendation because they think nobody gains; when someone does, the reader has a right to know |
| 5 هل وافق | م5 | **Discovery sequence on one list**, as the audit recommended: three moments of the same sheet, each a prediction then a reveal | A scene with numbers: three hundred numbers from a competition, the message ready tonight | Decides what to do with the sheet, then which items the message must carry (multiple choice), then what to do with a reply «أوقفوا رسائلكم» | Text: having a number does not mean its owner wants your messages; consent first, stop straight after the request |
| 6 كيف تعرف أنها نجحت | م6 | **Story in frames**: makes the consequence of no goal felt, then the procedure | An imagined Sunday meeting where two true numbers settle nothing and the manager asks what we wanted | Predicts what would have settled the argument, reveal: both numbers are true, nobody chose one before launch; the steps (order practice); writes a goal for the next campaign | Notice: write the goal before you start; that keeps the meeting after the campaign short (closes the opening scene) |
| 7 مراجعة مختلطة | م2 to م6 | **Mixed review** at the desk | The tool first: the seven questions as a notice, then "four drafts in one hour, each fails one question" | Four mixed drafts (م4, م6, م3, م5); right-option feedback names which of the seven questions caught it | Text: keep the seven questions where you write; one you cannot answer goes to your manager before sending |
| 8 التقييم | all | Unchanged presentation (audit Part F, item 3 and M8) | The v2 intro, kept | Nine scored items, one attempt, 7 of 9 | None, as in v2 |

Consecutive openings differ: artifact, question, puzzle, colleague message, scene with numbers, imagined story, tool.
Consecutive block shapes differ (L3 and L5 are similar but not adjacent).

## What changed from version 2, lesson by lesson, and why

- **L1.** Was P T P: cold question, SBA named in the text, the same aphorism twice. Now a lead, a draft rewrite whose
  options are rewordings (the draft can improve), a reveal, a visible rationale drawn from SBA S10 ("Your business won't
  be for everybody") and S11, a second practice on describing a reader (the car wash removed), and a closing. Companies
  against individuals is avoided (scored ت1). Why: audit B M1 and D1, D2, D5, D7.
- **L2.** Was P T N P with three lines of law in legal register. The "best in the city" draft (the audit's best opening)
  is kept but reached through a case file of three notes; the law moved into a details block with the date once; the
  two-question notice became the closing; the award practice kept with replies instead of reported speech. Why: audit B
  M2 (guided investigation), A4.
- **L3.** Was T P S P, opening on seven lines of law. Now opens on the puzzle; the implied-claim picture (the audit's
  cleverest idea) is the reveal instead of the fourth item of a list; the dead option «تواصل معنا» replaced by a
  decorative picture, a real non-claim; the "no fees" draft kept and now improvable; the law and the FTC example in
  details, with the FTC reading of pictures added from the reopened FAQ. Why: audit B M3 (red pen), A7, Appendix 1.
- **L4.** Was P T S P with four lines of law and both dilemmas as single questions. The colleague's five-star proposal is
  now a branching scenario whose middle path (our own names, disclosed) is shown to fail because nobody tried the offer;
  the creator draft is now rewritten (disclosure line added); the law, Mawthooq (reopened, still dated 2023) and the FTC
  example are in details; the steps kept; a closing that gives the reason for disclosure. The gift case is avoided
  (scored ت5) and no scenario branch copies ت6's "hold the negative reviews" option. Why: audit B M4.
- **L5.** Was P T S P with a nine-line legal text. Now one list followed through three predictions with reveals, the
  setting moved from an exhibition to an online competition (scored ت8 happens at an exhibition), the regulation's points
  appear as answers and in one details block written as the company's duties, «أوقفوا رسائلكم» kept. Why: audit B M5,
  Appendix 1 (stopping as easy as consenting, and free).
- **L6.** Was a 128-word stub opening on procedure. Now a story with a turn, a prediction and reveal, the steps kept for
  order practice, and substance from SBA S11 reopened (compare cost with revenue, ROI shows what works, some channels
  are hard to measure, be consistent). The likes case (L7) and the Ramadan plan (ت9) are not reused. Why: audit B M6, A7.
- **L7.** The checklist moved first as the tool and became exactly seven questions; the personal-account draft gained a
  real half-measure from the FTC page ("Listing your employer on your profile page isn't enough") in place of the
  "personal opinion" option; "Your manager says last month campaign worked" fixed; the stop draft no longer starts with
  «مسودة» because its options are suggestions, not rewordings; a closing that sends unanswered questions to the manager.
- **L8.** Unchanged except four English-only wording fixes (`scored-changes.md`).

## Editorial self-check (learning-and-editorial.md, E3), Arabic and English read separately

Passed for every teaching lesson after the fixes below:
- Opening is a concrete moment, artifact or question; rationale within two screens; no stock or rhetorical opener.
- One idea per block; optional depth (law, foreign examples) in details; core content visible.
- The learner predicts, decides or discriminates in every segment; at least one new-situation task per lesson.
- Wrong options are real mistakes: louder copy, naming every group, hearsay comparison, "everyone does awards", the
  decorative picture taken for a claim, a thank-you as disclosure, the profile page as disclosure, one message with a stop
  link, a sign-in to stop.
- Feedback gives the cue and the consequence; none restates the choice; two to three lines.
- Lines carry a line of action with connectives (لكن، ف، ثم) and vary in length; no column of verbless lines.
- Endings: an idea to keep or an action, never a summary; L6 and L1 close the circle of their openings.

Fixed during the self-check: «أي ما يقوله» and «أي ما فيه» (awkward Arabic) became «أي شيء مما» and «أي شيء فيه»; the
L1 second practice had its right option the longest and was rebalanced; the L7 closing in English was ambiguous ("an
answer you do not know it is") and was rewritten; L7 Q4 lost its «مسودة» first line.

Residual risks for the reviewer:
- L4 is the longest teaching lesson (574 Arabic words with the scenario). Every block carries part of م4, so nothing was
  cut; under the 1200-word quality note.
- The L2 and L3 practice options «أسرع من منافسنا كما يقول عملاؤنا» and «التفاصيل في الشروط والأحكام» teach principles that
  scored ت2 and ت4 then apply in new situations, as in version 2.
- Reveals open after any answer, so each reveal is written as what happened and why, never as "you were right".

## Lint notes (`lint.txt`), each justified

- `guess_pass` 4 percent with the retake, under the 10 percent limit (unchanged from v2).
- `no_image`: no image helper in `build.py`; personalities chosen to need none.
- `shared_phrases` with `marketing_basics_v2`: expected, it is the previous version and the assessment is kept.
- `shared_phrases` with other courses: the assessment intro's retake sentence (platform wording shared on purpose), and
  ordinary phrases such as "in the name of the company" and "what do you do with the".
