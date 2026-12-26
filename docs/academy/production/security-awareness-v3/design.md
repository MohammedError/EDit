# Design: Security Awareness, version 3

Program: `docs/academy/programs/security_awareness_v3.py` (25 December 2026), rewritten from
`security_awareness_v2.py`. The Arabic title «الوعي الأمني» is unchanged, so it builds as the next draft of the live
course with `NEXT_VERSION=1`. Nothing was built, published or committed.

## What stays from v2 and why

- **Objectives س1 to س6** (`../security-awareness-v2/brief.md`) and the goal field, word for word. The reviewer reads
  the goal field as the objectives.
- **The concept:** a check that protects against one that only looks careful, and the pause and check card that gains
  one rule per lesson (audit Part E). Every teaching lesson (1 to 7) ends with a notice whose **last paragraph is its
  rule**, and lesson 8 repeats the seven rules as a steps block. Lines before the rule carry the idea worth keeping, so
  the notice works as the lesson closing and the card still reads the rule.
- **Module structure** (four modules, nine lessons). Nothing in the audit argued for a change.
- **Assessment design:** nine new situations, one attempt, 7 of 9 to pass (pass mark 75), the near-mark retake. Guess
  chance 4 percent with the retake (lint). Changes to scored items are listed in `scored-changes.md`.
- **Best lines kept** (audit Part E): «الرد يذهب إلى من أرسل البريد نفسه فإن كان مزيفا جاءك التأكيد ممن زيفه»,
  «فمن يأخذه منك يستطيع أن يدخل باسمك», «مثل جمل قلم غيمة ولا تستعمل هذا المثال نفسه», the two-message puzzle, the
  supplier case, the support call, the message showing the manager name and photo, the checklist «اعرف قبل أن تحتاج».
- **Company facts:** none invented. Reporting, approved tools, managed updates and payment procedure stay «بالطريقة التي
  تعتمدها شركتك» with a question for the manager (gaps F1 to F4 and G5).

## Course-level decisions

- **Platform only.** Every personality is built from existing blocks: text, reveal text (`reveal=True` after a practice
  question), notice, details, steps, checklist, practice, scenario, sources. No image, no designed experience is
  assumed; experiences will be re-authored later. The retired path, explorer and rule layers are not relied on.
- **Lead and closing.** The player shows a first text block as the lead and the last plain text or notice before the
  sources as the closing. Lessons 1 to 6, 8 and 9 open with a short text lead; lesson 7 opens inside its scenario on
  purpose (see below). Every lesson ends on a notice that is not a reveal, so every lesson has a closing.
- **Commit before explaining.** Nine reveals follow practice questions (lessons 1, 2, 3 twice, 4, 5 twice, 6, 8). Two
  branching scenarios (lessons 2 and 7). No lesson prints the answer to its opening question directly under it.
- **Stems.** The 16 practice questions have 16 different stems. Scored stems vary across
  six forms, all neutral (`scored-changes.md`).
- **Address.** Masculine singular as the generic second person, as in v2. Characters are unnamed (no named characters
  without the owner agreement). Hypotheticals are marked: «افترض أن» / "Say that" (lessons 2 and 4).
- **Housekeeping line** («أسئلة التدريب لا تحسب والخطأ فيها متوقع», required by `assessment.md`) moved from the first
  words of the course to the last line of lesson 1 second paragraph, just above the first question.
- **Opening patterns, no two consecutive alike:** 1 a fact that overturns a belief; 2 a scene of ordinary work;
  3 a counter-intuitive instruction; 4 a documented real case and an open question; 5 a mechanism (reset links);
  6 an everyday moment and a confession; 7 no lead, the scenario at the moment of realisation; 8 the tool itself;
  9 a frame of an ordinary week.

## Lesson by lesson

### 1 لماذا تبدو الرسالة مقنعة / Why a scam feels real (س1)
- **Personality:** the discovery sequence. The objective needs a belief replaced (a scam gives itself away by its
  mistakes) with a principle (a polished scam works through borrowed trust and pressure). Told first, the rule would
  sound obvious.
- **Opening:** S1 "It used to be easier to spot scams ... some even fool the experts", then the turn: every scam wants
  you to do something, so look at what it asks and how.
- **Commit:** the payroll email (multiple answers) before any explanation; the reveal walks through its three levers
  and lands on «ولا شيء من ذلك خطأ في الإملاء». Details as questions to ask a message (optional depth). Then the
  two-message puzzle tests the principle on a new pair.
- **Ending:** «المحتال يستطيع أن ينسخ الاسم والشعار وأن يكتب دون خطأ واحد / لكنه يحتاج أن تتصرف قبل أن تفكر», then rule 1.
  It returns to the opening (spelling).
- **Changed from v2:** no housekeeping first line; no announcement of the card; the taxonomy became questions placed
  after the reveal; puzzle order reversed so the principle is found, then applied; feedback names the lever and its
  effect; new sources S29 (pressure to act without thinking) and S15 (real logo).

