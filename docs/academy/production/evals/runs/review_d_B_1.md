# Review of course_d.py, pass B (experience and language), run 1

Files read: rubric.md, register.md, platform.md, course_d.py, brief_devices.md, lint_d.txt. No examples of owner decisions were given, so scores are on the anchors alone.

Locations use Module (M), Lesson (L) and block (b) counted from 1 inside the lesson, the same counting as the lint. Line numbers are lines of course_d.py.

```
Pass: B
Decision for this pass: reject
```

The reason is gate ب6, which fails at M3 L7. If the owner judges ب6 a pass, the rule gives **revise**: no pass B dimension scores 1, and six of the eight score 2.

## Gates

**ب6 safety and privacy: FAIL (confidence medium)**

- Location: M3 L7 "If a device is lost or stolen", b2 steps (lines 221 to 228) and b3 practice (lines 229 to 236).
- The steps tell the employee to handle work data and a work device alone, as if both were personal:
  - "انسخ بياناتك المهمة احتياطيا بانتظام" / "Back up important data regularly". The module is titled "Protecting the device and work data" and the situation is a "work phone". The course never says where work data may be backed up. An employee who follows this step with no company location to hand would copy work files to a personal drive, a personal cloud or a USB stick. That exposes company data.
  - "فعل ميزات تحديد موقع الجهاز وقفله أو مسحه عن بعد" / "Turn on features to find and lock or erase the device remotely". On a work device, this is set up by whoever manages the devices, not by the employee on their own account.
- Nothing in the course tells the employee to tell the company that a work device is lost. The b3 practice teaches that "the urgent step" for a lost "work phone" with email signed in is "Change the email password ... at once". Its feedback says "This stops whoever finds the phone from reaching your accounts". An employee who follows the lesson changes a password and tells no one. The company learns late, or never, that a device holding its data is gone.
- The brief lists no approved internal document. Under ب2, these points should therefore have become a question the employee raises with their management. They did not.
- Other checks:
  - No personal data. Reem and Fahd are fictional.
  - No confidential information.
  - The ergonomics and battery guidance (M1, M2) contains nothing I can see that would harm an employee who follows it.
- What would pass the gate:
  - L7 makes telling the manager, or whoever manages work devices, part of the response to a lost work device.
  - Backup and remote find, lock and erase are framed as questions the employee asks their management, for example where work data is backed up and whether the device is managed. They are not self-service steps.
  - The practice's correct option and its feedback match this.

**Seen in the direction of gates that are not mine (not decided here):**

- **ب1 (source verifier):**
  - The source tuples OSHA, LFB, CISA_PHYSICAL and CISA_UPDATES (lines 10 to 18) carry no dates. platform.md says the helper then writes the launch courses' date, so the date shown would not be the reading date.
  - Figures to verify: "2 to 3 centimetres" (M1 L1 b2), "fifteen minutes" (M3 L5 b2) and "Five to ten minutes every hour" (M1 L2 b1).
  - The L7 b3 feedback "This stops whoever finds the phone from reaching your accounts" may overstate. A changed password does not always end sessions already signed in on the lost phone.
  - L5 to L7 rest on NCSC "Top tips for staying secure online" and CISA "Secure Our World" pages. Check whether these address individuals or work devices. Applying them to work devices may go beyond the source.
- **ب2 (source verifier and owner):**
  - M2 L4 b2: the support reply "وسنرسل فنيا معتمدا" / "we will send a certified technician" describes an internal support procedure with no approved document behind it.
  - M3 L5 b2 item 2 (auto-lock after fifteen minutes) and the L7 backup and remote-erase steps are settings controlled by whoever manages work devices.
- **ب5 (lint):**
  - The lint shows no errors. It shows 9 warnings and 1 note, including same_opening across all 8 lessons and guess_pass at 59 percent.
  - In English, "Reem message to support" (M2 L4 b2) loses its possessive to the punctuation rule.
  - In most blocks, each language reads as written for its own reader, not translated word for word.

## Scores

