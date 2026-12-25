# Acceptance check before publication

This check was done on 24 December 2026 by an independent reviewer, a separate agent working read only, at 3c5ecdf. It
focused on scored question 1, whose last change had been checked only by its author after two narrow reviewers
disagreed (`review-2.md`).

## Question 1: accept after one fix

- Exactly one option is defensible. B applies KM1 (S10 and S11). C makes a claim about the whole market that nothing
  supports (S13).
- Neither wrong option's feedback rules out the other, so the retake stays a guess.
- **Fixed:** the explanation did not separate B from C. It now adds "state in it an advantage you can prove". Option C's
  feedback says "you have no evidence for", the course goal's own words, and its Arabic reads «تقول للأفراد إنها».
- **Known and not blocking:** B is C with the claim removed, so ordinary caution can settle a retake between them. This
  moves the guess chance from about 3.8 to about 3.97 percent, still under the 10 percent limit.

## The other scored questions, tested only for whether feedback gives the retake away

- **ت2, fixed:** option C's feedback named the checking rule that option A also breaks. It now reads "Quality is a
  general word that names no particular feature".
- **ت9, fixed:** option B's feedback ("a goal set after the results does not measure them") also ruled out option A,
  which set no target. Option A now sets a target on visits before launch, so its only flaw is the measure.
- The other questions pass the test.

## Checks after the fixes

- Lint: 0 errors and 0 warnings.
- `tests/test_programs.py` and `tests/test_course_lint.py` pass.
