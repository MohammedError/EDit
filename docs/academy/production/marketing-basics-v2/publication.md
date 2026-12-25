# Publication of Marketing Basics, the redesigned version

- **Live version 3, 24 December 2026.** It is the next version of «أساسيات التسويق». It was published by Claude under
  the owner's delegation, after the pipeline accepted it and after the fixes from the independent acceptance check
  (`acceptance-check.md`).
- **Learners:**
  - The two who had begun version 2 without finishing were moved to version 3 with the platform's own move.
  - The one who completed version 2 stays on it with their certificate. The certificate count was unchanged after
    publishing.
- **Checks before publishing:**
  - Lint: 0 errors and 0 warnings. The chance of passing by guessing is about 4 percent, counting the near-mark retake.
  - The full test suite passed.
  - Seen in a browser on a local copy.
- **On the live database after publishing,** inside a rolled-back transaction:
  - A newcomer gets version 3.
  - The 9 scored questions have one attempt each.
  - A first wrong answer keeps its explanation until every scored question is answered.
- **Backup** taken before publishing: `academy-manual-20261224-161829.dump`.
