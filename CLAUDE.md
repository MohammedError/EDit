# EVES ARTS Academy

An internal academy for non-technical employees, built in Django. Course authors write courses in the Studio
(`/studio/`), employees take them at `/learn/`. Courses are drafted, then published as versions that never change.
This is the owner's own project, not the company's: never use evesarts.com, GoDaddy or any company system.
Talk with the owner in Arabic.

## Rules that do not bend

- Text that employees see has no punctuation, symbols, emoji or Arabic tashkeel, in either language, anywhere:
  courses, buttons, emails, certificates, the admin. A sentence ends with a line break. The brand is written EVES ARTS.
  English text has no contractions or possessive apostrophes. Course files are checked by `docs/academy/programs/lint.py`.
  Why: the company rejected copy that read as machine written, and the owner chose word choice and short lines instead.
- No invented content: no training material, policy, question, employee, result or certificate that the owner did not
  supply or that no source supports. Company facts come only from approved documents (`docs/academy/production/internal-sources.md`).
- No AI features inside the product. Claude may help produce content offline; employees never talk to a model.
- No video block, because the site is served from the owner's PC with a small upload link.
- The live site (https://academy.fanoun.workers.dev), its database and Docker are changed only with the owner's
  explicit approval for that change. Commits are made only when asked; pushing to GitHub needs its own approval.
- Never open `.env*`, `build/*access*` or any key or token file, and never commit a secret. `.claude/settings.json`
  denies reading them and asks before any edit in `campaign/`. Deployment is not affected: Docker reads the env file
  itself.
- The PC has 8 GB of memory: never run the dev stack and the preview stack at the same time.

## Courses

- Source of truth: `docs/academy/programs/<name>.py`, written with the helpers in `docs/academy/programs/build.py`.
- Check a course before building it: `python docs/academy/programs/lint.py <name>` (exit 1 means an error to fix).
- Build a course as a draft into the local database (never the live one):
  `PROGRAM=<name> OWNER=<author email> python manage.py shell -c "exec(open('docs/academy/programs/build.py', encoding='utf-8').read())"`.
  `build.py` refuses to replace a course that was ever published. A published course changes only through its next
  version: add `NEXT_VERSION=1` to rebuild its draft in place; published versions and learners stay untouched.
- How courses are produced, reviewed and accepted: the `course-production` skill and `docs/academy/production/`.
  The owner alone confirms the six review checks in the Studio and publishes.

## Running and testing

- Local server: `scripts/dev-local.ps1` (SQLite, console email, placeholder secret key).
- Tests: `pytest` from the project venv with the same environment variables the dev script sets.
- `campaign/` holds the owner's launch film work; touch it only when the task is about the films.