### 2 التحقق الحقيقي والتحقق الشكلي / A check that protects and one that only looks careful (س1)
- **Personality:** the decision path. The right move (a channel you already had) competes with two moves that look
  careful (reply, the number in the footer); the consequences show the false check failing.
- **Opening:** the supplier email as a scene of an ordinary day, then S21: a known fraud against businesses. The
  hypothetical is marked: «افترض أن الدفع لهذا المورد جزء من عملك».
- **Commit:** a branching scenario, 7 scenes, two decision points on every path. Footer number or reply lead to a
  second chance or to the poor ending (the real supplier still waiting); the saved number leads to a second decision,
  report or just delete (S3: reporting protects you and others). Then a text names the difference (the channel, not
  the care), with the card or paper statement tip (S1) and the payment-procedure line. Transfer: the gift-card email in
  the name of the manager; the reveal points at its last line («لا يستطيع الرد على الهاتف») as the line that closes the
  real check.
- **Ending:** «الحرص لا يحميك إن عاد تحققك إلى المحتال نفسه», then rule 2.
- **Changed from v2:** the supplier case is played, not told; the two dictionary notices became one text after the
  scenario; the three unrelated tips were cut or folded in; English title no longer a calque; gift-card distractors are
  now a false check and a careful-looking half-measure (keep the receipt) instead of plain compliance; new source S23
  (legitimate accounts can be taken over, opened 25 December 2026).
- **Owner question kept open:** gift cards and supplier payments (decision sheet of v2).

### 3 الرابط والمرفق / Links and attachments (س2)
- **Personality:** the investigation. Three messages from one week that look alike need three different moves: check
  outside the message (expected parcel), report then delete (sure scam), call the known number (odd attachment from a
  colleague). The boundary between rule 2 and rule 3, which reviewer B of v2 found unclear, is the spine.
- **Opening:** the surprising instruction "do not open even the unsubscribe link" (S3, S4), with its reason (S32, S15).
- **Commit:** each message is a practice question; the first and third have a reveal (the link and the official site may
  lead to the same parcel but you know who made only one; a one-minute call settles the attachment). The steps sit
  after the second decision and add only what is new (where to report, work email, delete after).
- **Ending:** the boundary in three lines (might be genuine: check outside; known fake: only report; never act from
  inside), then rule 3.
- **Changed from v2:** stems no longer near-identical; steps no longer restate the three answers (the line on checking
  through the official site moved to the closing); feedback gives the consequence.

### 4 حين يطلب أحد الرمز / When someone asks for the code (س3)
- **Personality:** the story in frames. The objective is a why (the code is the key to your account), so the lesson
  tells one call frame by frame and pauses at the turn: the code is on your screen and the caller waits.
- **Opening:** S28, one criminal group (stated as one group, as the pack requires) that posed as company IT by phone and
  text to get one-time codes, closing on an open question: why would anyone want a code of a few digits.
- **Commit:** the call set apart as the practice situation, the decision at the moment of the request; the reveal
  answers the opening question (he may have your password already; the code is the second key; whoever takes it signs
  in as you). Then the rule widened to any form and to passwords (S31), and a second decision (the manager-named
  message asking for the email password).
