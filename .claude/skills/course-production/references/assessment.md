# Assessment and feedback

Read at stage 5 (design) and again when writing questions. The rubric's gate ب4 (assessment integrity) checks all of
this; the lint checks what it can.

## Contents
1. What to measure
2. The assessment design
3. Writing an item
4. Distractors
5. Feedback and the explanation
6. Attempts and the guess chance
7. Item checklist

## 1. What to measure

- Decisions in situations, not recall of the lesson's wording. Situation questions reach decision-making competence,
  the highest level the academy can measure.
- Use recall items only for knowledge the decisions depend on.
- Transfer needs situations the lessons did not show. If an assessment item repeats a lesson example almost word for
  word, it measures memory of that example (Pan and Rickard 2018; Butler et al. 2013).
- Ask what should be done (knowledge instruction), not what the learner would do: the first tracks understanding, the
  second tracks personality (McDaniel et al. 2007).

## 2. The assessment design

Write it before the lessons:
- The matrix: every objective has at least one practice question and at least one scored item that needs the
  objective's decision. No scored item measures something outside the objectives.
- Practice questions (not counted, unlimited attempts) sit inside lessons: before teaching a point (question first)
  and after it (retrieval). Say plainly that mistakes there are expected and do not count.
- Scored items come in new situations, mixed across topics (cumulative review) rather than one topic at a time.
- The pass mark is a policy choice; no study sets one for workplace courses. Write the reason for the chosen mark in
  `design.md`.
- Say it the way the platform works: right answers are needed to pass, not to complete. Completing means opening
  every lesson and doing every required activity («تحتاج إلى خمس إجابات صحيحة للنجاح», never «لإكمال الدورة»).
  The lint warns about the wrong wording.
- The course's goal field states every objective from the brief as an observable action; the reviewer reads the goal
  field as the course's objectives.
- Compute the guess chance (section 6) and keep it under the rubric's limit (default 10 percent).

## 3. Writing an item

- A situation with small, true-to-life details: who, when, what makes it hard. Never a generic "you received a
  suspicious message".
- A prompt built on an interrogative word, since there is no question mark: «ما أول ما تفعله», «أي هذه الرسائل»,
  «What do you do first».
- No negated prompts («أي مما يلي ليس») and no double negatives: without punctuation they are easy to misread.
- Three options are usually enough (Rodriguez 2005), as long as every one is plausible. Four or five only when each
  extra option is a real, distinct mistake.
- Options of similar length and form; the right answer must not be the longest or the most detailed. The lint warns
  when it is the longest in half the questions or more.
- No reason clause ("because", "so that", «لأن», «حتى») on wrong options only: a test-wise reader learns that the
  option explaining itself is the wrong one. The Phase 4 pilot's first draft had one on 11 of 18 wrong options and
  none on the right ones. Give reasons in the feedback, not in the option. The lint warns (`reason_cue`).
- A neutral prompt («ماذا تفعل»). A prompt that carries a condition such as «قبل أي تحويل» or «متى» hands over half
  the answer.
- No "all of the above" or "none of the above".
- One clearly best answer for single questions. Multiple-answer questions only when choosing the set is the skill.

## 4. Distractors

- Every wrong option is a mistake a real employee makes, for a reason the reviewer can name. The best source is the
  owner or a subject expert who has seen the mistake; models are weakest exactly here (Feng et al. 2024).
- A distractor that anyone rejects by common sense measures nothing and only raises the guess chance.
- In topics where the careful choice is socially obvious (security, safety, honesty), a test-wise person picks
  "the careful option" without studying. Wrong options there must be half-measures that look like care but break the
  rule the course teaches: replying to ask for written confirmation, checking the link before clicking, changing the
  password tomorrow. The calibration of 24 December 2026 found every scored item of a repaired security course
  answerable on general logic for lack of such options.
- A wrong statement can plant false knowledge unless feedback follows it (Roediger and Marsh 2005): every option gets
  feedback.

## 5. Feedback and the explanation

- Feedback for every option, right ones included: whether it is right, the principle, and the consequence in the
  situation. Example shape (no punctuation in the real text):
  «الرد على الرسالة نفسها يصل إلى المحتال
  التحقق يكون ببيانات تعرفها أنت لا ببيانات الرسالة»
- Aim it at the task, never at the person: no «أحسنت» and no «كان يجب أن تعرف».
- The explanation is shown after every answer, wrong ones included (`platform.md`). In a scored question with a
  second attempt it must state the principle and the cue in the situation without restating the right option, or the
  question must allow one attempt. The lint flags explanations and wrong-option feedback that repeat the answer's
  words; paraphrase is left to the reviewer.

## 6. Attempts and the guess chance

- Practice questions: unlimited attempts.
- Scored questions: one attempt, or two when the explanation does not give the answer away.
- A one-attempt scored question answered wrong can be retaken once after three days by a learner who is one question
  short of the pass mark once all scored questions are answered (`platform.md`, `docs/academy/production/retakes.md`).
  The feedback of the chosen wrong option is on screen at the retake. So in scored questions:
  - the two wrong options fail for different reasons, and
  - each wrong option's feedback names only its own flaw, never a rule that also rules out the other wrong option or
    names the right action.
  Reviewers check this as part of ب4. The assessment intro says it: one answer each, the number needed to pass, and
  that someone one answer short can retry what they missed after three days.
- The lint's guess chance counts this retake (`retake_chance`); `pass_by_guessing(program, retake=False)` gives first
  attempts only. The 10 percent limit applies with the retake counted (`decisions.md` section 12).
- Guess chance of one item: attempts divided by the number of possible answers (options for single questions, two to
  the power of the options minus one for multiple questions), capped at one. Unlimited attempts mean it is always
  passed in the end.
- The course's chance of reaching the pass mark by guessing combines all scored items; `lint.py` computes it exactly
  and warns above the limit. Four three-option items with two attempts and a 75 pass mark give 59 percent: such an
  assessment does not separate understanding from guessing. More items, fewer attempts, or plausible distractors fix it.

## 7. Item checklist

- [ ] Measures an objective's decision in a situation the lessons did not show
- [ ] Prompt built on an interrogative word, no negation
- [ ] Every option plausible, a named real mistake, similar in length to the right one
- [ ] No all or none of the above
- [ ] Feedback on every option: verdict, principle, consequence
- [ ] Explanation states the principle without restating the right option
- [ ] Attempts chosen with the guess chance in mind
- [ ] No punctuation, symbols or tashkeel in any visible field
