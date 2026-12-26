# Editorial audit of the four live courses

Independent editorial audit, 25 December 2026. Read only: no course, lesson, build or database was touched.

## How to read this

- **Scope.** The current programs of the four live courses: Security Awareness (`security_awareness_v2.py`, 9
  lessons), Marketing Basics (`marketing_basics_v2.py`, 8), Using and Caring for Work Devices
  (`workplace_devices_v2.py`, 8), AI at Work (`ai_at_work_v2.py`, 7). 32 lessons, 96 questions, 36 of them scored.
- **Read.** The four programs, `build.py`, `cues_in_place.py`, `lint.py`; the `course-production` skill and its six
  references; `docs/academy/production/` (README, rubric, register, decisions, corrections, internal-sources, and each
  course folder's brief, concepts, design, reviews and evidence pack); `docs/academy/experience/lessons.md` and
  `system.md`; `docs/academy/execution-inventory.md` for what the platform can now do.
- **Evidence.** Quotes are copied from the program files, each under 15 words. Counts come from a read-only script run
  on the program files (outside the repository). Everything else is **editorial judgement**, marked **[EJ]** where a
  claim could be mistaken for a fact.
- **Lesson ids.** S1 to S9, M1 to M8, D1 to D8, A1 to A7. Objectives use the brief codes (س, م, ج, ذ 1 to 6).
- **Shape notation.** P practice question, Q scored question, T text, N notice, S steps, D details, C checklist,
  src sources.

## The short version

The courses are accurate, well sourced, carefully aligned and hard to pass by guessing. That is exactly what the
production method measures, and it measures it well. What it does not measure is voice, tension, surprise and the
feeling of a person talking. The owner's complaint is accurate [EJ]: each course runs on one lesson template (a cold
practice question, a short exposition that answers it on the same page, a second question, a label or nothing, then a
bibliography), and the same few sentence formulas carry the feedback. The facts that could make a lesson memorable are
in the evidence packs, often already cited in the lesson's sources, and usually unused or buried in a wrong option's
feedback.

The fix is editorial and structural, not factual: keep every objective, every scored item's meaning and every source,
and change how each lesson opens, withholds, reveals and lands.

---

## Part A. Patterns across the four courses (with counts)

### A1. One template per course, and nearly one template for all

| Course | Lesson shapes in order (assessment last) |
|---|---|
| Security | N P T D P N · P N N S P N · P P S P N · P T P N · P T T P N · P T N · P S C N · N S P P P P · T Q×9 N |
| Marketing | P T P · P T N P · T P S P · P T S P · P T S P · S T P · P P P P N · T Q×9 |
| Devices | P T C P N · P T S P · P T P · P S N P · T P P · P C T P · P P P P · T Q×8 |
| AI | T N D P P · N T P P · N D T P P · N T P P · T P · C P P P · T Q×10 |

(Every lesson then ends with a sources block.)

- **Openings.** 17 of the 28 teaching lessons open with a practice question; in Security, Marketing and Devices it is
  17 of 22. Security S2 to S7 all open with one, and so do Devices D1 to D4. AI never does: its lessons open with a
  notice or a text.
- **The answer sits under the question.** In 13 of those 17 lessons (and in S1, whose opening question follows a
  notice) the very next block is the exposition that answers the opening question. All blocks show on one page (`platform.md`), so the "question before teaching" is
  answered in plain sight before the learner commits [EJ]. The predict-then-reveal pattern (a `details` block holding
  what happened) is used nowhere.
- **Endings.** Security S1 to S7 end with a notice whose first line is a label («القاعدة الثانية», "Rule two").
  Outside Security, 18 of 20 teaching lessons end on a practice question followed directly by the bibliography. Only
  M7 (the pre-send checklist) and S8 and S9 end in the work.
- **Why the lint did not catch it.** `same_shape` warns only when the exact tuple of block kinds repeats in three
  consecutive lessons (`lint.py`), so changing one block passes. The rhythm (question, answer, question, close) is
  unchanged by such variation [EJ].

### A2. The same question stem everywhere

- «ماذا تفعل» / "What do you do" is the prompt of **45 of 96** questions, and of **30 of the 36 scored** questions.
  AI uses it 16 times, Devices 13, Security 11.
- Every assessment lesson is a four-line intro (number of situations, one answer, number to pass, the retake after
  three days) followed by 8 to 10 questions with nearly the same stem.
- The neutral stem was a deliberate fix: reviews found prompts that hinted at the answer («رؤوس توحي بالإجابة» →
  «كل الرؤوس ماذا تفعل», security `design.md` section 8). Any variation must stay neutral (Part F).

### A3. The feedback formula

- **Right options restate the action.** 30 of the 107 right-option feedback lines in English begin with "You" and
  repeat what the learner just chose: «تحققت من قناة تعرفها أنت دون أن تتفاعل مع الرسالة»; «انتظرت الدليل قبل أن
  يقرأ العملاء الرقم»; «توقفت وأطفأته وأبلغت بالطريقة التي تعتمدها شركتك»; «بحثت عن الاقتباس في مصدره قبل أن
  تستعمله». The last one only repeats the option itself.
- **Wrong options deny.** 89 of 187 wrong-option feedback lines (48 percent) are built on a negation: "Good writing
  shows neither a scam nor safety", "Distance does not raise the screen so the head stays bent", "Signing does not make
  it your decision".
- **Telegraphic verdicts.** «طويلة وعشوائية ولا تتصل بك», «رقم واحد ومصدر واضح ومدة محددة», «هدف واضح وسياق وشكل»
  read like a marking scheme, not a colleague [EJ].
- `assessment.md` asks for verdict, principle **and the consequence in the situation**. The consequence is the
  missing third in most lines [EJ]. This is where a reveal could happen and mostly does not.

### A4. Exposition written as a citation memo

- Authorities are named inside the teaching text and even inside feedback: «وتنصح إدارة المشروعات الصغيرة الأمريكية»
  (M1, M2; «تذكر» in M6), «هيئة الصحة والسلامة البريطانية تفضل» (D2 feedback), "The Scottish Fire and Rescue Service advises"
  (D3 feedback), "CISA advises" (D5 feedback), «هذه الأجزاء الأربعة تذكرها Microsoft في صفحتها المحدثة في سبتمبر
  2026» (A3), «تقول OpenAI في صفحتها المحدثة في ديسمبر 2026» (A2, and again in a scored feedback line).
