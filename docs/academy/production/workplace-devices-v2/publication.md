# Publication of Work Devices, the redesigned version

- **Live version 2, 24 December 2026.** It is the next version of «الاستخدام المهني لأجهزة العمل والعناية بها». It was
  published by Claude under the owner's delegation, after the pipeline accepted it (`review-1.md`, `review-2.md`,
  claims checked twice).
- **Version 1 stays as it was.** Nobody had begun the course, so no learner was moved and no certificate exists.
- **Checks before publishing:**
  - Lint: 0 errors, 0 warnings. The chance of passing by guessing is 8 percent, counting the near-mark retake.
  - The full test suite passed.
  - Seen in a browser on a local copy, at phone size in Arabic: the cover, the first lesson and the set-up checklist.
- **On the live database after publishing,** inside a rolled-back transaction:
  - A newcomer gets version 2.
  - The 8 scored questions have one attempt each.
  - A first wrong answer keeps its explanation until every scored question is answered.
- **Backup** taken before publishing: `academy-manual-20261224-113726.dump`.
- **Company procedures** the course does not invent stay worded as "the way your company approves", with a question
  for the manager (`brief.md`).
