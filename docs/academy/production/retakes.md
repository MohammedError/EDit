# Retakes of scored questions

Decided on 24 December 2026 under the owner's delegation ("Establish the most educationally sound retry policy within
the platform's capabilities. Document its limitations and implement it."). Implemented in `apps/courses/learning.py`
(`RETAKE_AFTER`, `retake_pending`), tested in `tests/test_course_retakes.py`.

## The policy

1. A scored question has one attempt (the production standard, `decisions.md`).
2. A wrong answer shows the verdict and what was said about the option chosen. It does not show the explanation that
   gives the right answer away.
3. Three days after that attempt the learner may answer that question once more. The page says so in place of
   "no attempts left", and the course summary lists those questions with the same words.
4. After the retake, right or wrong, the explanation is shown and the question is settled.
5. Passing the course ends every retake still to come: the explanations of the questions missed are then shown.
6. Questions with more than one attempt keep their attempts exactly as before, and get no retake. In the version 1
   courses (three options, two attempts) a third attempt would be answered by elimination.
7. An attempt that an administrator grants replaces the retake: it is open at once, and no retake follows it.

Nothing is reset or rewritten. Every attempt stays in the record as it was given, completion dates never move, and the
certificate follows a pass made on a retake the usual way.

## Why this one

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
- The feedback on the option chosen still says why that option is wrong. With three options it leaves two, so a
  retake guessed at random succeeds half the time. Security Awareness version 2 needs 7 of 9, so a learner below the
  mark still has to know most of the course.
- The platform does not record that a pass came from a retake on the certificate. The attempt numbers show it, in
  the attempt records.
- Three days is a judgement within the spacing literature, not a measured optimum for this course. Change
  `RETAKE_AFTER` if answer data later shows otherwise.
- The real fix for all of these is a bank of two or more parallel questions per scored objective, with the retake
  drawn from the other one. That needs a platform feature (a question group in the assessment) and is the next
  development to consider.