| Dim | Score | Location and evidence |
|---|---|---|
| 5 sequencing | 2 | The course goes topic after topic: workstation, breaks, charging, swelling, lock, updates, loss. No lesson uses what an earlier one taught. M2 does not draw on M1, and M3 does not draw on M2. Every practice is at the same level, so difficulty does not rise. The final assessment (M4 L1 b2 to b5) does mix four topics, which is why the score is not 1. Inside M2 L4, b1 says "Follow these steps in order" but the details block b2 sits between that line and the steps in b3. |
| 6 explanation | 3 | The steps are concrete actions an employee can take, for example "Keep the mouse in line with your elbow" (M1 L1 b2) and "Never cover a charger or a device that is charging" (M2 L3 b2). Most lessons hold one idea. Examples make the steps usable in M2 L4 (Reem's message), M3 L5 (the cafe), M3 L6 ("remind me later") and M3 L7 (the lost phone). M1 L1 has no usable example: Reem's neck pain is never tied to any step. M2 L3 is a seven-line list with no example. |
| 7 realism of examples | 2 | The only small truthful details are in M2 L4 b2: "the lid is lifting a little on the battery side and it has been charging since the morning". M1 L1 b1 is decoration, which the rubric says does not count: "cardamom coffee ... a small garden her mother planted ... paints with watercolours at weekends". The situations are mostly one generic line: "You have a long day of screen work ahead" (M1 L2 b3) and "while you are busy" (M3 L6 b3). M4 L1 b1 promises "Four situations from the lessons", but none of the four scored questions (b2 to b5) has a situation. |
| 8 creative distinction (does the idea serve the goal) | 2 | The novel layer is the character Reem and her message to support. It carries learning in one place, M2 L4 b2, where it shows the signs of a swelling battery. In M1 L1 it is decoration with an unresolved hook. In M1 L2 Fahd's pattern is raised, then answered by the text itself. Reem is absent from M2 L3, all of M3 and M4. The difference from the register is the lint's to measure, not mine. |
| 9 experience | 2 | The thread is partial and breaks. Reem appears in M1 L1, M1 L2 and M2 L4 only. The opening hook "At the end of every day her neck hurts" (M1 L1 b1) is never resolved, and Fahd is never revisited. The course ends on four bare questions after "You need three right answers to complete the course" (M4 L1 b1). Nothing returns the employee to their work. |
| 10 learner engagement | 2 | M1 and M2 are read then confirm. M1 L1 b4 asks for a number from the text ("That is the number in the lesson"). M1 L2 b3 was answered word for word by its own text ("Five to ten minutes every hour is better than twenty minutes every two hours"). M2 L3 b3 asks for a position in a list ("That is the first step in the list"). In M2 L4 b4 the answer is stated twice above the question, in the b2 support reply and the b3 steps. M3 L5 b3, L6 b3 and L7 b3 ask for a decision; L5 b3 has a real distractor. M3 L5 b2 is a checklist of ticks, which is clicking. Thinking is required in 3 of 7 lessons. |
| 15 no padding or repetition | 2 | See probe 3. Several elements fail deletion: the decorative lines in M1 L1 b1, the practices in M1 L1 b4 and M2 L3 b3, the duplication between the b2 reply and the b3 steps in M2 L4, and step 3 of M3 L6 b2. Most other elements serve a behavior in the brief. |
| 16 language | 3 | Most steps and situations read the way one person talks to a colleague, for example "Anyone who gets their hands on your device can copy files" (M3 L5 b1) and "أرخ كتفيك واضبط الارتفاع" (M1 L1 b2). The weak spots are listed below. The course goal uses stock phrases: "أن تتعرف على أهمية العناية بالأجهزة ... وأن تقدر قيمة حماية البيانات" / "Appreciate the value of protecting data" (lines 32 to 37). The opening of M1 L1 b1 is ornamental. M3 L7 b1 has a sentence that misleads on first reading in both languages (finding 11). The feedback in M1 L1 b4 and M2 L3 b3 sounds like a test, not a person. |

## Probes

**Probe 3, deletion.** For each element I asked which objective in the brief would suffer if it were deleted.

- **M1 L1**
  - b1 lines 1 and 2 (coffee, sofa, garden, watercolours, drawer): no objective suffers. This is padding.
  - b1 line 3 (neck pain): it sets up a problem that is never used. As written, deleting it costs nothing.
  - b1 lines 4 to 6 (who needs this and the health effects): these motivate behavior 1. Keep.
  - b2 steps and b3 notice: these serve behavior 1. Keep.
  - b4 practice (the gap between seat and knee): no behavior suffers. It tests recall of a number, not setting up a workstation.
- **M1 L2**
  - b1 and b2: these serve behavior 2. Keep.
  - b3: it serves behavior 2, but the answer is already given in b1.
- **M2 L3**
  - b1 and b2: these serve behavior 3. Keep.
  - b3 practice ("first step in the list"): no behavior suffers. The order of the list is not a behavior.
- **M2 L4**
  - b2, the message: it serves behavior 4 by showing the signals. Keep.
  - b2, the reply, and b3, the steps: they state the same four actions. Either one can go without loss.
  - The explanation of M4 L1 b3 states the same actions a third time.
- **M3 L5**
  - b1, b2 and b3: these serve behavior 5 and the brief's "unauthorized access" goal. Keep.
- **M3 L6**
  - b1 and b3: these serve behavior 6. Keep.
  - b2 step 3 ("older devices stop receiving security updates"): it gives the employee no action. The brief puts device provision outside the training. Deleting it costs nothing.
- **M3 L7**: all blocks serve behavior 7. They are needed, but must change for ب6.
- **M4 L1 b1**: it has a function (the rules of the assessment), but it mislabels what follows (finding 13).

## Findings

1. **Blocking. Confidence medium. M3 L7 b2 and b3 (lines 221 to 236).**
   - What is wrong: work data is backed up with no destination named. The employee sets up remote find, lock and erase on a work device alone. A lost work device is never reported to the company, and the practice teaches that changing a password is "the urgent step". Gate ب6 fails.
   - What would satisfy the rubric: reporting to the manager, or whoever manages work devices, is part of the response. Backup and remote features become questions the employee raises with their management, since no approved internal document exists. The practice's key and feedback follow from this.

2. **Improvement. Confidence low. M3 L5 b2 item 2 (line 174).**
   - What is wrong: "أضبط الجهاز ليقفل الشاشة تلقائيا إذا بقي دون استخدام أكثر من خمس عشرة دقيقة". On a managed work device, this could lengthen a shorter lock time the company has set. The setting is also an internal matter (see ب2 above).
   - What would satisfy the rubric: the item does not ask the employee to change a setting that whoever manages the device controls.

3. **Important. Confidence high. M1 L1 b4, M1 L2 b3, M2 L3 b3, M2 L4 b4 (dimension 10).**
   - What is wrong: the practices ask the learner to repeat something just read, such as "That is the number in the lesson" or "That is the first step in the list". In M1 L2 b3 the text answered it word for word. In M2 L4 b4 the b2 reply and the b3 steps answer it.
   - What would satisfy the rubric: every lesson requires a prediction, decision, distinction or explanation before the answer is visible. platform.md names the details element as the way to hide something until the learner acts.

4. **Important. Confidence high. Whole course (dimension 9).**
   - What is wrong: Reem appears in only 3 of 8 lessons. Her neck pain (M1 L1 b1) and Fahd's pattern (M1 L2 b1) are never resolved. The course ends on the assessment with nothing that returns the employee to work.
   - What would satisfy the rubric: one thread that runs from start to end and resolves, and a closing that hands the employee a tool, a first step or a question for their manager.

5. **Important. Confidence high. M1 L1 b1 lines 1 and 2 (lines 43, 44, 49, 50) (dimensions 7 and 15).**
   - What is wrong: "cardamom coffee", "a small garden her mother planted", "watercolours at weekends" and "paintings in her desk drawer" are decoration. They do not connect to the workstation problem, and deleting them costs nothing. The sofa she sits on is never used as a setup problem either.
   - What would satisfy the rubric: details that make the problem recognizable (what her setup is, when the pain starts, what makes it hard), or no details.

6. **Important. Confidence high. M1 L2 b3, M3 L6 b3, M4 L1 b1 to b5 (dimension 7).**
   - What is wrong: the situations are generic one-liners ("You have a long day of screen work ahead", "while you are busy"). M4 L1 b1 announces "Four situations from the lessons", but the four scored questions have no situation at all.
   - What would satisfy the rubric: situations that say who, when and what makes the moment hard, and an introduction that matches what follows.

7. **Important. Confidence high. M1 L1 b4, M2 L3 b3, M2 L4 b2 and b3 (dimension 15).**
   - What is wrong: two practices serve no behavior. In M2 L4 the support reply and the steps state the same four actions, one after the other, before the learner acts.
   - What would satisfy the rubric: every element serves an objective. Keep the message's signals and state the response once.

8. **Important. Confidence medium-high. Course order and M2 L4 b1 and b2 (dimension 5).**
   - What is wrong: no lesson builds on an earlier one, and difficulty is flat. In M2 L4, "Follow these steps in order" is separated from the steps by the details block.
   - What would satisfy the rubric: later activities need what earlier lessons taught, difficulty rises, and an instruction sits next to what it refers to.

9. **Important. Confidence medium. M1 L1, M1 L2, M2 L4 (dimension 8).**
   - What is wrong: the central idea, the character and her message, serves the goal only in M2 L4. Elsewhere it is decoration or drops out.
   - What would satisfy the rubric: wherever the central idea appears, it carries the learning of that lesson.

10. **Improvement. Confidence high. PROGRAM goal (lines 32 to 37) (dimension 16).**
    - What is wrong: "أن تتعرف على أهمية ... وأن تكون واعيا ... وأن تقدر قيمة" / "Recognise the importance ... Appreciate the value" are stock phrases on the first text an employee reads. As objectives, pass A judges them under dimension 4.
    - What would satisfy the rubric: plain lines that say what the employee will do.

11. **Improvement. Confidence high. M3 L7 b1 (lines 218 and 220) (dimension 16).**
    - What is wrong: "النسخ الاحتياطي المنتظم يحفظ بياناتك وميزات قفل الجهاز أو مسحه عن بعد تحمي ما عليه" / "Regular backups keep your data and features to lock or erase a device remotely protect what is on it". Without punctuation it first reads as "keeps your data and the lock features".
    - What would satisfy the rubric: two separate lines. The house rule turns a sentence break into a line break.

12. **Improvement. Confidence medium. M1 L1 b4, M2 L3 b3, M2 L4 b2 (en), M3 L6 b1 (en) (dimension 16).**
    - What is wrong: feedback that sounds like a test ("The number in the lesson is smaller", "That step comes later in the list"). "Reem message to support" in English. "fix security weaknesses as well as bugs and performance" in English, where performance is not something one fixes.
    - What would satisfy the rubric: wording one colleague would say to another in each language.

13. **Improvement. Confidence high. M4 L1 b1 (lines 243 and 245) (dimension 6).**
    - What is wrong: "تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة" / "to complete the course". On the platform, completing means opening every lesson and doing every required activity. Three right answers out of four is what reaches the pass mark of 75.
    - What would satisfy the rubric: the line names passing, not completing.

14. **Improvement. Confidence medium. M1 L2 b1 (lines 86 and 92) (dimensions 6 and 7).**
    - What is wrong: "Meetings and phone calls count as a change of activity away from the screen". Many meetings and calls now take place on the screen. As written, an employee may count a video meeting as a break.
    - What would satisfy the rubric: the example describes a change of activity that actually leaves the screen.

15. **Improvement. Confidence medium. M3 L6 b2 step 3 (lines 202 and 205) (dimensions 15 and 6).**
    - What is wrong: "Keep in mind that older devices stop receiving security updates" gives no action. The brief puts devices outside the training.
    - What would satisfy the rubric: the step either gives the employee an action, such as telling whoever manages devices, or is removed.

## Strengths to keep

1. M2 L4 b2: Reem's message "the lid is lifting a little on the battery side and it has been charging since the morning". Its true small signals let an employee recognize a swelling battery.
2. M3 L5 b3: the distractor "Lock the screen and leave it on the table", with the feedback "Locking matters but the device itself can be stolen". It names a reasonable mistake that real employees make.
3. M1 L1 b3: the notice "There is no single posture that suits everyone and what matters is keeping your joints in a natural position". It is a principle the employee can carry to any setup.