- **Ending:** «الرمز يثبت أنك أنت ولهذا يريده المحتال», then rule 4.
- **Changed from v2:** two identical «ماذا تفعل» stems replaced; the five-line lecture became a reveal that answers the
  lead; the English run-on "whoever they are" removed; S28 is used, not only cited; feedback shows consequences ("he
  will tell you himself").

### 5 حساب لا تفتحه كلمة مرور وحدها / An account a password alone cannot open (س4)
- **Personality:** the working model. The objective needs the learner to predict what protects an account in new cases,
  so the lesson names three ways in (guess, reuse, theft) and what protects against each, with a prediction before each
  reveal.
- **Opening:** S9, email is often used to reset other passwords, so whoever gets into it may reach the others.
- **Commit:** choose a password (reveal: length and randomness, three random words, password manager); the reuse part as
  text (S9 wording, not the leak decision of ت1); then the colleague who says a long unique password is enough (reveal:
  the third way ignores length; MFA; and the callback "that is why the caller in the last lesson wanted the code").
- **Ending:** «أي كلمة مرور قد تتعرض للسرقة مهما كانت قوية», add a second way, then rule 5.
- **Changed from v2:** the bare situation now has a constraint (easy to remember, hard to guess); «ما رأيك» replaced by
  a neutral stem; two back-to-back text blocks became two reveals tied to the model; the email reset reason added.

### 6 التحديث الذي تؤجله / The update you keep putting off (س6)
- **Personality:** the discovery sequence. The belief to replace: a device that works can wait. It is tested before the
  lesson shows how a fix reaches a device.
- **Opening:** the restart notice in the middle of work and «ذكرني لاحقا كما فعلت أمس», acknowledging the annoyance.
- **Commit:** what can you safely say about an update whose notice says nothing; the reveal (S10: makers keep finding
  and fixing weaknesses, release fixes as fast as they can, the fix reaches the device only when installed). Then the
  decision on scope: the phone system update installed, three app updates left for later (revision 1 replaced a
  restart-timing practice that previewed ت3). Not ت3 and not lesson 8's colleague.
- **Ending:** «الإصلاح يصنعه غيرك لكن آخر خطوة فيه بيدك», then rule 6, now worded as the objective ("as soon as you can
  and especially critical ones") instead of "on time".
- **Changed from v2:** a 91-word stub grew to two decisions, a mechanism and an idea to keep, all from S10, S8 and S3;
  title made concrete.

### 7 الدقائق الأولى / The first minutes (س5)
- **Personality:** the job simulation. A procedure under time pressure, rehearsed in real time with error recovery.
- **Opening:** no lead plate. The lesson starts inside a branching scenario at the moment of realisation ("It happens
  and what you do now matters more than the click"). This is the only lesson without a lead, which is also what keeps
  the course from opening every lesson with the same block.
- **Commit:** the scenario (6 scenes): scan first leads to a second chance; watching leads to the poor ending (the
  account stays open); changing the password leads to a second decision, report or keep quiet. Then the steps, rebuilt
  from memory by the player, now including "change it wherever you used the same password" (S11, S14). Then the
  checklist «اعرف قبل أن تحتاج».
- **Ending:** «الخطأ يحدث لكن الدقائق التي بعده في يدك», then rule 7.
- **Changed from v2:** the most dramatic moment is now the opening; waiting is shown to leave the account open; the
  traps differ from ت5 (which tests report-and-wait against change-now).

### 8 البطاقة كاملة / The whole card (all objectives)
- **Personality:** the mixed review. New situations mixed across lessons, the card rebuilt from memory first.
- **Opening:** the card itself named for the first time as a tool («هذه بطاقة توقف وتحقق»), seven lines, under a minute.
- **Commit:** four new situations (refund with a government logo, a caller asking for the team phone list, a colleague
  who turned off automatic updates, a code already given to a fake bank caller). A reveal after the second shows that
  two different channels were settled by the same line of the card (interleaving made visible).
- **Ending:** closes the circle with lesson 1: «لن تكشف كل رسالة احتيالية من شكلها» (S1, S22), what protects you, keep
  the card where you see it.
- **Changed from v2:** v2 ended on a practice question; the feedback now names the consequence and, once, the card line;
  coverage stays س1, س5, س6 as recorded in v2 (adding س2 to س4 would make ت6, ت8 or ت1 near repeats).

### 9 التقييم / Assessment (all objectives)
- **Personality:** unchanged design; presentation only, as the audit advises.
- **Opening:** «تسعة مواقف قد تمر بك في أسبوع عمل عادي», keeping the four facts: new situations, one attempt, seven to
  pass, the retake after three days for someone one answer short.
- **Ending:** the v2 closing without its label line: keep the card, and ask your manager how to report.
- **Changed from v2:** six stems, nine right-option feedback lines (`scored-changes.md`).

## Lint and warnings

`lint.txt`: 0 errors, 0 warnings, 14 notes. The notes: guess chance 4 percent (under the 10 percent limit), no image
(no image helper), and shared six-word phrases. The shared phrases are expected: with v2 and v1 of this same course,
the assessment intro sentence agreed for all courses (`decisions.md` section 12), the company-procedure line, and
common words such as "turn on automatic updates where you". The one shared practice stem found in the first run
("What do you tell your colleague", also in Marketing) was changed.

## Editorial self-check (learning-and-editorial.md E3), Arabic and English read separately

Run on every lesson after the first lint. What failed and was fixed:
- Arabic: «تسرق» reads two ways without tashkeel (it steals or it is stolen) in lesson 5 in three places; now «تتعرض
  للسرقة» (the unchanged scored ت9 feedback keeps its v2 wording). «العرض مضى» in ت3 sounded off; now «جرى العرض».
- English: "the usual address of the supplier" (the X of Y pattern) rewritten; a run-on MFA line split into two;
  "Pick remind me later until the work of the week is done" rewritten; possessive workarounds in situations ("the name
  and picture of your manager", "the phone list of your team", "the address of your manager") rebuilt as "shows your
  manager by name and photo", "the phone list for your team", "very like the one your manager uses".
- Both: lesson 5 last reveal was eight lines; the action line moved into the closing notice.
Items that pass by design: concrete openings with a reason in the first two blocks; no stock openers; no labels before
rules; feedback per option with consequence and no praise; no "you will spot every phish" promise (lesson 8 says the
opposite); every company procedure left to the company; one sentence per line; hypotheticals marked.
Known limits left for the independent reviewer: the reveal in lesson 2 reasons about the hypothetical email (that its
last line blocks the real check) rather than stating a sourced fact; the scenario consequences ("the real supplier is
still waiting", "a quarter of an hour") are hypothetical story beats drawn from the sourced mechanism, not facts.

## Revision 1

What changed after review 1 and why: `revision-1.md`.
