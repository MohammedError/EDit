# Publication of AI at Work, the redesigned version

- **Live version 2, 24 December 2026.** It is the next version of «الذكاء الاصطناعي في بيئة العمل». It was published by
  Claude under the owner's delegation, after the pipeline accepted it and after the fixes from the independent
  acceptance check (`acceptance-check.md`).
- **Version 1 stays as it was.** Nobody had begun the course, so no learner was moved and no certificate exists.
- **Checks before publishing:**
  - Lint: 0 errors and 0 warnings. The chance of passing by guessing is about 2 percent, counting the near-mark retake.
  - The full test suite passed.
  - Seen in a browser on a local copy, at phone size in Arabic.
- **On the live database after publishing,** inside a rolled-back transaction:
  - A newcomer gets version 2.
  - The 10 scored questions have one attempt each.
  - A first wrong answer keeps its explanation until every scored question is answered.
- **Backup** taken before publishing: `academy-manual-20261224-164403.dump`.
