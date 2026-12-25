# Every lesson's presentation decision (25 December 2026, revised)

The current versions of the four courses: Security Awareness (version 6), Marketing Basics (version 4), Work Devices
(version 3), AI at Work (version 3). 32 lessons. Each lesson's objective is the behaviour its course design assigns
to it (`docs/academy/production/<course>-v2/design.md`, the structure table, and `brief.md`, the behaviours). The
experience was chosen for that objective from the lesson's own blocks. No word, question or answer was added or
changed. Authors change any of this in the Creation Center (`docs/academy/experience/system.md`).

**Why the courses differ.** Each course design names what sets it apart, and the experiences follow:
- **Security Awareness** is built on one card, pause and check, that gains a rule in each lesson. Its lessons get the
  card, and the channel map where a situation is about which channel reaches the real party.
- **Marketing Basics** judges drafts and chooses between wordings. Where a draft is reworded, the draft improves in front
  of the employee.
- **Work Devices** is situations, steps and a checklist for the place you actually work.
- **AI at Work** is a worked example that fades: explored first, then completed, then done alone.

**Earlier figures.** The first revision counted 28 lessons with an experience: 27 attached by migration 0017, and the
channel lesson, which already had its map from 0015 and gained its path in 0017. The other 4 lessons were left as they
were. This revision adds the card to two of those four (Security lessons 6 and 7). It adds the draft to three Marketing
lessons. 30 lessons now have an experience and 2 are conventional.

Parts: path of decisions; details explorer; channel map (situation, compare, rule); card; draft improves. Procedure
practice is automatic on every steps block (since release #35).

## Security Awareness (behaviours س1 to س6)

| Lesson | Objective | Experience | Why |
| --- | --- | --- | --- |
| 1 لماذا تبدو الرسالة مقنعة (1b1386ee) | س1 check an unusual request before acting | Explorer, path (2), card (rule 1) | Six signs explored one at a time; the card starts here, as the lesson says |
| 2 التحقق الحقيقي والتحقق الشكلي (a80b07d6) | س1 | Path (2), channel map (2 situations, compare, rule), card (rule 2) | The verification lab; the rule joins the card |
| 3 الرابط والمرفق (10fe2c86) | س2 handle a suspicious message without engaging | Path (3), channel map (2 situations), card (rule 3), practice | Which channel each option uses; the steps rebuilt from memory |
| 4 حين يطلب أحد الرمز (284a2fb6) | س3 never give a code or password | Path (2), channel map (2 situations), card (rule 4) | Support call and manager message drawn as routes |
| 5 حساب لا تفتحه كلمة مرور وحدها (5b0823c5) | س4 protect accounts | Path (2), card (rule 5) | Not about a channel |
| 6 التحديثات (c13f3eb5) | س6 install updates on time | Card (rule 6) | One decision, so no path; the rule joins the card |
| 7 الدقائق الأولى (121abd29) | س5 limit harm at once | Card (rule 7), practice | One decision; the steps rebuilt from memory; the card is complete |
| 8 البطاقة كاملة (7f19aee1) | all | Path (4), channel map (2 situations), practice on the whole card | The seven rules rebuilt from memory; four review decisions |
| 9 التقييم (60b7ecf6) | all | Path (9) | Where each answer ended, as the page already shows |

## Marketing Basics (behaviours م1 to م6)

| Lesson | Objective | Experience | Why |
| --- | --- | --- | --- |
| 1 لمن هذه الرسالة (85d85036) | م1 decide who the message is for | Path (2) | Two decisions; the options are not rewordings |
| 2 ما الذي يميز العرض فعلا (00c2e665) | م2 state what really sets the offer apart | Path (2), draft improves ("the best in the city") | The vague claim struck, the provable one in its place |
| 3 كل ادعاء يحتاج دليلا (b81b165d) | م3 no claim without evidence | Path (2), draft improves ("no fees"), practice | The hidden fee wording replaced by the clear one |
| 4 التوصيات والمراجعات (68543f20) | م4 disclose the relationship | Path (2), practice | Two decisions |
| 5 هل وافق (a3a45166) | م5 respect consent | Path (2), practice | Two decisions |
| 6 كيف تعرف أنها نجحت (112d435b) | م6 set a measurable goal before launch | Conventional, with practice | One decision; the steps rebuilt from memory |
| 7 مراجعة مختلطة (94ddf6e0) | م2 م4 م5 م6 | Path (4), draft improves ("thousands trust us") | Four drafts and situations; the inflated claim replaced by the true number |
| 8 التقييم (e83f6432) | all | Path (9) | The assessment |

## Work Devices (behaviours ج1 to ج6)

| Lesson | Objective | Experience | Why |
| --- | --- | --- | --- |
| 1 مكانك أمام الشاشة (53ab7c2d) | ج1 set up the workplace before starting | Path (2) | The checklist for the real place stays an activity |
| 2 لا تبق في الوضعية نفسها (abbc6ad8) | ج2 break long screen work | Path (2), practice | Steps for spreading tasks rebuilt from memory |
| 3 الشحن الآمن (ac5e2916) | ج3 charge safely | Path (2) | Two decisions |
| 4 علامات الخطر (b3714591) | ج4 stop using a battery that shows danger | Path (2), practice | What to do after the sign, rebuilt from memory |
| 5 قبل أن تقوم من مكانك (adacb1d7) | ج5 never leave the device open or unattended | Path (2) | Two decisions |
| 6 استعد لفقد لا تتوقعه (f815cc61) | ج6 limit the harm of losing the device | Path (2) | The prepare today checklist stays an activity |
| 7 مراجعة مختلطة (dd0afadc) | ج1 to ج3, ج5 | Path (4) | Four new situations |
| 8 التقييم (4d799058) | all | Path (8) | The assessment |

## AI at Work (behaviours ذ1 to ذ6)

| Lesson | Objective | Experience | Why |
| --- | --- | --- | --- |
| 1 هل تناسب هذه المهمة (511f4c86) | ذ1 decide whether the task suits the tool | Explorer, path (2) | The worked example (three tasks) explored one at a time, then completed, then alone |
| 2 ما لا يدخل الأداة (2845b276) | ذ4 keep restricted data out of unapproved tools | Path (2) | Completed, then alone |
| 3 طلب واضح ثم متابعة (9e32fbf4) | ذ2 write a clear request | Explorer, path (2) | The four parts of a request explored, then completed, then alone |
| 4 تحقق قبل أن تستعمل (5d244df3) | ذ3 check the output before using it | Path (2) | Completed, then alone |
| 5 اسمك على العمل (49ea4fac) | ذ5 own what goes out under your name | Conventional | One decision |
| 6 مراجعة قبل التقييم (c76fa6b0) | ذ6 ذ3 ذ5 | Path (3) | Three mixed situations |
| 7 التقييم (886fd238) | all | Path (10) | The assessment |

## Totals

- 30 lessons with a designed experience, 2 conventional by decision (112d435b with practice, 49ea4fac).
- 28 paths of decisions, 3 explorers, the channel map in 4 lessons (8 situations, and the lab's compare and rule), the
  card in 7 lessons (the 7 rules of Security Awareness), the draft in 3 Marketing questions. Procedure practice on 10
  steps blocks.
- Every part was checked before release against the published lessons (structure only, read only): the card reads
  each earlier rule correctly in Arabic and English, and the draft line is the first line of its situation in both.
