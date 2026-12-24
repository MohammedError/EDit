# Review 6: wrong-option feedback and the near-mark retake

This review was done on 24 December 2026 by an independent reviewer, a separate agent working read only.

## Why

The near-mark retake (`../retakes.md`) leaves the feedback of the chosen wrong option on screen until the retake. The
content session found that feedback naming a rule shared with the other wrong option rules that option out too, so the
retake stops being a guess between two.

## First pass

The first pass rewrote ت2, ت3, ت4, ت5, ت6, ت7 and ت9 so that each wrong option names only its own flaw. It also
replaced the intro line about attempts.

## Review verdict

**Accept after fixes.** All the fixes were applied, each one supported by the evidence pack:
- **ت1:** option C was replaced ("change it on the shop account since that is where the leak was"). Its old flaw, a
  shared password, was part of option A's, so no wording could keep the retake open. Source S9.
- **ت2:** option A's feedback is now about a text that looks like the company's. Source S15.
- **ت3:** option C's feedback now names only the batching. Source S10.
- **ت4:** option A's feedback is about a faked number made to match (S27). Option B's is that a scammer can call back
  too (S17).
- **ت5:** option C's feedback is about the delay to help. Source S21.
- **ت7:** option A's feedback no longer echoes the right option.
- **ت8:** each wrong option names only its own flaw. Source S17. Some overlap remains, because both wrong options hand
  the code over.
- **ت9:** both feedback lines were narrowed to what the sources say. Source S7.
- **The intro line** now comes after the pass mark: "If you are one right answer short you get one more attempt three
  days later at each situation you missed".

## Known limit

ت2, ت4 and ت7 test the same rule. The right option's feedback on one of them can settle the retake of another. This
is recorded in `../retakes.md`, and only parallel questions remove it.

## Checks after the fixes

- Lint: 0 errors and 0 warnings. The chance of passing by guessing is 4 percent.
- `tests/test_programs.py` and `tests/test_course_lint.py` pass.
