# Retakes of scored questions

Decided on 24 December 2026 under the owner's delegation ("Establish the most educationally sound retry policy within
the platform's capabilities. Document its limitations and implement it."). Implemented in `apps/courses/learning.py`
(`RETAKE_AFTER`, `retake_pending`), tested in `tests/test_course_retakes.py`.

## The policy (corrected the same day, see "The flaw found in the first rule")

1. A scored question has one attempt (the production standard, `decisions.md`).
2. A wrong answer shows the verdict and what was said about the option chosen. Until every single-attempt scored
   question has had its attempt, it does not show the explanation, and the page says it will appear then.
3. Once they all have, a learner below the pass mark **who is within one question of it** may answer each such
   question they missed once more, three days after its attempt. The page says so, and the course summary lists those
   questions. Its explanation stays hidden until the retake.
4. A learner further from the mark gets no retake. The explanations show at once, and the summary says no attempts
   are left.
5. After the retake, right or wrong, the explanation is shown and the question is settled.
6. Passing the course ends every retake still to come, and the explanations of the questions missed are then shown.
7. Questions with more than one attempt keep their attempts exactly as before, and get no retake. In the version 1
   courses (three options, two attempts) a third attempt would be answered by elimination.
8. An attempt that an administrator grants replaces the retake: it is open at once, and no retake follows it.

## The flaw found in the first rule

- The first rule, deployed in the morning, gave every learner below the mark a retake of every missed question.
- The content session found the flaw: a wrong answer rules its option out, so with three options a retake is a coin
  flip. Each question then falls to pure guessing two times in three.
- For a pure guesser, the chance to pass went:
  - Security Awareness, 7 of 9 needed: from 0.8 to 37.7 percent.
  - Devices, 6 of 8: from 2.0 to 46.8 percent.
  - AI at Work, 8 of 10: from 0.3 to 29.9 percent.
- Raising the pass marks would still leave 10 to 20 percent, and would hurt people who know the material.
- Limiting the retake to learners within one question of the mark brings the guesser back under the 10 percent limit
  (worked out exactly by `lint.py`, which now counts the retake):
  - Security Awareness, 7 of 9: about 4 percent.
  - Devices, 6 of 8: about 8 percent.
  - AI at Work, 8 of 10: about 2 percent.
- It keeps the retake for the person it is meant for: someone a single slip kept from passing.
- Within two questions of the mark, the guesser would pass Security Awareness about 11 percent of the time, so the
  limit is one question.

Nothing is reset or rewritten. Every attempt stays in the record as it was given, completion dates never move, and the
certificate follows a pass made on a retake the usual way.

## Why a retake at all

- **Before this change** a learner who missed the pass mark on a one-attempt course stayed failed for good. The screen
  where an administrator could grant an attempt sits under `/manage/`, which the console no longer shows. A rule
  that never lets a person recover is weak training: the aim is that people end up able to do the task.
- **Mastery learning** gives learners who missed the mark corrective work and a second assessment of the same
  objectives. Meta-analyses found it raises achievement: Kulik, Kulik and Bangert-Drowns (1990), *Review of
  Educational Research* 60(2), building on Bloom (1968), *Learning for Mastery*, UCLA Evaluation Comment 1(2).
- **Spacing:** recall after a gap is learned better than recall straight after study. Cepeda and others (2006),
  *Psychological Bulletin* 132(3); retrieval practice itself, Roediger and Karpicke (2006), *Psychological Science*
  17(3). The three-day gap turns the retake into a spaced recall of the idea, not a copy of what was just read.
- **Feedback** that explains is what helps people learn: Hattie and Timperley (2007), *Review of Educational Research*
  77(1); Butler, Karpicke and Roediger (2007), *Journal of Experimental Psychology: Applied* 13(4), on feedback for
  multiple choice. So the explanation is held back only until the retake, never removed.
- **Rejected alternatives:**
  - An immediate retake measures nothing, since the explanation was just shown.
  - Grants given by an administrator one by one depend on a person and a hidden screen, and are uneven between learners.
  - A bank of parallel questions is the right long-term answer. The platform has no such feature, so it is listed in
    the next section.

## Limits

- The retake is the same question. Someone who remembers which option was right can pass it without understanding
  why. A pass on a retake is weaker evidence than a first-attempt pass. The three-day gap and the hidden explanation
  reduce this but do not remove it.
- The feedback on the option chosen says why that option is wrong. With three options it leaves two, so a retake
  guessed at random succeeds half the time. This is why the retake is limited to learners within one question of
  the mark.
- Questions that test the same rule can give each other away. In Security Awareness, ت2, ت4 and ت7 all test
  checking through a channel you know. The feedback still shown on whichever of them was answered right can settle
  the retake of another. Wrong-option feedback is written to name only its own flaw (review of 24 December 2026),
  but the right option's feedback cannot avoid stating the rule. Only parallel questions remove this.
- A learner further from the mark has no way back in the platform today, other than an attempt an administrator grants
  from a screen the console no longer shows. For them the sound answer is to study again and sit a parallel
  assessment, which needs the question bank below.
- The platform does not record that a pass came from a retake on the certificate. The attempt numbers show it, in
  the attempt records.
- Three days is a judgement within the spacing literature, not a measured optimum for this course. Change
  `RETAKE_AFTER` if answer data later shows otherwise.
- The real fix for all of these is a bank of two or more parallel questions per scored objective, with the retake
  drawn from the other one. That needs a platform feature (a question group in the assessment) and is the next
  development to consider.