- The Consumer Protection Law date line «نشر في 27 نوفمبر 2026 ويعمل به بعد 180 يوما من نشره» appears verbatim three
  times (M2, M3, M4). This was a recorded decision for accuracy (marketing `design.md` section 6), so the qualifier must
  stay; its presentation need not be a repeated sentence (Part F).
- Each lesson also carries its own sources block. The body text therefore cites twice [EJ].

### A5. A generic, anonymous world

- The cast is "a colleague", "your manager", "someone": a colleague or a manager (زميل or مدير) appears in 35 of the 96
  question situations, always unnamed. Six Security situations open with "An email".
- Marketing's drafts come from unrelated businesses: car wash, dental clinic, air conditioner, cleaner, appliance
  warranty, iftar meals, delivery service. Review 2 pass B noted "Every draft belongs to a different business"; the
  author kept it so as not to invent a company product.
- This is partly forced. `docs/private/internal-sources/` is empty, and the owner's process rejected concepts whose
  fictional product or incident could be read as real (marketing concept ب, AI concept ج). The courses never say what
  EVES ARTS does, because no approved document says it.
- `writing.md` does recommend local, realistic names, and `patterns.md` shows «سارة تقول إن العميل ينتظر منذ ساعة» as a
  recipe. Only A2 uses names (as data in a prompt) [EJ: named recurring characters are allowed by the rules but need
  the owner's confirmation that they will not be read as real employees].

### A6. Language shaped by the rules rather than by the reader

- **English and the apostrophe ban.** The ban pushes the writing into "the X of Y": "the address of your manager",
  "the name and picture of your manager", "the phone list of your team", "the consent of the recipient" (twice), "the
  warranty of our rival", "the opinions of consumers", "the charger of your work laptop", "the passwords of the
  accounts signed in on it" (4 times in Devices), "the contract of an employee", "the complaint of customer Mohammed
  Al Otaibi". One line is ungrammatical: "Your manager says last month campaign worked" (M7).
- **English and the punctuation ban.** A few run-ons: "you never give it to anyone who asks for it whoever they are"
  (S4); "pain in the neck and shoulders and back and arms and wrists and also tiredness and eye strain" (D1). This is
  less common than expected: only 11 English lines carry three or more "and".
- **English calques.** "A real check and a false check" (S2 title), "What is her decision" (A1), "Before you write pick
  a particular customer" (M1), "about an arm length away" (D1), "Put it in the boot" (British, D5).
- **Arabic list syntax.** In Marketing 24 of 45 text and notice lines start with و, in Devices 25 of 44. Verbless
  nominal lines in a column read like a specification sheet («والكرسي يسند فخذيك وأسفل ظهرك» then «وقدماك مستندتان...»).
- **Arabic legal register and calques.** «وفيه أن تكون المقارنة بمنافس في ميزة رئيسة أو أكثر» (M2), «وتضيف لائحته
  التنفيذية» (M5), «أكثر إنجازا للمهام الفرعية» and «في مهام داخل قدرتها» (A1), «حين تسمي من تستهدفه» (M1).

### A7. Redundancy and stubs

- D1 states the posture rules three times: in the goal field, in an eight-line text, and in a checklist that repeats
  the text nearly line for line.
- S3's steps restate the answers of the three questions above them.
- Three lessons are stubs: S6 Updates (91 Arabic words, one question), A5 (105), M6 (128).
- Weak multi-select distractors that anyone rejects: «الهاتف على الوضع الصامت» (D3), «الشاشة تبدو أخفت قليلا في ضوء
  الشمس» (D4), «اسم شركتك في التوقيع» (A4), «تواصل معنا لمعرفة التفاصيل» (M3). These are practice items, so they can be
  changed freely; reviewers noted them and they were kept.

### A8. What the review system could not see

The independent pass B reviews scored the experience and language dimensions 3 or 4 on every course (for example
Security: experience 4, engagement 4, language 3). The rubric's anchors reward alignment, building on earlier lessons,
a decision in every lesson and the absence of stock phrases; none of them measures surprise, tension, voice or rhythm.
Those dimensions are advisory until three owner decisions are recorded (`rubric.md` section 6), and
`evals/owner-decisions.md` holds one decision with no notes. So the owner's view of "mechanical" has never entered
the loop. This is the root cause of the gap between "accepted" and "feels machine written" [EJ].

---

## Part B. Lesson by lesson

### Security Awareness

Chosen concept (security `concepts.md`): the real error is not recklessness but a check that looks careful and does
not protect; a "pause and check" card gains one rule per lesson.

#### S1 لماذا تبدو الرسالة مقنعة / Why a scam feels real
- **Objective:** س1, check an unusual request before acting. **Central idea:** scams persuade through pressure and
  borrowed trust, not bad spelling; pressure is a reason to stop.
- **Shape:** N P T D P N src, 329 Arabic words.
- **Mechanical:** the first words of the whole course are housekeeping: «أسئلة التدريب في الدروس لا تحسب والخطأ فيها
  متوقع». The text lists channels the reader already knows: «ويصلك بالبريد أو الرسائل النصية أو الهاتف أو وسائل
  التواصل» / "They reach you by email or text or phone or social media". Six details form a textbook taxonomy
  (Authority, Urgency, Emotion, Scarcity, Current events, Other signs). The close announces the device instead of
  landing: «كل درس يضيف قاعدة إلى بطاقة توقف وتحقق وهذه أولاها».
- **Language:** Arabic natural; «أي الرسالتين أحق بأن تتوقف عندها» is idiomatic and good. English natural; the title
  is good.
- **Arc:** the opening puzzle (two messages, one you were expecting) is strong, but its answer is printed in the next
  block. No consequence is shown. Ends on a label.
- **Accuracy:** supported (NCSC S1 "It used to be easier to spot scams"); the ledger notes S1 does not say spelling is
  never a sign, and the course does not say it.
- **Treatment:** *sequence of discoveries*. Open on the polished payroll email («تقول إن حسابك في نظام الرواتب سيوقف
  اليوم») and ask what worries you; let the explorer walk through that one message lever by lever (who it claims to
  be, the deadline, the link) rather than an abstract list. Keep the two-message puzzle but move its explanation into
  the option feedback. The housekeeping line can shrink to one line under the first question. Layers: explorer, path,
  card, painted cue.

#### S2 التحقق الحقيقي والتحقق الشكلي / A real check and a false check
- **Objective:** س1. **Central idea:** a check through the message's own channel only asks the scammer; use a channel
  you already had.
- **Shape:** P N N S P N src.
- **Mechanical:** the two notices read as dictionary entries («تحقق شكلي» / «تحقق حقيقي»); the steps block is three
  unrelated tips (end the call, the paper statement, payment procedure); the close is «القاعدة الثانية» / "Rule two".
  The gift-card request is the most familiar textbook scam (security `design.md` lists it as an owner question).
- **Language:** the best Arabic line in the four courses: «الرد يذهب إلى من أرسل البريد نفسه فإن كان مزيفا جاءك
  التأكيد ممن زيفه». English title is a calque, and reviewer B noted "false check" can read as a check that failed;
  the summary itself says "one that only looks careful". "the address of your manager".
- **Arc:** opening (a long-standing supplier's bank change with a phone number in the footer) is excellent; the channel
  map makes the reveal visual. Ending is a label.
- **Accuracy:** "A channel you already know exposes a fake request" says slightly more than "lets you check" [EJ, low].
- **Treatment:** *decision challenge with consequences*, the course's signature. Let the false check visibly fail: the
  footer number is answered by the same people who sent the email (as the feedback already says). A short branching
  scenario (an unscored content block now available, `execution-inventory.md`) could play the supplier case through to
  its consequence. Retitle the English ("A check that protects and one that only looks careful"). Opening fact: business
  payment fraud through changed bank details (NCSC_PAYMENT, no date shown; IC3 2017 is old and should be dated if
  used). Layers: channel map with compare and rule (already), card, path.

#### S3 الرابط والمرفق / Links and attachments
- **Objective:** س2, handle a suspicious message without engaging. **Central idea:** don't click, open or reply;
  report and delete; when unsure, check through the official site.
- **Shape:** P P S P N src.
- **Mechanical:** three questions in a row with near-identical stems («ما التصرف الأسلم», «ماذا تفعل بها», «ما الأسلم
  قبل أن تفتح المرفق»); five steps restate their answers; rule 3 is the longest card line. "Report it with the report
  option and then delete it" repeats itself.
- **Language:** Arabic fine. English fine apart from the repetition.
- **Arc:** flat: three decisions of the same weight. The most interesting case (a bonus table from a colleague who
  "does not sound like them") comes last and is not developed.
- **Accuracy:** supported; the report-option location is hedged («عادة قرب عنوان المرسل»).
- **Treatment:** *case file / inbox triage*. Three messages, three different right moves (check via the official site,
  report and delete, call the known number). That makes the boundary between rule 2 and rule 3 the spine of the lesson,
  which reviewer B found unclear on the card. Opening: the surprising "not even the unsubscribe link" (already in the
  steps, CISA/NIST). Layers: path (3), channel map, procedure practice on the steps, card.

#### S4 حين يطلب أحد الرمز / When someone asks for the code
- **Objective:** س3, never give a code or password. **Central idea:** the code proves you are you; whoever takes it
  becomes you, whoever they claim to be.
- **Shape:** P T P N src.
- **Mechanical:** two identical prompts «ماذا تفعل»; a five-line lecture with «لذلك لا تعطه لأحد يطلبه منك مهما كانت
  صفته»; the close «الرمز وكلمة المرور لا يعطيان لأحد».
- **Language:** «فمن يأخذه منك يستطيع أن يدخل باسمك» is strong and natural. English run-on: "you never give it to
  anyone who asks for it whoever they are".
- **Arc:** both situations are good (support call; a message showing the manager's name and photo from an airport).
  Nothing shows how the trick works.
- **Accuracy:** supported. The lesson cites CISA's Scattered Spider advisory (S28) but never uses it.
- **Treatment:** *simulated situation*: the support call as a written conversation (speaker-name lines, `patterns.md`
  pattern 11) that escalates, with a decision at the point of the request. Opening fact: one criminal group posed as
  company IT or help desk staff by phone and SMS to obtain credentials (CISA AA23-320A, released 2023, revised 2025;
  the ledger warns it is one group and must not be generalised). Layers: path, channel map (already), card.

#### S5 حساب لا تفتحه كلمة مرور وحدها / An account a password alone cannot open
- **Objective:** س4, protect accounts. **Central idea:** a long, unique password plus a second factor, so a stolen
  password is not enough.
- **Shape:** P T T P N src.
- **Mechanical:** two text blocks back to back; the first situation has no detail at all («تريد كلمة مرور جديدة لبريد
  العمل»); one prompt asks for an opinion, «ما رأيك» / "What do you think", which `assessment.md` advises against.
- **Language:** «مثل جمل قلم غيمة ولا تستعمل هذا المثال نفسه» is natural and memorable. A rare and good callback:
  «والرمز الذي يصلك برسالة هو الرمز الذي تعلمت في الدرس السابق ألا تعطيه لأحد».
- **Arc:** explanation-led after the opening question; no tension.
- **Accuracy:** supported; NCSC "three random words" is a 2016 blog (the register flags old sources).
- **Treatment:** *structured explanation as a chain*: follow one leaked shop password as it is tried on the work email
  (NCSC S5 "may try it"), then show the second factor stopping it, in a details reveal. Replace «ما رأيك» with a neutral
  practice stem. Do not reuse the leak-then-change decision of scored item ت1. Layers: path, card.

#### S6 التحديثات / Updates
- **Objective:** س6. **Central idea:** updates close weaknesses; install soon, especially critical ones; don't defer
  what the company pushes.
- **Shape:** P T N src, 91 Arabic words: a stub.
- **Mechanical:** feedback repeats the text («كثير من التحديثات يسد ثغرات أمنية»); the close «ثبت التحديثات في وقتها»
  / "Rule six Install updates on time". Reviewer B: the lesson builds on nothing and common sense answers it.
- **Arc:** none.
- **Treatment:** *decision challenge on timing*: one real trade-off (when to accept a restart), with the
  "manufacturers keep finding and fixing weaknesses and updates are how the fixes reach you" line (already approved in
  S8 feedback, CISA_UPDATES) as the reveal. Must not reuse ت3 (critical update before a presentation) or S8's
  colleague who turned auto-updates off. Layers: path (2), card.

#### S7 الدقائق الأولى / The first minutes
- **Objective:** س5, limit harm at once. **Central idea:** if you typed a password into a fake page, change it now
  from the real site and report now; know the route before.
- **Shape:** P S C N src.
- **Mechanical:** steps restate the answer; the checklist «اعرف قبل أن تحتاج» is good and should stay.
- **Language:** «سارع إلى تغيير كلمة مرور أي حساب تأثر من موقعه أو تطبيقه» is clear.
- **Arc:** the most dramatic moment in the course, «بعد لحظة لاحظت أن عنوان الصفحة غريب», is underplayed.
- **Treatment:** *simulated situation in real time*: start at the moment of realisation and let the procedure practice
  (steps rebuilt from memory, already automatic) be the drill. A short unscored scenario where waiting leaves the
  account open (as the feedback already says). Layers: card, procedure practice, path.

#### S8 البطاقة كاملة / The whole card
- **Objective:** all. **Central idea:** the seven rules as a tool, applied to four new cases.
- **Shape:** N S P P P P src.
- **Mechanical:** four different prompts here, which is good; the card notice is long ("Run through this card before
  acting on any message or call that asks for money or a code..."). The review covers only س1, س5, س6 (a recorded
  decision).
- **Treatment:** *interleaved classification*: for each case, which rule decides it (pattern 14), then the decision.
  Keep the card as the steps block so procedure practice rebuilds it from memory. Layers: card, path (4), channel map.

#### S9 التقييم / Assessment
- **Objective:** all. Nine new situations, one answer each, seven to pass.
- **Mechanical:** the intro formula «تسعة مواقف لم ترد في الدروس»; nine «ماذا تفعل»; right feedback such as "You ended
  the call and checked through a channel you know". Situations are strong (phone company asking for ID, caller ID
  showing the bank, the HR survey, finance's announced form).
- **Treatment:** presentation only (Part F): an intro that sets a scene of an ordinary week without changing any rule
  it states; right-option feedback that names the consequence avoided; neutral stem variants only after a retake-path
  review. Keep the closing notice «بعد التقييم». Layers: path (9), painted cues (already).

### Marketing Basics

Chosen concept (marketing `concepts.md`): the draft desk; the employee is the colleague who sees drafts before they go
out, following the life of a message.

#### M1 لمن هذه الرسالة / Who is this message for
- **Objective:** م1. **Central idea:** a message for everyone speaks to no one; name one customer and their need.
- **Shape:** P T P src.
- **Mechanical:** the same aphorism twice: «الرسالة التي تكتب لكل الناس لا تخاطب أحدا بعينه» and «إضافة كل شيء تجعل
  الرسالة لكل أحد ولا تخاطب أحدا». The text leads with the authority: «وتنصح إدارة المشروعات الصغيرة الأمريكية بأن تكون
  محددا حين تسمي من تستهدفه». Ends on a question, then sources.
- **Language:** Arabic calque «تسمي من تستهدفه»; English "Before you write pick a particular customer".
- **Arc:** the "offer for everyone" draft is a good desk opening; nothing improves in front of the learner here.
- **Treatment:** *before and after*. Show the vague draft becoming a targeted one when the learner picks the audience
  (the draft-improves layer needs a single-answer question whose situation starts with the draft line, which this
  lesson already has). Do not use companies versus individuals, which is scored item ت1. Source SBA S10 and S11.

#### M2 ما الذي يميز العرض فعلا / What really sets the offer apart
- **Objective:** م2. **Central idea:** the true advantage is often hidden behind praise; say what the customer can
  check, and compare fairly.
- **Shape:** P T N P src.
- **Mechanical:** three of six text lines are law in legal register («وفيه أن تكون المقارنة بمنافس في ميزة رئيسة أو
  أكثر»), with the date formula.
- **Language:** English "Under it a comparison with a rival must be about one or more main features" is legalese.
- **Arc:** the best opening in the course: the draft says "the best in the city" while you know the team arrives in
  two hours. The draft-improves layer reveals the fix. The two-question notice is a good tool.
- **Accuracy:** the new law is correctly presented as published and not yet in force.
- **Treatment:** *guided investigation*: find the provable fact behind the praise in a short fact sheet (details), then
  choose the rewrite. Put the law in a details block ("What the new law says about comparisons") with the date line once.

#### M3 كل ادعاء يحتاج دليلا / Every claim needs evidence
- **Objective:** م3. **Central idea:** anything the customer believes and acts on, stated or implied, needs evidence
  before it runs; show the full price.
- **Shape:** T P S P src: one of only two lessons in the course that open with exposition, and the exposition is law.
- **Mechanical:** seven lines of legal text first; the multi-select has four right answers out of five, the fifth
  being «تواصل معنا لمعرفة التفاصيل»; English "Among its examples are misleading about the price and any amounts added
  to it".
- **Arc:** the implied claim (a picture of a technician holding a certificate) is the cleverest idea in the course and
  sits fourth in a list.
- **Treatment:** *red pen exercise*: open on the air-conditioner ad and ask which lines make a claim; reveal the
  picture as a claim; then let the "no fees" draft improve. Law into a details reveal. Source FTC FAQ ("what a claim
  implies"), Consumer Protection Law.

#### M4 التوصيات والمراجعات / Endorsements and reviews
- **Objective:** م4. **Central idea:** paid or gifted promotion says it is an ad; no fake or filtered reviews; an
  employee says they work there.
- **Shape:** P T S P src.
- **Mechanical:** four lines of law with the date formula; «وبحسب ما نشر عام 2023 يحتاج الإعلان من الأفراد رخصة موثوق»;
  five steps of prohibitions; English "the opinions of consumers", "the request of its owner".
- **Arc:** the influencer draft written as personal experience is a good opening; the colleague proposing five-star
  reviews is a good dilemma; both are handled as single questions.
- **Accuracy:** the Mawthooq line rests on a 2023 Saudipedia summary (secondary source); the course hedges it with the
  year, as `design.md` requires. Review it before any new version.
- **Treatment:** *written conversation*: the colleague's proposal as speaker lines, then the decision; the disclosure
  line added to the influencer's draft through the draft-improves layer. Avoid the gift case (scored ت5).

#### M5 هل وافق / Did they agree
- **Objective:** م5. **Central idea:** promotional messages only to people who agreed; stopping easy and free; stop at
  once; ask if unsure.
- **Shape:** P T S P src.
- **Mechanical:** a nine-line legal text with «وتضيف لائحته التنفيذية» and four lines starting «وأن»; English passive
  legalese ("the phone numbers and addresses of people to be used").
- **Arc:** the exhibition prize-draw list is realistic; the two-word reply «أوقفوا رسائلكم» is excellent.
- **Treatment:** *sequence of discoveries* following one list: collected at a stand, offer drafted, a reply to stop.
  The regulation's points appear as answers at each step (details), not as a block. Note that scored ت8 also happens at
  an exhibition: change the lesson setting, not the item.

#### M6 كيف تعرف أنها نجحت / How you know it worked
- **Objective:** م6. **Central idea:** set one measurable goal before launch; compare cost with what came in.
- **Shape:** S T P src, 128 Arabic words; conventional by decision (`lessons.md`).
- **Mechanical:** procedure before any reason («حدد قبل الإطلاق هدفا واحدا تقيسه مثل عدد المشتركين أو الحجوزات»);
  SBA in the body; one question; feedback «رقم واحد ومصدر واضح ومدة محددة».
- **Treatment:** *prediction then reveal*: a launched campaign nobody can judge because no goal was set; what would you
  have written before launch? The steps keep their procedure practice. Do not reuse the likes case (M7) or the Ramadan
  plan (ت9).

#### M7 مراجعة مختلطة / Mixed review (module «مكتب المسودات»)
- **Objective:** م2, م4, م5, م6. Four mixed drafts, then a seven-question pre-send checklist.
- **Mechanical:** fine variety of prompts; English "Your manager says last month campaign worked".
- **Treatment:** make the desk literal: four drafts arrive; the checklist could come first as the tool and be used.
  Keep the checklist; it is the course's best take-away. Layers: path (4), draft improves.

#### M8 التقييم / Assessment
- Intro is the best of the four because it keeps the frame: «على مكتبك الآن تسع مسودات ومواقف جديدة عليك». Stems vary
  more than elsewhere. Presentation only (Part F).

### Using and Caring for Work Devices

Chosen concept (devices `concepts.md`): three kinds of harm, slow (posture), sudden (batteries), in a moment (loss);
an activity done in the learner's real place.

#### D1 مكانك أمام الشاشة / Your desk and screen
- **Objective:** ج1, set up the workplace before starting. **Central idea:** fit the desk to you; raise a laptop.
- **Shape:** P T C P N src.
- **Mechanical:** an eight-line specification («الجلسة غير المضبوطة أمام الشاشة قد تسبب ألما في الرقبة والكتفين...»),
  then a checklist repeating it, then the goal field repeats it again; English "about an arm length away".
- **Arc:** the dining-table laptop with a sore neck is a recognisable opening; the do-it-now checklist is a genuinely
  physical activity, the best idea in the course [EJ].
- **Treatment:** *practical exercise*: make the lesson the setup. One source of truth: the checklist, with each item's
  reason in the item; the "why" per body part can live in an explorer (details with one item per part). Rephrase
  "arm length" without an apostrophe ("about as far as your outstretched arm"). Layers: path, explorer.

#### D2 لا تبق في الوضعية نفسها / Do not stay in one position
- **Objective:** ج2. **Central idea:** no posture is good all day; short, frequent breaks or a change of activity that
  gets you moving.
- **Shape:** P T S P src.
- **Mechanical:** the first prompt is about the guidance, not the learner («أي خطة أقرب إلى الإرشادات»); the agency is
  named inside the right answer's feedback («هيئة الصحة والسلامة البريطانية تفضل الفترات القصيرة المتكررة على الطويلة
  المتباعدة»); the text opens with what HSE does not set.
- **Arc:** the urgent report plus a postponed call is a clever situation (turn a needed task into movement).
- **Accuracy:** supported; the ledger says the 5 to 10 minutes figure is HSE's example and not a rule, and the lesson
  says so.
- **Treatment:** *structured explanation built on a turn*: the strongest idea is buried in a wrong option's feedback,
  "Even a good posture is not healthy if you hold it for a long time". Open with it, as the natural sequel to D1 (OSHA
  S7: "Regardless of how good your working posture is..."). Layers: path, procedure practice.

#### D3 الشحن الآمن / Charging safely
- **Objective:** ج3. **Central idea:** genuine charger, hard uncovered surface, not while asleep, no heat.
- **Shape:** P T P src.
- **Mechanical:** the multi-select has an absurd fourth option («الهاتف على الوضع الصامت»); the nine-line text restates
  the scene's answers; feedback names "The Scottish Fire and Rescue Service".
- **Language:** «بشاحن رخيص اشتريته من بسطة بعد أن ضاع الأصلي» is excellent local Arabic.
- **Arc:** the bedroom scene is vivid; the reveal is a repeat.
- **Treatment:** *spot the hazard*: keep the scene, replace the absurd option with a plausible near-miss (practice item,
  free to change), and let each option's feedback carry the reason so the text block can shrink. Layers: path.

#### D4 علامات الخطر / Warning signs
- **Objective:** ج4. **Central idea:** swelling, heat, smell, hissing, leaking, smoke mean stop, turn off, unplug,
  don't press, report; fire means get out and call.
- **Shape:** P S N P src.
- **Mechanical:** opens with a context-free list question ("Which of these signs mean you stop using the device") with
  an absurd option («الشاشة تبدو أخفت قليلا في ضوء الشمس»).
- **Arc:** the hissing laptop in a meeting is the real opening and comes last.
- **Accuracy:** emergency numbers given as «911 أو 998 كما يعرضها الدفاع المدني», exactly as the ledger allows.
- **Treatment:** *simulated situation*: begin in the meeting, with sound and heat; what now; then the steps (procedure
  practice); the fire notice as the escalation. Layers: path, procedure practice.

#### D5 قبل أن تقوم من مكانك / Before you get up
- **Objective:** ج5. **Central idea:** lock every time; never leave the device unattended in public or in a car.
- **Shape:** T P P src.
- **Mechanical:** opens with exposition «كثيرا ما يسرق اللصوص الأجهزة المتروكة في السيارات أو غرف الفنادق», then a
  fragment that repeats it («وفي الفندق خذه معك»), then the NCA model policy line.
- **Language:** «توقفت في طريق العودة لتصلي وتشتري حاجات» is the most Saudi line in the four courses [EJ]. English
  "boot" is British.
- **Treatment:** *decision challenge*: open in the cafe; the twist is that the lock protects the screen but not the
  device (already the feedback of a wrong option). Layers: path.

#### D6 استعد لفقد لا تتوقعه / Get ready for a loss you do not expect
- **Objective:** ج6. **Central idea:** know the reporting route before; after a loss, report at once and change
  passwords.
- **Shape:** P C T P src. The best-built lesson of the course [EJ]: «وقضى نصف يوم يسأل لمن يبلغ» is a real reason to
  continue; the checklist «استعد اليوم» is a tool; the airport case lands it.
- **Treatment:** keep; consider framing it as a "pre-mortem" (imagine the loss now). English "the passwords of the
  accounts signed in on it" can become "change every password that was signed in on it".

#### D7 مراجعة مختلطة / Mixed review
- Four new situations, three «ماذا تفعل». Keep; vary the stems.

#### D8 التقييم / Assessment
- Intro «أمامك ثمانية مواقف من العمل لم تمر بك في الدروس»; eight «ماذا تفعل»; English "The charger of your work laptop
  breaks" (in D3) and "the back cover of your work phone" (ت6). Presentation only.

### AI at Work

Chosen concept (AI `concepts.md`): a worked example that fades; a colleague's work first, then completed, then alone.

#### A1 هل تناسب هذه المهمة / Does this task suit the tool
- **Objective:** ذ1. **Central idea:** use the tool where you can check the output, the data is allowed and the decision
  is not one a person must make.
- **Shape:** T N D P P src.
- **Mechanical:** opens with five figures in one line, «أكثر إنجازا للمهام الفرعية بنحو 12 بالمئة وأسرع بنحو 25 بالمئة»
  / "completed about 12 percent more subtasks and worked about 25 percent faster"; reviewer B flagged the density and
  it was kept. The point of the study comes last: «فقد اتبع كثير منهم الأداة إلى استنتاج خاطئ». "What is her decision".
- **Language:** Arabic calques «داخل قدرتها», «أكثر إنجازا للمهام الفرعية».
- **Arc:** the insight is buried; the faded example (three tasks, then a fourth half done) is good.
- **Accuracy:** supported (S2 ledger: 758 consultants, 12.2, 25, 32 percent, 84.5 to 70.6); the ledger forbids the
  working-paper figures (25.1, 40, 19 points).
- **Treatment:** *sequence of discoveries*: the same tool made the same consultants better at one task and worse at
  another; reveal why: "Over-reliance on AI output, not ignorance of the task, was the mechanism of failure" (S2). One
  figure per line, the rest in a details reveal. Layers: explorer, path.

#### A2 ما لا يدخل الأداة / What stays out of the tool
- **Objective:** ذ4. **Central idea:** personal, customer and confidential data stay out of unapproved tools; rewrite
  without them; removing the name may not be enough.
- **Shape:** N T P P src.
- **Mechanical:** the vendor sentence «تقول OpenAI في صفحتها المحدثة في ديسمبر 2026» and its hedge take two lines.
- **Language:** «وحذف الاسم وحده قد لا يكفي فالأداة قد تستنتج من هو الشخص» is clear.
- **Arc:** a good before-and-after opening; the distractor «لخص شكوى خ م من حي النرجس عن فاتورة الشهر الماضي» is clever.
- **Treatment:** *before and after, then spot the identifier*: the request improves in front of the learner
  (draft-improves needs the draft as the situation's first line). Keep the vendor attribution (recorded rule) but in
  one line or a details block. Layers: path, draft improves.

#### A3 طلب واضح ثم متابعة / A clear request and then follow up
- **Objective:** ذ2. **Central idea:** goal, context, source, expectations; follow up with exact changes.
- **Shape:** N D T P P src.
- **Mechanical:** the text is two vendor citations with page dates; English "Your colleague wrote this full request".
- **Language:** «فأول ناتج بداية الحوار لا نهايته» is the best line of the course.
- **Treatment:** keep the worked-then-faded structure and make the fade visible (worked request, missing part, chosen
  follow-up). Layers: explorer (already), path.

#### A4 تحقق قبل أن تستعمل / Check before you use
- **Objective:** ذ3. **Central idea:** numbers, names, references and quotes are checked at their source; watch for
  bias.
- **Shape:** N T P P src.
- **Strength:** the best opening in the four courses, a near-miss told in four lines: «فتحت التقرير فلم تجد الرقم
  وبحثت عن الدراسة فلم تجد لها أثرا».
- **Mechanical:** the multi-select's fourth option «اسم شركتك في التوقيع» is rejected by anyone.
- **Accuracy:** supported (Scientific Reports 2023: 55 and 18 percent).
- **Treatment:** *guided investigation*: give the summary and the "report" in details and let the learner find the
  invented figure before the story's ending is told. Layers: explorer, path.

#### A5 اسمك على العمل / Your name on the work
- **Objective:** ذ5. **Central idea:** what goes out under your name is yours; correct clearly; disclose when the
  company requires it.
- **Shape:** T P src, 105 Arabic words; conventional by decision.
- **Mechanical:** opens on an abstraction, «المسؤولية عن الناتج تبقى عند الناس والجهة التي تستعمل الأداة».
- **Treatment:** *decision challenge*: start from yesterday's report with the wrong sales figure (already the practice)
  and the temptation to blame the tool (its wrong option). Avoid the colleague who suggests a silent fix (scored ت9).

#### A6 مراجعة قبل التقييم / Review before the assessment
- **Objective:** ذ6, ذ3, ذ5. Opens with the questions-for-management checklist, then three cases.
- **Treatment:** keep; the checklist may work better as the closing tool than as the opening.
- **Accuracy (low):** the disclosure case states «شركتك تطلب أن يذكر في التقارير ما كتب بمساعدة الأداة» as a given; a
  learner could read a hypothetical as actual policy. "Suppose your company requires" would remove the doubt.

#### A7 التقييم / Assessment
- Intro formula; ten «ماذا تفعل». Presentation only.

---

## Part C. Course by course

### Security Awareness
- **Good:** the strongest concept of the four (the false check), half-measure distractors that test real errors, the
  card as a work tool, the channel map, the best feedback lines.
- **Mechanical:** S2 to S7 share one rhythm (cold question, answer, question, "Rule N"); S6 is a stub; the course opens
  on housekeeping; the help-desk and supplier cases are told, never played.
- **Arabic:** the most natural of the four. **English:** mostly natural; possessive workarounds and the S2 title.
- **Recommended personality:** *decision challenge with consequences*, a field guide to how the trick works, closing
  on the card. Use the branching scenario (unscored) for one or two cases, and the channel map where the question is
  which channel reaches the real party.

### Marketing Basics
- **Good:** the draft desk role, realistic drafts (1 riyal renewing at 49, "no fees" plus 15 riyals, five stars before
  anyone tried), the implied-claim picture, the seven-question checklist, the best assessment intro.
- **Mechanical:** the desk frame lives only in the summary, M7 and M8; lessons M2 to M5 read as law memos; M3 and M6
  open with exposition or procedure; the businesses change with every draft.
- **Arabic:** sound but legal and list-like. **English:** legalese and possessive workarounds.
- **Recommended personality:** *editorial desk, before and after*: every lesson is a draft on the desk that the learner
  diagnoses and improves; the law sits in a reference drawer (details) that opens when the learner needs it.

### Using and Caring for Work Devices
- **Good:** the three-harms frame, the do-it-now checklist, the know-before-you-need checklist, local details (the
  stall charger, the prayer stop, Thursday evening), the hissing laptop.
- **Mechanical:** D1 to D4 open the same way; spec-sheet text; agencies named inside feedback; absurd multi-select
  distractors; D1's triple repetition.
- **Arabic:** natural in situations, list-like in exposition. **English:** "arm length", "the passwords of the
  accounts", "boot".
- **Recommended personality:** *practical exercise and sensory simulation*: "do it now" for the slow harms, "what do
  you notice" scenes for the sudden harms, a pre-mortem for loss.

### AI at Work
- **Good:** the faded worked example, the before-and-after prompt rewrite, the near-miss opening of A4, over-caution as
  a wrong answer (ت2, ت8), the best single line («فأول ناتج بداية الحوار لا نهايته»).
- **Mechanical:** A1 opens on statistics; vendor citations inside the text; A5 is a stub; "your colleague" has no name
  or voice; 16 of 22 questions ask «ماذا تفعل».
- **Arabic:** natural apart from A1's calques. **English:** "What is her decision", "Your colleague wrote this full
  request".
- **Recommended personality:** *guided investigation*: each lesson examines a request or an output with the colleague,
  then without her; the course's question is always "can I check this".

---

## Part D. The top ten editorial problems, ranked

| # | Problem | Evidence | Where |
|---|---|---|---|
| 1 | One lesson template per course: cold question, answer on the same page, second question, label or nothing, bibliography | Shapes table (A1); 17 of 28 teaching lessons open with a practice question; 18 of 20 non-Security lessons end on a question then sources; S1 to S7 end on "Rule N" | All |
| 2 | No withheld reveal and no consequence: the answer is printed under the question, and feedback states principles | Predict-then-reveal used 0 times; 30 of 107 right-option feedback lines restate the choice ("You ..."); 48 percent of wrong-option lines are "X does not Y" | All |
| 3 | One question stem | «ماذا تفعل» in 45 of 96 questions and 30 of 36 scored ones; identical four-line assessment intros | All, worst in AI and Devices |
| 4 | Openings without a reason to care, while the evidence packs hold strong supported hooks | S1 housekeeping; A1 statistics; M3 law; M6 steps; D5 exposition; unused: S28 help-desk impersonation, S2 over-reliance mechanism, OSHA S7 "no posture good all day" | S1, A1, M3, M6, D2, D5, S4 |
| 5 | Exposition as a citation memo | Agencies named in text and feedback (A4); the law's date line three times; vendor page dates in A2, A3, ت7 | M1 to M6, D2, D3, D5, A2, A3 |
| 6 | A generic, anonymous world | An unnamed colleague or manager in 35 of 96 situations; at least seven unrelated businesses in Marketing; no recurring character or setting | All, worst in Marketing |
| 7 | Endings that label or stop | "Rule two" to "Rule seven"; lessons end on the last question; M7 and S8 and S9 are the exceptions | All |
| 8 | English bent by the apostrophe ban and by translation | "the address of your manager", "the warranty of our rival", "last month campaign", "A real check and a false check", "arm length" | All |
| 9 | Arabic exposition in list and legal syntax | 24 of 45 (M) and 25 of 44 (D) text lines start with و; «وفيه أن», «وتضيف لائحته التنفيذية»; calques in A1 and M1 | M, D, A1 |
| 10 | Redundancy, stubs and dead distractors | D1 rules three times; S3 steps restate answers; S6 91 words, A5 105, M6 128; «الهاتف على الوضع الصامت», «اسم شركتك في التوقيع» | D1, S3, S6, A5, M6, D3, D4, A4, M3 |

Root cause behind all ten: the review system measures alignment and integrity, not voice; the owner's view has not been
recorded per dimension (A8).

---

## Part E. What is already good and must be kept

- **Assessment integrity:** new situations, one attempt, guess chance 1 to 8 percent with the retake, two wrong options
  that fail for different reasons, wrong-option feedback that names only its own flaw, painted cues, balanced option
  lengths, no reason clauses on wrong options only.
- **The concepts:** the false check and the card (Security); three kinds of harm (Devices); the draft desk
  (Marketing); the faded worked example (AI). These are good ideas under-delivered, not wrong ideas [EJ].
- **Specific lines and cases:** «الرد يذهب إلى من أرسل البريد نفسه فإن كان مزيفا جاءك التأكيد ممن زيفه»; «فمن يأخذه
  منك يستطيع أن يدخل باسمك»; «مثل جمل قلم غيمة ولا تستعمل هذا المثال نفسه»; «فأول ناتج بداية الحوار لا نهايته»;
  «أوقفوا رسائلكم»; «بشاحن رخيص اشتريته من بسطة»; «توقفت في طريق العودة لتصلي»; A4's near-miss; A2's initials and
  district distractor; M3's implied-claim picture; ت2 phone company ID, ت4 spoofed bank number, ت7 announced finance
  form (Security).
- **Tools that end in the work:** the pause and check card, «اعرف قبل أن تحتاج», «استعد اليوم», the seven pre-send
  questions, the questions for management, the do-it-now desk checklist.
- **Discipline:** every fact traced in a claims ledger; every company procedure left to "the way your company approves"
  and the manager; Saudi law where it was read; dates on volatile vendor statements; no stock phrases (none of the
  `writing.md` list appears); short lines; Arabic written first.
- **Callbacks that build:** S5 to S4, S3 to S1, D2 to D1 (implicit). More of these, not fewer.

---

## Part F. Constraints any rewrite must respect

1. **Fixed writing rules:** no punctuation, symbols, emoji or tashkeel in visible text; a sentence ends with a line
   break; EVES ARTS; no contractions or possessive apostrophes; `lint.py` passes.
2. **Objectives and goal fields:** the behaviours in each `brief.md` (س1 to س6, م1 to م6, ج1 to ج6, ذ1 to ذ6) and the
   matrices in each `design.md` stay. The goal field must still state every objective as an observable action, since
   the reviewer reads it as the objectives; it may be written more humanly but not shortened below that.
3. **Scored items keep their meaning:** situation logic, right answer, each distractor's distinct flaw, one attempt, the
   pass marks (7 of 9, 7 of 9, 6 of 8, 8 of 10). Wrong-option feedback must name only its own flaw (`retakes.md`,
   decisions 12); the explanation states the principle without restating the right option; stems stay neutral and carry
   no hinting condition; no reason clause on wrong options only; lengths balanced. Any wording change to a scored item
   needs a retake-path review.
4. **Transfer:** scored situations must stay new. New lesson openings must not borrow them (`assessment_repeats_practice`
   in `lint.py`). Notable collisions to avoid: Security ت1 (leaked shop password), ت3 (critical update before a
   presentation); Marketing ت1 (companies and individuals), ت5 (gift to a creator), ت8 (exhibition stop request), ت9
   (Ramadan plan); Devices ت1 (hotel room), ت7 (printer); AI ت9 (colleague suggests a silent fix).
5. **No invented content:** `docs/private/internal-sources/` is empty, so every company procedure, tool, channel and
   policy stays "the way your company approves" plus a question for the manager (gaps in `corrections.md`). No
   fictional product, incident or result that could be read as real (the rejected concepts marketing ب and AI ج).
   Hypotheticals should read as hypotheticals. Named characters only with the owner's agreement.
6. **External facts only from the evidence packs,** saying less than the source, never more. Specific limits recorded
   in the packs and designs: the Consumer Protection Law always "published 27 November 2026, in force 180 days after",
   never in force (it takes effect about 26 May 2027, after which every such line needs a new version); PDPL duties
   fall on the company, not the employee personally; vendor statements carry the vendor's name and page date; no AI
   working-paper figures (25.1, 40, 19 points); no 20-20-20 rule and no fixed break length; emergency numbers no more
   precise than "911 or 998"; NCA templates as national model practice, not company policy; "languages other than
   English", nothing about Arabic specifically; Mawthooq with its 2023 date; Scattered Spider as one group.
7. **Platform:** one page per lesson; a reveal lives in `details`, option feedback, or an experience layer; no video;
   no image helper in `build.py`; every lesson keeps a sources block; both languages share one structure (same options,
   steps and items). Available and unused: the branching scenario content block (unscored), predict-then-reveal with
   `details`, written conversation, case files.
8. **Experience layers are keyed to blocks** (`system.md`): the card reads the last paragraph of each rule notice, so
   rewritten notices keep the rule as their last paragraph; the draft-improves line must be the first line of the
   situation in both languages; painted cues must be copied exactly from the situation (`question_cue`); a changed
   lesson can drop parts, which must then be re-authored in the Creation Center.
9. **Owner decisions and process:** the chosen concept per course; the content delegation of 24 December 2026 with the
   owner alone publishing; the assessment intro's three facts (one answer, number to pass, retake after three days); no
   lesson after the Devices assessment (it could read as a completion requirement); "the way your company approves"
   kept to once per page where reviews reduced it. A published version never changes: any rewrite is a next version
   through the production pipeline (lint, claims check, two reviewer passes).

---

## Appendix 1. Supported facts that could open lessons (from the evidence packs)

| Course | Fact | Source in pack | Use |
|---|---|---|---|
| Security | One criminal group posed as company IT or help desk staff by phone and SMS to obtain credentials | S28 CISA AA23-320A | S4 opening; must say one group |
| Security | "It used to be easier to spot scams" | S1 NCSC | S1 opening |
| Security | Important email requests verified through a second type of communication | S22 NCSC, guidance for organisations (in the pack, not cited in the course) | S2 |
| AI | "Over-reliance on AI output, not ignorance of the task, was the mechanism of failure" | S2 HBS AI Institute | A1 reveal |
| AI | Accuracy fell to 70.6 percent with the tool and 60 percent with the tool plus a prompt overview | S2 | A1 details, with care: one figure per line |
| AI | Support agents: 15 percent average gain, 30 percent for the less experienced, little effect for the most experienced | S3 QJE 2025 | A1 or A3, optional |
| Devices | "Regardless of how good your working posture is, working in the same posture ... is not healthy" | S7 OSHA | D2 opening |
| Devices | Screen work does not cause permanent eye damage, but long spells tire the eyes | S4 HSE | D2 eye line, reframed |
| Devices | Devices are commonly stolen from cars and hotel rooms | S20 CISA | D5 (already used) |
| Marketing | A claim is judged by what it says and what it implies | FTC FAQ | M3 opening (the picture) |
| Marketing | Stopping must be as easy as consenting or easier, and free | PDPL regulation | M5 reveal |

## Appendix 2. Machine tells observed (for the editorial checklist)

- A meta line about the course before any content (S1).
- A taxonomy where a single example would do (S1 details, D1 specification).
- A label line before the rule ("Rule two").
- The same stem for every question; the same intro for every assessment.
- Feedback that restates the learner's choice in the second person past tense.
- Feedback that only denies ("X does not Y").
- Authority-first sentences ("The US Small Business Administration advises...").
- The same qualifying sentence repeated verbatim across lessons.
- Aphorisms repeated with small changes ("speaks to no one").
- Columns of verbless lines beginning with و.
- "The X of your Y" in English.
- Endings that stop on the last question.
- Anonymous actors ("a colleague", "your manager", "someone").

## Appendix 3. Counting method

The counts in Parts A and D come from a read-only Python script that loaded `build.py`'s writing helpers (without
Django) and each program file, then counted block kinds per lesson, prompts, feedback openings, phrases and lines.
Arabic word counts include situations, options and feedback, and exclude sources. Nothing was written to the
repository except this file.
