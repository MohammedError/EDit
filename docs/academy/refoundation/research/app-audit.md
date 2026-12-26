# Application audit for the creative refoundation

Baseline: branch `refoundation/creative`, commit `3aa77e8`, read on 25 December 2026. Read only: no server was run, no
migration was run, no environment file was opened.

Every statement marked **Confirmed** cites the file and line it was read from. Statements marked **Assumption** could
not be proven from the repository alone (usually because the live values sit in `.env.academy`, which is not readable).

Line numbers refer to commit `3aa77e8`. While this audit was written, another task left uncommitted changes in the
same worktree: a "reveal" option for text and notice blocks (`apps/courses/blocks.py`, `learning.py`, `views.py`
`mark_reveals`, `learn_views.py`, `strings.py`, `templates/courses/learner/text.html` and `notice.html`,
`static/studio/js/blocks.js`, `learner.js`, `docs/academy/programs/build.py`, `lint.py`, new `tests/test_reveal.py`).
It shifts some line numbers in those files by a few lines and adds `data-reveal` markup to two block templates; it is
not otherwise covered here.

---

## 0. Findings in brief

| # | Finding | Basis |
|---|---|---|
| F1 | 30 routed screens are live with the default switches (18 public, 7 employee, 5 Studio). The editor alone holds 8 step views drawn by one script. | Section 3 |
| F2 | Three visual systems run side by side: `tokens.css` and the Studio sheets (new pages), `academy.css` (management and the retired portal), and the Django admin sheets. The two app systems define the same components under different names and token scales. | Section 4 |
| F3 | Every page under `/manage/` is hidden for GET by `CONSOLE_FOCUS` (on by default). That hides 25 management pages, including course results, certificate revoke and reissue, and grant attempt pages. Their POST actions still work. In production there is no screen to revoke a course certificate or grant an attempt. | `apps/core/middleware.py:123-139`, `config/settings.py:167` |
| F4 | The retired employee portal (`apps/learning`, `apps/certificates` pages, magic links) and the awareness admin are off by default (`LEGACY_EMPLOYEE_PORTAL=False`) but the unit test suite runs with them on. | `tests/conftest.py:24-40` |
| F5 | Dead code that a redesign can drop with no behaviour change: four email templates, the campaign handlers in `academy.js`, two functions in `main.js`, and about 45 CSS classes. | Sections 4.5, 5.2 |
| F6 | Designed experiences (`LessonExperience`) are live in the four courses, configured by data migrations 0015, 0017 and 0018. They hold configuration only, no learner data. | Section 6 |
| F7 | Two i18n defects in live code: the Studio joins share details with the Arabic word for "and" even in English, and shows an ISO date with hyphens. | `static/studio/js/main.js:593`, `:620` |
| F8 | Nine Playwright suites and about 12 unit test files pin class names or markup. Two unit tests pin generated files (`docs/design-rationale/index.html` from `tokens.css`, cover SVGs and `arts.css` from `covers.py`). | Section 8 |

---

## 1. Switches and roles

### 1.1 Feature switches (Confirmed)

| Setting | Default | Read at | What it does |
|---|---|---|---|
| `LEGACY_EMPLOYEE_PORTAL` | `False` | `config/settings.py:164` | Off: `LegacyPortalMiddleware` (`apps/core/middleware.py:79-120`) redirects `/my-progress/`, `/settings/`, `/programs/`, `/certificates/` to `AWARENESS_FRONTEND_URL`, `/verify/...` to `CERTIFICATE_VERIFY_BASE_URL`, and `/manage/awareness/`, `/manage/learning/`, `/manage/certificates/` to `/manage/`. `/sign-in/*` views redirect to `login` (`apps/accounts/views.py:30-60`). `LOGIN_URL` becomes `login` (`config/settings.py:174`). The context flag `LEGACY` hides awareness and learning links in the management sidebar (`templates/manage/base_manage.html:25`, `:39`). |
| `CONSOLE_FOCUS` | `True` | `config/settings.py:167` | `ConsoleFocusMiddleware` redirects every authenticated GET or HEAD under `/manage/` to `studio:courses` (`apps/core/middleware.py:123-139`). `home` sends management users to `studio:index` instead of `manage:dashboard` (`apps/core/views.py:21-32`). |
| `ACADEMY_SCENES` | `True` | `config/settings.py:169` | Adds `data-scenes` to `<html>` and loads `studio/scenes.css` and `studio/js/scenes.js` on learner pages (`templates/courses/base.html:2`, `templates/courses/learner/base.html:2,13,16`). Exposed as `SCENES` by `apps/core/context_processors.py:16`. |
| `COURSE_REQUIRE_SOURCES` | `True` | `config/settings.py:171` | Publishing is refused while a lesson has no sources block with a title (`apps/courses/services.py:99`, `:118`). |
| `COURSE_REQUIRE_REVIEW` | `True` | `config/settings.py:172` | Publishing is refused until all six review checks are confirmed for the exact draft (`apps/courses/services.py:121-122`, `:176-193`). |
| `EMAIL_TEST_MODE` | `True` | `config/settings.py:372` | Shows the test banner on management pages (`templates/manage/base_manage.html:3`). |
| `DJANGO_ROOT_URLCONF` | `config.urls` | `config/settings.py:116-123` | `config.urls_api` serves only `/healthz` and `/api/v1/` (`config/urls_api.py`). |

**Assumption:** the live stack uses these defaults. The live compose file reads `.env.academy` (`deploy/academy/compose.yml:27`), which was not opened. The tests and e2e notes are consistent with the defaults.

**Confirmed (live edge):** the live Caddy answers 404 to `/system-admin*`, `/webhooks*` and `/api/v1*` (`deploy/academy/Caddyfile`, the `@closed` matcher). The live compose has no `api` service and does not run `load_awareness` (`deploy/academy/compose.yml:67-95`). The awareness API and the Django admin are therefore not reachable from outside.

**Confirmed (tests flip the defaults):** `tests/conftest.py:24-26` sets `CONSOLE_FOCUS=False`, `COURSE_REQUIRE_SOURCES=False`, `COURSE_REQUIRE_REVIEW=False`, and `tests/conftest.py:37-40` sets `LEGACY_EMPLOYEE_PORTAL=True`. Only the tests that opt back in (`tests/test_authoring_center.py:14-17`) see production behaviour. The e2e server uses the defaults (`e2e/test_studio.py:52`).

### 1.2 Roles (Confirmed, `apps/accounts/roles.py`)

| Who | How they get it | Permissions that matter for screens | Lands on `/` |
|---|---|---|---|
| Anonymous | none | none | Welcome page (`apps/core/views.py:22-23`) |
| Employee | account plus an active `Employee` row (`apps/courses/learning.py:32-37`) | none (no group) | `learn:home` (`apps/core/views.py:28-29`) |
| Course author | group `course_author` | `author_course`, `publish_course` (`roles.py:65`, `:82`) | `studio:index` (`apps/core/views.py:26-27`) |
| Content editor | group `content_editor` | `author_course` only, cannot publish (`roles.py:77`) | `studio:index` (it is a management role: `roles.py:85`) |
| Reporting viewer | group `reporting_viewer` | view results, no export (`roles.py:79-80`) | `studio:index` under `CONSOLE_FOCUS`, but has no `author_course`, so `/studio/` answers 403 (`apps/courses/views.py:30-36`). **Gap**: this role has no usable page in production. |
| Training administrator | group `campaign_admin` (historical name) | people, mail, course management, assign, results (`roles.py:74-75`) | `studio:index` |
| System administrator | group `system_admin` | as above plus audit log (`roles.py:71-72`) | `studio:index` |
| The Administrator | the single superuser | all permissions; signs in only at `/administrator/sign-in/` (`apps/accounts/backends.py:16-44`) | `studio:index` |

---

## 2. Route map

Legend for Status: **Live** reachable with default switches; **Hidden** GET redirected by `CONSOLE_FOCUS` (POST still works); **Retired** redirected by `LEGACY_EMPLOYEE_PORTAL=False`; **Closed** blocked at the live edge.

CSS stacks are named in Section 4.2: **S-sign** (tokens, arts, studio), **S-console** (tokens, arts, studio, console), **S-editor** (tokens, arts, studio, workshop, console, authoring), **S-welcome** (tokens, arts, studio, welcome), **S-learner** (tokens, arts, learner, scenes, optional channels and experience), **S-employee** (tokens, arts, learner), **S-manage** (academy.css), **S-admin** (Django admin plus admin-plain.css).

### 2.1 Public and account routes (`config/urls.py`)

| Route | View | Template | CSS / JS | Access | Status |
|---|---|---|---|---|---|
| `/` | `core.views.home` (`apps/core/views.py:21`) then `welcome` (`:128`) | `welcome.html` | S-welcome; `pages.js` | anyone; signed-in users are redirected by role | Live |
| `/healthz` | `core.views.healthz` | JSON | none | anyone | Live |
| `/language/` | `core.views.set_language` (`apps/core/views.py:41`) | redirect | none | anyone, POST only | Live |
| `/accounts/login/` | `accounts.views.SignInView` (`apps/accounts/views.py:163`) | `registration/login.html` via `accounts/frame.html` | S-sign; `signin.js` | anonymous | Live |
| `/accounts/logout/` | Django `LogoutView` | redirect | none | signed in, POST | Live |
| `/account/` | `accounts.views.account` (`apps/accounts/views.py:74-93`) | `accounts/account.html` | S-employee; `account.js` | any signed-in user | Live |
| `/sign-up/` | `sign_up` (`:109`) | `accounts/sign_up.html` | S-sign; `signin.js` | anonymous | Live |
| `/sign-up/sent/` | `sign_up_sent` (`:136`) | `accounts/sign_up_sent.html` | S-sign | anonymous | Live |
| `/sign-up/verify/<token>/` | `verify_email` (`:179`) | `accounts/verify_email.html` | S-sign | anonymous; links only come from the Django admin action (`apps/accounts/admin.py:62`) | Live, rare |
| `/password/` | `password_reset` (`:198`) | `accounts/password_reset.html` | S-sign | anyone | Live |
| `/password/sent/` | `password_reset_sent` (`:211`) | `accounts/password_reset_sent.html` | S-sign; `signin.js` | anyone | Live |
| `/password/new/<uid>/<token>/` | `password_reset_confirm` (`:232`) | `accounts/password_reset_confirm.html` | S-sign | anyone; links only from the admin action (`apps/accounts/recovery.py:47-52`) | Live, rare |
| `/administrator/sign-in/` | `admin_views.sign_in` (`apps/accounts/admin_views.py:21`) | `accounts/administrator/sign_in.html` | S-sign | anonymous | Live |
| `/administrator/activate/<token>/` | `admin_views.activate` (`:39`) | `accounts/administrator/activate.html` | S-sign | token holder | Live |
| `/administrator/recover/` | `admin_views.recover` (`:59`) | `accounts/administrator/recover.html` | S-sign | anyone | Live |
| `/administrator/recover/sent/` | `admin_views.recover_sent` (`:67`) | `accounts/administrator/recover_sent.html` | S-sign | anyone | Live |
| axes lockout | django-axes | `registration/locked_out.html` (`config/settings.py:233`) | S-sign | after 5 failures | Live |
| `/sign-in/`, `/sign-in/sent/`, `/sign-in/link/<token>/` | `sign_in`, `sign_in_sent`, `magic_link_view` (`apps/accounts/views.py:38-71`) | `accounts/sign_in.html`, `sign_in_sent.html`, `magic_link.html` | S-sign | anonymous | Retired (redirect to `login`) |
| `/portraits/<uuid>/<size>/` | `people.views.portrait` (`apps/people/views.py:223-243`) | WebP bytes | none | per `portraits.visible` (`apps/people/portraits.py:219-231`) | Live |

### 2.2 Employee routes (`apps/courses/learn_urls.py`, all `@learner_page`: sign-in plus an `Employee` row, else `learn/no_record.html` with 403, `apps/courses/learn_views.py:30-43`)

| Route | View (`apps/courses/learn_views.py`) | Template | CSS / JS | Status |
|---|---|---|---|---|
| `/learn/` | `home` (`:101`) | `courses/learn/home.html`, `learn/row.html`, `learn/who.html` | S-employee; `pages.js` | Live |
| `/learn/journey/` | `journey` (`:69`) | `courses/learn/journey.html` | S-employee plus `journey.css` | Live |
| `/learn/<course>/` | `course` (`:262`) | `courses/learner/cover.html` (extends `learner/base.html`, includes `learn/bar.html`, `learner/contents.html`) | S-learner; `pages.js`, `learner.js`, `scenes.js` | Live |
| `/learn/<course>/enrol/` | `enrol` (`:203`) | redirect | none | Live (POST) |
| `/learn/<course>/<lesson>/` | `lesson` (`:297`) | `courses/learner/lesson.html` plus the block templates | S-learner plus `channels.css`, `experience.css`, `experience.js` when the lesson has an experience | Live |
| `/learn/<course>/answer/` | `answer` (`:392`) | JSON | called by `learner.js` | Live (POST, 120 per 10 min, `:26`) |
| `/learn/<course>/summary/` | `summary` (`:333`) | `courses/learn/summary.html` | S-learner | Live |
| `/learn/<course>/certificate/` | `certificate` (`:372`) | PDF from `apps/courses/certificates.py:183` | none | Live |
| `/learn/<course>/certificate/image/` | `certificate_image` (`:381`) | WebP | none | Live |
| `/learn/<course>/language/` | `read_in` (`:433`) | redirect | none | Live (POST) |
| `/learn/<course>/files/<asset>/` | `asset` (`:419`) | file | none | Live |

### 2.3 Studio, the Creation Center (`apps/courses/urls.py`, `@author_page`: `author_course`, else 403, `apps/courses/views.py:30-36`)

| Route | View (`apps/courses/views.py`) | Template | CSS / JS | Status |
|---|---|---|---|---|
| `/studio/` | `index` (`:85`) | `courses/index.html`, `courses/console/bar.html` | S-console | Live |
| `/studio/courses/` | `courses` (`:103`) | `courses/courses.html` | S-console | Live |
| `/studio/individual/` | `individual_section` (`:128`) | `courses/individual.html` | S-console | Live |
| `/studio/courses/<id>/` | `editor` (`:201`) | `courses/editor.html` (shell only) | S-editor; `main.js` and its imports | Live |
| `/studio/courses/<id>/archive/` | `archive` (`:189`) | redirect | none | Live (POST) |
| `/studio/courses/<id>/preview/` and `/preview/<lesson>/` | `preview` (`:388`) | `courses/learner/cover.html`, `lesson.html` with the preview bar (`templates/courses/learner/base.html:23-31`) | S-learner | Live (also `?embed=1`, `?version=`, `?language=`) |
| `/studio/courses/<id>/preview/answer/` | `preview_answer` (`:430`) | JSON, stores nothing | `learner.js` | Live |
| `/studio/courses/<id>/certificate/` | `certificate_sample` (`:292`) | PDF marked as sample | none | Live |
| `/studio/courses/<id>/share/preview/` | `share_preview` (`:502`) | email HTML in an iframe | none | Live |
| `/studio/assets/<id>/` | `asset` (`:310`) | file | none | Live |
| `/studio/api/courses/<id>/` and `/publish/`, `/history/`, `/intended/`, `/assets/`, `/links/`, `/share/` | `api_*` (`:237-497`) | JSON | `store.js`, `main.js` | Live |

### 2.4 Certificate verification

| Route | View | Template | CSS | Status |
|---|---|---|---|---|
| `/check/` | `courses.check_views.form` (`apps/courses/check_views.py:30`) | `courses/check.html` | S-employee | Live |
| `/check/<number>/` | `courses.check_views.certificate` (`:39`) | `courses/check.html` | S-employee | Live; 60 lookups per 10 minutes per address (`:18`) |
| `/verify/`, `/verify/<code>/` | `certificates.views.verify` (`apps/certificates/views.py:39`) | `certificates/verify.html` | S-manage | Retired (redirect to the Pause frontend) |
| `/certificates/`, `/certificates/<code>.pdf` | `certificates.views.mine`, `download` | `certificates/mine.html` | S-manage | Retired |
| `/api/v1/certificates/<id>` | `awareness.api.verify_certificate` | JSON | none | Closed |

### 2.5 Management (`templates/manage/base_manage.html` shell, S-manage, `academy.js`)

All GET pages below are **Hidden** by `CONSOLE_FOCUS`; the ones under the three legacy prefixes are also **Retired**.

| Area | Routes (file) | Templates | Permission |
|---|---|---|---|
| Overview, audit, mail | `/manage/`, `/manage/audit/`, `/manage/email-provider/`, `/manage/email-log/` (`apps/core/manage_urls.py`, `config/urls.py:51`) | `manage/dashboard.html`, `manage/audit_log.html`, `outbox/provider_status.html`, `outbox/email_log.html` | management role; `core.view_auditlog`; `outbox.*` |
| Employees | `/manage/employees/` list, `new/`, `<pk>/edit/`, `import/`, `import/<pk>/`, `export.csv`, `organisation/`, `organisation/add/` (`apps/people/urls.py`) | `people/employee_list.html`, `employee_form.html`, `import_upload.html`, `import_review.html`, `organisation.html` | `people.*` |
| Course results | `/manage/courses/`, `<course>/`, `<course>/<pk>/`, `<pk>/attempt/` (POST), `<pk>/<number>/` (POST revoke or reissue), `<pk>/<number>/pdf/` (`apps/courses/results_urls.py`) | `courses/results/index.html`, `course.html`, `person.html` | `courses.view_course_results`, `manage_course_results` |
| Training | `/manage/training/`, `library/<course>/` (POST, used by the Studio courses page), `people/`, `assign/<course>/`, `.../preview/`, `.../create/`, `assignments/<pk>/`, `.../act/` (`apps/courses/training_urls.py`) | `courses/training/overview.html`, `assign.html` (plus `static/js/assign.js`), `assignment.html` | `courses.view_course_results`, `assign_course` |
| Awareness | `/manage/awareness/...` (`apps/awareness/manage_urls.py`) | `awareness/manage/results.html`, `participant.html`, `certificates.html`, `_breakdown.html` | `awareness.*` |
| Learning programs | `/manage/learning/...` (`apps/learning/manage_urls.py`) | `learning/manage/programs.html`, `program_settings.html`, `report.html`, `learner.html`, `_breakdown.html` | `learning.*` |
| Legacy certificates | `/manage/certificates/...` (`apps/certificates/manage_urls.py`) | `certificates/manage_list.html`, `manage_detail.html` | `certificates.*` |

### 2.6 Retired employee portal (`apps/learning/urls.py`, `simple_base.html`, S-manage)

`/my-progress/`, `/settings/`, `/programs/<slug>/`, `/programs/<slug>/quiz/...`, `/programs/<slug>/<lesson>/...` with templates `learning/progress.html`, `settings.html`, `program.html`, `quiz_intro.html`, `quiz_attempt.html`, `quiz_result.html`, `lesson.html`, and `learning/home.html` (only through `home` when the switch is on, `apps/core/views.py:30-32`). All **Retired**.

### 2.7 Infrastructure

| Route | Status |
|---|---|
| `/api/v1/*` awareness API (`apps/awareness/api_urls.py`) | Closed at the edge; still routed by `config.urls` |
| `/webhooks/postal/` (`apps/outbox/views.py:101`) | Closed |
| `/system-admin/` Django admin (`templates/admin/base_site.html`, `admin-plain.css`, `admin-plain.js`) | Closed at the edge; superuser only |

---

## 3. Screens and states

### 3.1 Live screen count (Confirmed against Section 2)

| Group | Screens | Count |
|---|---|---|
| Public | welcome, sign in, sign up, sign-up code, verify link, password request, password code, password link, Administrator sign-in, activation, recovery, recovery code, lockout, check form, check result, 403, 404, 500 | 18 |
| Employee | home, journey, course page, lesson, summary, account, no record | 7 |
| Studio | create a course, courses, individual training, editor, preview | 5 |
| **Total live** | | **30** |
| Hidden by `CONSOLE_FOCUS` | management GET pages in 2.5 | 25 |
| Retired by `LEGACY_EMPLOYEE_PORTAL` | 2.1 magic link pages, 2.4 legacy certificates, 2.6 portal | 13 |

### 3.2 Map of screens and states to files

| Screen or state | Files | States and notes |
|---|---|---|
| Loading | `templates/courses/editor.html` (stage heading shows `t.loading`); `.ring` in `static/studio/tokens.css:479-504`; `main.js:50-65` save status | Only the editor has a loading or saving state: `loading`, `saving` (ring), `unsaved`, `saved` with server time, `offline`, `failed` (retry), `signed_out` (sign in again). Management forms add `.is-loading` to `.btn` (`static/js/academy.js:15-22`, `academy.css:171-176`). Learner pages have none. |
| Sign in | `templates/registration/login.html`, frame `templates/accounts/frame.html` | error, reset done (`?reset=1`), link to code page for unconfirmed accounts (`apps/accounts/views.py:169-176`) |
| Registration | `templates/accounts/sign_up.html`, `includes/password_field.html`, `static/studio/js/signin.js` | form error, mismatch, weak password, live rule ticks (`data-rule`, `data-miss`) |
| Email verification (6 digit code) | `templates/accounts/sign_up_sent.html`, `includes/code_field.html`, `includes/email_field.html` | just signed up (address known), came back later (address field), pending, wrong code, limited, resent, wait; link variant `accounts/verify_email.html`: valid, expired, used, replaced, limited, unknown |
| Password recovery | `accounts/password_reset.html`, `password_reset_sent.html`, `password_reset_confirm.html` | form error; code page with wrong, limited, mismatch, rule failures; link page valid or dead |
| Administrator sign-in and recovery | `templates/accounts/administrator/sign_in.html`, `activate.html`, `recover.html`, `recover_sent.html` | done activated or reset, locked, wrong; activation and recovery variants; dead link states used, expired, limited, invalid |
| Welcome for visitors | `templates/welcome.html`, `static/studio/welcome.css`, view `apps/core/views.py:128-165` | arch of portraits and cover tiles, three steps, library shelf (only if courses are in the library), people count only from 10 (`:164`, `:168`) |
| Employee home | `templates/courses/learn/home.html`, `learn/row.html`, `learn/who.html` | greeting by time of day, owed count, weekly presence, focus course (required, going, optional, with why, note, due, late), required shelf, optional shelf, library (new, going, done, per-course presence), empty library, completed gallery with certificate link, portraits band |
| Course library | the library section of `learn/home.html` (no separate page) | states `new`, `going`, `done` (`learn_views.py:194-195`) |
| Course details | `templates/courses/learner/cover.html` | not enrolled (enrol button), enrolled (resume with lessons and time left), finished (summary link), moved to a new version notice (`cover__note`), reading language switch, facts, rule with pass mark |
| Journey page | `templates/courses/learn/journey.html`, `static/studio/journey.css`, `apps/courses/journey.py` | empty (only joined), figures, months of milestones: joined, started, returned, passed, certificate |
| Lesson player | `templates/courses/learner/lesson.html`, `learner/contents.html`, `static/studio/js/learner.js` | rail with state marks, course line and track, flow of blocks, incomplete block notice (preview only), `#here` status, onward (previous, next, summary, end), folded contents on narrow screens |
| Lesson blocks | `templates/courses/learner/<kind>.html` for 12 kinds (`apps/courses/blocks.py:8-10`) | see 3.3 |
| Lesson experiences | `apps/courses/experiences.py`, `static/studio/js/experience.js` and parts | see 3.4 |
| Questions and feedback | `learner/question.html`, `learner.js:98-200` | right, wrong, explanation, painted cue (`learner.js:108-135`), attempts left, retake later, retake undecided, no attempts (`learn_views.py:322-328`) |
| Retakes | `apps/courses/learning.py:212-330` | retake opens 3 days after the attempt and only near the pass mark (`:227-235`); explanation held back while a retake is pending (`:313-326`) |
| Results (employee) | `templates/courses/learn/summary.html` | passed with certificate (finale, award image, PDF, other language, letter paper, check link), passed without certificate, not passed (waiting for retake, can try again, no more tries), not finished (what is left by lesson) |
| Certificates | PDF `apps/courses/certificates.py:183-258` (QR via `segno` at `:248-253`), image `:261`, list on `accounts/account.html`, verification `courses/check.html` | check page states: form, missing, limited, valid, revoked, replaced |
| Profile / account | `templates/accounts/account.html`, `static/studio/js/account.js` | saved message, language choice, less motion toggle (shown by script), certificates gallery |
| Language switching | `templates/courses/language.html` (included 6 times), view `apps/core/views.py:41-68` | page language; separate course reading language on the course page (`cover.html` `reading` form) |
| Creation Center home | `templates/courses/index.html` | create form, error, unfinished drafts with step meter |
| Course creation | `courses/index.html` POST, `apps/courses/services.py:426` | opens the editor at `#about` |
| The five steps | `static/studio/js/main.js`, `journey.js` (rail), `outline.js`, `blocks.js`, `richtext.js`, `designer.js`, `preview.js`, `finder.js`, `store.js` | see 3.5 |
| Lesson editor | `main.js:174-192` `lessonView`, `blockItem` `:129`, `inserter` `:105`, `palette` `:98`; `blocks.js`; `richtext.js` on `vendor/prosemirror.js` | slash insert, block menus, issues per block, translation mode (`is-translating`) |
| Experience designer | `static/studio/js/designer.js` (`experiencePanel` `:50`), styles `studio.css:1526-1632` | offered part types, draft vs published, problems, publish (needs `publish_course`), discard |
| Preview | `courses/learner/*` with preview bar; in-editor `preview.js` panel (`#live`), review step device frames `main.js:559-572` | phone or wide, embedded, by version, by language, archived notice |
| Review checks | `main.js:485-499` `reviewList`; server `services.py:176-193` | six checks bound to the draft digest |
| Publishing | `main.js:823-872` `publishView`, `sealed` `:743` | what is left by step, notes, nothing to publish, ready but no permission, publish form with note, sealed moment |
| Versions | `main.js:862-868`, restore `:715-726`, undo banner `:858-861` | open version preview, restore into draft, undo restore |
| Availability and sharing | `main.js:574-713` `shareView`, server `apps/courses/sharing.py` | library on or off, general assignment, personal email with preview iframe and send status, end assignment, move unfinished learners (confirm dialog) |
| Individual training | `templates/courses/individual.html`, `apps/courses/individual.py` | form with error, list with draft, ready, sent |
| Results pages (management) | `templates/courses/results/*.html` | Hidden (F3) |
| Error 403 | `templates/403.html` | denied |
| Error 404 | `templates/404.html` | lost |
| Error 500 | `templates/500.html` | standalone file with hard-coded `/static/` paths and bilingual hard-coded text |
| Empty states | `courses/courses.html` (`.blank`), `learn/home.html` (`.empty`), `learn/journey.html` (`.journey-empty`), `learner/contents.html` (`l_no_lessons`), `academy.css:234-238` (`.empty` on management) | five patterns, no shared component |
| Confirmation dialogs | `window.confirm` at `main.js:599`; `[data-confirm]` in `academy.js:24-29` (management only) | deletion uses an undo toast instead (`main.js:1015`) |
| Toasts and notices | `#toast` and `toast()` `main.js:21`, `:67-74`; `.banner` `studio.css:4-20`; Django messages `includes/messages.html` (`.alert`, management) and `account.html` (`.account__said`); `.said`, `.wrong` on account pages | six notice styles across two systems |
| Mobile navigation | management: menu button `data-nav-toggle` (`base_manage.html:50`, `academy.js:5-12`); employee: `app-bar` wraps (`learner.css:1575+`); editor header on phones (`authoring.css:419-487`); lesson contents fold (`templates/courses/learner/lesson.html:25`) | no shared pattern |
| Emails | `templates/emails/academy/message.html` and `.txt` built by `apps/courses/mail.py:264-288` | 13 kinds (`mail.py:37-215`): `account_verify`, `account_verify_again`, `password_reset`, `password_changed`, `account_exists`, `account_ready`, `sign_in` (retired), `course_passed`, `personal_course`, `admin_invite`, `admin_recover`, `admin_activated`, `admin_password_changed`. Awareness kinds use `templates/emails/outbox/message.html` (`apps/outbox/render.py:166`). |

### 3.3 Lesson block types (Confirmed, `apps/courses/blocks.py:8-10`, templates in `templates/courses/learner/`)

| Kind | Template | Learner script | Style | Activity |
|---|---|---|---|---|
| text | `text.html` | none | `.prose` | no |
| image | `image.html` | none | `.figure` | no |
| file | `file.html` | none | `.download` | no |
| notice | `notice.html` | read by `card.js`, `channels.js` | `.notice` | no |
| steps | `steps.html` | `practice.js` (3 or more steps, unless `practice` is false) | `.procedure`, `.steps`, `.practice` | practice only, never scored |
| details | `details.html` | `explorer.js` when the experience has an explorer | `.unfold` | no |
| scenario | `scenario.html` | `scenario.js` | `.scenario` | practice only; not used by any course source in `docs/academy/programs/` |
| sources | `sources.html` | none | `.cited` | no |
| divider | `divider.html` | none | `.divide` | no |
| question | `question.html` | `learner.js`, `scenes.js`, `decisions.js`, `channels.js`, `rewrite.js` | `.activity`, `.choice`, `.result` | yes, scored with a pass mark |
| checklist | `checklist.html` | `learner.js` | `.activity` | yes |
| acknowledgment | `acknowledgment.html` | `learner.js` | `.activity` | yes |

### 3.4 Lesson experience types (Confirmed, `apps/courses/experiences.py:8-31`, loader `static/studio/js/experience.js:6-7`)

| Type | Needs | Module | Style |
|---|---|---|---|
| decisions | 2 or more questions | `decisions.js` | `experience.css` (`.decisions`) |
| explorer | a details block with 2 or more items | `explorer.js` | `experience.css` (`.explorer`) |
| channel | a question with a situation, routes, real party | `channels.js` | `channels.css` |
| compare | 2 notices, real party | `channels.js` | `channels.css` |
| rule | a notice, real party | `channels.js` | `channels.css` |
| card | a notice plus earlier notices | `card.js` | `experience.css` (`.rule-card`) |
| rewrite | a single choice question with a draft line | `rewrite.js` | `experience.css` (`.rewrite`) |

### 3.5 The five steps in the editor (Confirmed)

Steps are the same on server and client: `apps/courses/services.py:196` and `static/studio/js/journey.js:11`. Routes inside the editor are hash based (`main.js:949-972`); old hashes are aliased.

| Step | Hash | Drawn by (`main.js`) | Main styles |
|---|---|---|---|
| 1 About | `#about` | `aboutView` `:316`, `poster` `:224`, `purposePicker` `:243`, `audiencePicker` `:254`, `languagesPanel` `:296`, `durationLine` `:343`, `coverPicker` `:434` | `workshop.css` identity, purpose, chips |
| 2 Content | `#content`, `#structure`, `#lesson/<id>`, `#trash` | `startView` `:194` (paste a plan, `plan.js`), `lessonView` `:174`, outline board and rail (`outline.js`), `trashView` `:443` | `studio.css` outline, lesson canvas, block editors; `workshop.css` board and rail |
| 3 Completion and passing | `#assess` | `assessView` `:365`, `scoringChoice` `:404` (default pass mark 75, `:403`) | `workshop.css` assessment |
| 4 Review and preview | `#review` | `reviewView` `:550`, `sourcesView` `:525`, `previewView` `:559`, `linkChecker` `:461`, `notesPanel` `:508`, `reviewList` `:485` | `authoring.css` sources, device, notes |
| 5 Publish and share | `#publish` | `publishView` `:823`, `shareView` `:574`, `openingView` `:728`, versions | `workshop.css` publishing, `authoring.css` availability, `studio.css` versions |

Around every step: header `frame` (`editor.html:12-28`), step rail (`journey.js:61-80`), outline, onward links (`main.js:926-936`), live preview panel (`preview.js`), finder dialog (Ctrl K, `finder.js:30-51`), toast, conflict banners (`main.js:76-96`).

---

## 4. Styles

### 4.1 Inventory (Confirmed: sizes from the file system, loaders from `{% static %}` tags)

| File | Bytes | Lines | Loaded by | Main components |
|---|---|---|---|---|
| `static/studio/tokens.css` | 14529 | 570 | `courses/base.html:10`, `courses/learner/base.html:10`, `500.html` | font face, colour, type, space, radius, motion tokens; reset; `.button`, `.plain`, `.field`, `.input`, `.hint`, `.wrong`, `.check`, `.mark`, `.art`, `.ring`, `.lockup`, `.skip`, `.sr-only`, view transitions, signature motion |
| `static/studio/arts.css` | 1148 | 11 | same as tokens | the ten `art--<name>` colour pairs; generated by `scripts/build_covers.py` |
| `static/studio/studio.css` | 30761 | 1632 | default head of `courses/base.html:13`; `welcome.html`; `index.html`; `courses.html`; `individual.html`; `editor.html`; `500.html` | notices and toast, outline, lesson canvas, block editors, ProseMirror, cover picker, versions, sign-in frame (`.signin`), an old library (`.masthead`, `.ledger`, dead), purposes, experience editor |
| `static/studio/console.css` | 7803 | 371 | `index.html`, `courses.html`, `individual.html`, `editor.html` | console bar, create form (`.begin`), drafts (`.resume`, `.meter`), course shelf (`.shelf`), `.tag` |
| `static/studio/workshop.css` | 29693 | 1292 | `editor.html` | five steps rail (`.journey`), bench, rail, board, identity, assessment, publishing, preview, finder, choreography, small screens, purposes, translation desk, review facets |
| `static/studio/authoring.css` | 11474 | 487 | `editor.html` (after workshop) | overrides of frame, rail and bench; sources, device preview, notes, availability, phone header |
| `static/studio/learner.css` | 44757 | 2334 | `learner/base.html`, `learn/home.html`, `learn/journey.html`, `account.html`, `check.html` | preview bar, lesson, activities, sheet, home (first layer), course page, rail, summary, account, check page, container queries, then a second layer "Employee pages" from line 1575 (app bar, home, library volumes, course head), practice, scenario |
| `static/studio/scenes.css` | 15192 | 462 | `learner/base.html` when `SCENES` | lesson bar, situation, decision, order line, moves, reveal |
| `static/studio/channels.css` | 4644 | 191 | `learner/base.html` when `experience` | channel map |
| `static/studio/experience.css` | 8648 | 409 | `learner/base.html` when `experience` | decisions path, explorer, rule card, rewrite |
| `static/studio/journey.css` | 3141 | 152 | `learn/journey.html` | milestones timeline |
| `static/studio/welcome.css` | 6680 | 287 | `welcome.html` | welcome bar, hero, arch, steps, shelf |
| `static/css/academy.css` | 44656 | 643 | `base.html:11`, so `manage/base_manage.html` and `simple_base.html` | its own token set, shell and sidebar, `.btn`, forms, tables, badges, `.alert`, empty, campaign bar (dead), email preview (dead), retired portal, quiz, certificates, reports, lockup copy, Communication Center (mostly dead), training and assign |
| `static/css/admin-plain.css` | 139 | 2 | `templates/admin/base_site.html:3` | Django admin breadcrumbs spacing |

### 4.2 Stylesheet stacks per page (Confirmed)

| Stack | Sheets in order | Pages |
|---|---|---|
| S-sign | tokens, arts, studio | `accounts/*`, `registration/*`, `403.html`, `404.html`, `learn/no_record.html` |
| S-welcome | tokens, arts, studio, welcome | `welcome.html` |
| S-console | tokens, arts, studio, console | `courses/index.html`, `courses.html`, `individual.html` |
| S-editor | tokens, arts, studio, workshop, console, authoring | `courses/editor.html` |
| S-employee | tokens, arts, learner (no studio.css) | `learn/home.html`, `account.html`, `check.html`; plus journey for `learn/journey.html` |
| S-learner | tokens, arts, learner, scenes, then channels and experience when needed | `learner/cover.html`, `lesson.html`, `learn/summary.html`, Studio preview |
| S-manage | academy | all management and retired portal pages |
| 500 | tokens, studio (hard-coded paths) | `500.html` |

### 4.3 Duplicated components (Confirmed by searching selectors across files)

| Component | Definitions | Notes |
|---|---|---|
| Button | `.button`, `.button--line`, `.button--big`, `.plain` in `tokens.css:194-269`; `.btn`, `.btn--primary`, `--secondary`, `--ghost`, `--danger`, `--sm`, `--lg`, `--block`, `.link-button` in `academy.css` | two systems; contextual `.button` overrides in `learner.css` (12 places), `studio.css`, `workshop.css`, `scenes.css` |
| Field and input | `.field`, `.input` in `tokens.css:272-317`; `.field`, `.field--invalid`, `.field__help`, `.field__error`, `.choices` in `academy.css` (rendered by `includes/field.html`, 16 includes in management templates); extra `.field` and `.input` rules in `studio.css`, `workshop.css`, `learner.css` | two systems; Django widgets on management pages carry no `.input` class |
| Header | `.signin__top` (sign-in frame), `.welcome-bar`, `.console` (`courses/console/bar.html`), `.frame` (editor), `.app-bar` (written five times: `learn/bar.html`, `learn/home.html`, `learn/journey.html`, `accounts/account.html`, `courses/check.html`), `.preview-bar`, `.sidebar` plus `.topbar` (management), `.simple__bar` (retired) | eight header patterns |
| Language switch | `.lang`, `.lang__now`, `.lang__go` copied word for word in `academy.css:629-634`, `learner.css:1424-1429`, `studio.css:1493-1498`; adjusted again in `console.css:349` and `learner.css:1662`; `.lang-switch` in `academy.css:263-266` is dead | one template (`courses/language.html`), three copies of its CSS |
| Lockup | `tokens.css:512-549`; `academy.css:443-447` copies it with literal hex values; adjustments in `learner.css`, `console.css` | the names are hard-coded in `includes/lockup.html` and `console/bar.html` |
| Notices | `.banner`, `.banner--calm`, `.toast` (`studio.css:4-49`); `.said` (`studio.css:1102`); `.wrong` (`tokens.css:319`); `.account__said` (`learner.css:1130`); `.alert--*` and `.banner-test` (`academy.css:224-232`); `.notice` (lesson block, `learner.css:252`) | no shared status component |
| Tag and chip | `.tag` in `console.css:238-259` and `academy.css:324`; `.chip` in `academy.css:558-562` and `workshop.css:1222-1227` | same name, different look |
| Pagination | `.pages` (`courses/courses.html`) and `.pagination` (`includes/pagination.html`, `academy.css`) | two patterns |
| Empty state | `.blank`, `.empty` (two meanings), `.journey-empty` | see 3.2 |
| Cards for a course | `.shelf__row` (Studio), `.focus`, `.shelf` rows, `.volume`, `.gallery` (employee), `.welcome-shelf` (welcome), `.worth`, `.wall` (management) | seven course card variants |
| Same class, different component | `.journey` (editor step rail in `workshop.css`/`authoring.css` vs learner timeline in `journey.css`); `.shelf` (`console.css` vs `learner.css`); `.check` (checkbox label in `tokens.css` vs certificate check block in `learner.css`); `.welcome` (`academy.css` vs `welcome.css`) | loaded on different pages, so no clash today, but a hazard for one system |
| Two layers in one file | `learner.css` defines `.home-title` at `:634` and `:1677`, `.focus` at `:650-713` and `:1694-1730`, `.home` at `:718-761` and `:1671`, `:1837` | later layer overrides the earlier one |

### 4.4 Conflicting tokens (Confirmed)

| Concern | tokens.css | academy.css | Other |
|---|---|---|---|
| Names | `--ink`, `--navy`, `--line`, `--wash`, `--attention`, `--s1..--s8` (px), `--text-*`, `--font` | `--c-ink`, `--c-brand`, `--c-line`, `--c-danger`, `--s-1..--s-8` (rem), `--fs-*`, `--font-sans` | `academy.css` and the copied `.lang` rules use `var(--line, #cbd6e0)` and `var(--navy, #0d4170)`, but `tokens.css` is not loaded on those pages, so only the fallbacks apply |
| Type scale | `--text-xs` 0.8125rem; body line height 1.5; headings weight 600 | `--fs-xs` 0.875rem; body 1.65 (1.8 in Arabic); h1 800, h2 700 | |
| Semantic colour | navy is action and done, red is attention | `--c-success` and `--c-info` are navy, `--c-warning` is grey | no green or amber anywhere |
| Shadow | `--float` | `--shadow` | same value |
| Header height | none | none | `--frame` is set in `workshop.css:3` (73px), `:939` (125px), `:1048` (98px) and overridden in `authoring.css:14` (65px) and `:425` (0px) |
| Fonts | Rubik only | Rubik first, longer fallback list | `static/fonts/` (IBM Plex, Markazi, Newsreader) are not used by Django pages; they serve `scripts/build_web.py` (the Pause frontend) |

`tokens.css` is the declared single source for new pages (`tokens.css:1-2`) and feeds the generated `docs/design-rationale/index.html` (`scripts/build_design_rationale.py`, checked by `tests/test_courses.py:456-460`). `academy.css` is not built from it.

### 4.5 Dead selectors (Confirmed: the class name appears in no template, Python file or script, and no dynamic pattern builds it)

| File | Classes |
|---|---|
| `academy.css` | `auth-card`, `btn--block`, `lang-switch`, `note-line`, `plainlist`, `plainlist__main`, `preview-tabs`, `wordmark__name`, `wordmark__product`, `.bar .is-delivered`, `.is-failed`, `.is-queued`, `.is-sent` (campaign bar, `:245-253`); `preview-frame` is referenced only by dead `academy.js` code |
| `studio.css` | `masthead`, `masthead__links`, `ledger`, `ledger__art`, `ledger__changed`, `ledger__next`, `ledger__state`, `ledger__status`, `list__head`, `list--first`, `first-art`, `choices-row`, `outline__details` (the old library section from `:1173`) |
| `learner.css` | `brandline`, `cover__art`, `cover__text`, `cover__about`, `cover__goal`, `cover__go` (the course page now uses `course-head__*`; only `cover__note` is still used) |
| `workshop.css` | `idea__later`, `journey__bar`, `journey__note`, `stage__count` |
| Not dead though unmatched | `breadcrumbs` (Django admin markup), `ProseMirror-separator` (vendor), `art--*`, `channels--*`, `decisions__line--*`, `experience-editor__state--*`, `device--*`, `notes--*`, `split__*` (built dynamically) |

The facet rules in `workshop.css` (the review rows) lost their main caller: `reviewChecks()` is never called (Section 5.2), but `refreshFacets` still runs, so check the facet classes one by one before deleting.

---

## 5. Scripts

### 5.1 Inventory (Confirmed)

| Module | Lines | Loaded by | Role |
|---|---|---|---|
| `static/studio/js/pages.js` | 48 | `courses/base.html:12`, `learner/base.html:14` | less motion flag, arrival once per visit, cross-document view transitions, page turn |
| `static/studio/js/signin.js` | 86 | `accounts/frame.html:2` | show password, password rules ticked while typing |
| `static/studio/js/account.js` | 15 | `accounts/account.html:3` | less motion toggle with a live artwork |
| `static/studio/js/main.js` | 1042 | `courses/editor.html:9` | the editor: routing, the five steps, toasts, banners, share |
| `static/studio/js/store.js` | 366 | imported by main and others | draft in memory and localStorage, ordered requests, conflicts, saved time |
| `static/studio/js/dom.js` | 229 | imported | element helpers, copy `t()`, plurals, `listJoin`, menus, sortable |
| `static/studio/js/journey.js` | 115 | imported | five step rail and progress rule |
| `static/studio/js/outline.js` | 261 | imported | outline as board and rail |
| `static/studio/js/blocks.js` | 317 | imported | block editors per kind |
| `static/studio/js/richtext.js` | 277 | imported | ProseMirror surface with the server allowlist |
| `static/studio/vendor/prosemirror.js` | 219866 bytes | imported by richtext | vendor |
| `static/studio/js/designer.js` | 209 | imported | experience designer |
| `static/studio/js/preview.js` | 79 | imported | live preview panel |
| `static/studio/js/finder.js` | 57 | imported | Ctrl K dialog |
| `static/studio/js/plan.js` | 27 | imported | pasted list to modules and lessons |
| `static/studio/js/artwork.js` | 33 | imported | paint an artwork between two true values |
| `static/studio/js/motion.js` | 41 | imported | the three speeds and two curves, `calm()` |
| `static/studio/js/learner.js` | 337 | `learner/base.html:15` | activities, server marking, painted cue, status line, preview width |
| `static/studio/js/practice.js` | 125 | imported by learner.js | steps practice |
| `static/studio/js/scenario.js` | 93 | imported by learner.js | branching scenario player |
| `static/studio/js/scenes.js` | 32 | `learner/base.html:16` when `SCENES` | answer motion sequence |
| `static/studio/js/experience.js` | 14 | `learner/base.html:19` when `experience` | loads only the part modules the lesson uses |
| `static/studio/js/decisions.js`, `explorer.js`, `channels.js`, `card.js`, `rewrite.js` | 118, 57, 250, 49, 47 | dynamic imports from experience.js | experience parts |
| `static/js/academy.js` | 92 | `base.html:12` | menu toggle, submit lock, confirm, table scroll; plus dead handlers |
| `static/js/assign.js` | 203 | `courses/training/assign.html:59` (Hidden) | audience builder for assigning |
| `static/js/admin-plain.js` | 48 | `templates/admin/base_site.html:4` | strips symbols from Django admin text |

### 5.2 Dead code (Confirmed)

| Where | What |
|---|---|
| `static/js/academy.js:31-71` | the campaign audience selector (`[name=audience]`), the launch schedule (`[name=when]`, `[data-schedule]`) and the email preview tabs (`[data-preview]`, `[data-mobile-toggle]`); no template renders these hooks |
| `static/studio/js/main.js:424` | `readingMinutes()` is defined and never called |
| `static/studio/js/main.js:758`, `:800-821` | `check()` and `reviewChecks()` (the six facet rows) are defined and never called |
| `static/studio/js/main.js:914-915` | `const asks = null` left over |
| `templates/emails/sign_in.html` and `.txt`, `awareness_code.html` and `.txt`, `awareness_certificate.html` and `.txt` | not referenced by any Python file |
| `templates/includes/field.html` `data-audience` | no caller passes `audience` |

No JS module under `static/studio/js/` is dead: every one is loaded by a template or imported (including the five dynamic imports in `experience.js:6-7`).

---

## 6. Experimental and legacy layers

| Layer | Live? | What depends on it | Data it holds | Removing it from the active product touches business data? |
|---|---|---|---|---|
| `apps/learning` and `templates/learning` (retired portal) | No, Retired (`middleware.py:87`, `views.py:30-32`) | `core.views.home` when the switch is on; `roles.py:48-56` lists its permissions, so `sync_roles` fails if the app is uninstalled; tests `test_learning.py`, `test_quiz.py`, `test_programs.py`, `test_reports_and_reminders.py` | `Program`, `Module`, `Lesson`, `LessonProgress`, `QuizQuestion`, `QuizAttempt`, `AttemptAllowance` (`apps/learning/models.py`) | Hiding the screens: no. Uninstalling the app or dropping tables: yes (historical progress and quiz attempts) |
| `apps/certificates` (legacy certificates) | No, Retired | roles; `test_certificates.py` | `Certificate`, `CertificateEvent` | same as above (issued certificates of the old portal) |
| `apps/awareness` (Pause) | API Closed at the edge; admin pages Hidden and Retired | `apps/courses/certificates.py:30` imports `CROCKFORD` from `awareness.models`; `apps/outbox/models.py:54-55` has foreign keys to `EmailCode` and `AwarenessCertificate`; `apps/outbox/render.py:68-114`, `tasks.py:41-51`; roles; `scripts/build_web.py`; `test_awareness_*` | `Experience`, `Participation`, `AssessmentAttempt`, `EmailCode`, `ParticipantSession`, `AwarenessCertificate`, `CertificateEvent` | Hiding: no. Uninstalling: yes, and it breaks the outbox model and the course certificate number alphabet |
| `apps/people` management screens | Hidden | the roster is live business data used by registration, assignment, presence and portraits | `Employee`, `Department`, `Branch`, `EmployeeGroup`, `JobRole`, `ImportBatch`, `Portrait` | The screens are the only UI for the roster besides the Django admin, which is Closed at the edge. **Assumption:** the owner manages people through the local admin or commands. |
| `manage/` dashboard, audit, email log and provider | Hidden | none in the live UI | `AuditLog`, `OutboundEmail`, `DeliveryEvent`, `ProviderVerification` | no |
| Course results and training pages | Hidden | the Studio courses page posts to `assignments:library` (`templates/courses/courses.html:43`) | reads enrolments and certificates | no, but they are the only UI for revoke, reissue and grant attempt (F3) |
| `apps/outbox` awareness email kinds | Only for the retired product | `templates/emails/outbox/message.html` | outbox rows | no |
| Scenes (`scenes.css`, `scenes.js`) | Yes (`ACADEMY_SCENES` on) | `tests/test_scenes.py`, `e2e/test_motion.py` | none | no |
| Painted cues | Yes; cues exist in every live course source (for example 25 in `security_awareness_v2.py`) | `learner.js:108-135`, `learning._hold_back`, publish checks, `test_painted_cue.py` | the `cue` field inside question data and published snapshots | Removing the display: no data change, but it removes authored feedback the owner wrote |
| Practice (steps) | Yes for steps with 3 or more items | `practice.js`, `steps.html`, `test_practice.py`, `e2e/test_motion.py` | only an opt-out flag `practice: false` in steps data | no |
| Scenario block | Available in the editor and player; no course source uses it | `scenario.js`, `scenario.html`, `blocks.py`, `language.py`, `test_scenario.py`, `e2e/test_motion.py` | block data if an author adds one | Removing the kind would make any existing scenario block unrenderable. **Assumption:** the live database has none, matching the sources |
| Welcome arch | Yes | `welcome.html`, `welcome.css`, `test_scenes.py:73-78` | none | no |
| Portraits | Code is live; shows only approved portraits | `core.views.welcome`, `learn_views.home`, `people.views.portrait`, `manage.py prepare_portraits`, `test_portraits.py` | `Portrait` rows with the original photograph (binary), derived images, consent note, approval | Hiding: no. Deleting rows: yes, personal data and consent records |
| Presence counts | Yes, only when 5 or more on both sides (`learning.py:183-209`) | `learn/home.html` | none (computed) | no |
| Designed experiences (`LessonExperience`, migrations `0014`-`0018`) | Yes: rows created by data migrations for Security Awareness and Marketing Basics (`0015`, `0017`, `0018`) and editable in the designer | `experiences.py`, `services.op_experience_*` (`services.py:819-872`), `designer.js`, the five part modules, `test_experiences.py`, `test_card_and_draft.py`, e2e `test_experience.py`, `test_channels.py`, `test_card_and_draft.py` | `lesson_id`, `config` (published parts), `draft`, publish metadata; not versioned with the course | Hiding: no learner data changes (presentation only, `models.py` `LessonExperience` docstring). Deleting rows loses owner-approved configuration. Migration files must stay. |
| Journey page | Yes | `learn/who.html` link, `journey.css`, `test_journey_and_presence.py` | none (computed from enrolments) | no |
| Static frontends `site/` and `web/` | Separate products, not served by Django | `scripts/build_site.py`, `scripts/build_web.py`, `tests/test_static_site.py`, Pause e2e suites | none in Django | no |

---

## 7. Internationalisation

### 7.1 Where visible text lives (Confirmed)

| Store | Used by | Notes |
|---|---|---|
| `apps/courses/strings.py` (`AR` at `:7`, `EN` at `:701`), merged with `strings_more.py` (`:1384-1387`) and `strings_console.py` (`:1389-1392`) | every new page: Studio, learner, sign-in frame (`{% studio_strings %}`, `apps/courses/templatetags/studio.py:10-13`), JSON errors, editor config (`views.py:207`) | same keys in both languages enforced by `tests/test_courses.py:442-446`; plural lists through `count()` (`strings.py:1377`); keys starting `l_` follow the course language (`strings.py:3-4`) |
| `locale/ar` and `locale/en` `django.po` (5957 and 2621 lines) | `{% translate %}` in management, retired portal, Django admin, roles and model labels | about 627 translate tags, almost all in legacy templates (`templates/learning` 212, `people` 129, `awareness` 98, `certificates` 75); `templates/accounts` uses none and `templates/courses` one (`results/person.html:7`) |
| `locale/*/djangojs.po` | Django admin scripts | not used by app pages |
| `apps/courses/mail.py:37-240` | Academy emails | separate copy set |
| `apps/outbox/copy.py` | awareness emails | legacy |
| `apps/courses/certificates.py:42-48` (`TEXT`) | certificate PDF labels | separate copy set |
| Hard-coded in templates | `includes/lockup.html` (both academy names), `courses/language.html` and `account.html` (language names), the whole of `500.html` | outside both stores |

### 7.2 How the language is chosen (Confirmed)

1. `LocaleMiddleware` reads the cookie `academy_language`, then the browser, default `ar` (`config/settings.py:273-279`).
2. `UserLanguageMiddleware` uses the account preference when there is no cookie (`apps/core/middleware.py:49-62`).
3. `set_language` sets the cookie, the account preference and the employee record (`apps/core/views.py:41-68`); `account` view posts to it (`apps/accounts/views.py:84-91`).
4. A course has its own reading language per enrolment (`Enrollment.language`, `learn:read_in`, `learning.reading`). Learner pages put the interface language on `<html>` and the course language on `.learner` (`templates/courses/learner/base.html:2`, `:33`), so one screen can mix directions by design.
5. `TEXT_DIR` comes from `apps/core/context_processors.py:11`.

### 7.3 RTL handling (Confirmed)

Logical properties dominate: physical left or right appears 5 times in all CSS (`academy.css` 1, `learner.css` 1, `studio.css` 3, including `studio.css:1504-1505` for the password reveal). Direction-specific rules exist in `tokens.css`, `learner.css`, `scenes.css`, `studio.css`, `workshop.css`, `academy.css`. The motion direction uses `--toward` flipped under `[dir="rtl"]` (`tokens.css:383-388`).

Places where English or Arabic is a mechanical mirror rather than a composed layout:

| Place | What happens |
|---|---|
| `tokens.css:373-375`, `academy.css:467`, `workshop.css:1196-1197` | every course artwork and cover picker image is flipped with `scaleX(-1)` in Arabic |
| `academy.css:511` | the results split bar is flipped |
| `apps/courses/certificates.py:197` | the certificate artwork is drawn mirrored for Arabic |
| `tokens.css:453-462` | the logo arrival sweep simply reverses direction |
| all layouts | the same grid mirrored by logical properties; the only per-language typographic change is `--leading-read` (`tokens.css:77-80`) |

### 7.4 Defects found (Confirmed)

| Where | Defect |
|---|---|
| `static/studio/js/main.js:593` | share details are joined with the Arabic `" و"` in every interface language (the helper `listJoin()` in `dom.js:12` exists) |
| `static/studio/js/main.js:620` | same for the list of people whose language differs |
| `static/studio/js/main.js:593` | `a.due_on` is printed as an ISO date with hyphens, against the no-symbol rule |
| `templates/base.html:7` | the msgid is `at EVE'S ARTS Academy` (apostrophe); both catalogues translate it, so no visible effect, but the source string breaks the brand rule |
| `templates/500.html` | text and static paths are hard-coded; a renamed stylesheet must be changed here by hand |
| `apps/courses/strings_console.py:1` and `static/studio/authoring.css:1-2`, `:26` | comments still describe "eight stages"; the product has five steps |

---

## 8. Tests a redesign will break

### 8.1 Unit tests that pin markup, class names, files or generated output (Confirmed)

| File | What it pins |
|---|---|
| `tests/test_scenes.py` | `scenes.css` and `scenes.js` loaded only with the switch (`:28-37`); exact progress attribute in SVG (`:40-43`); reduced motion blocks in `scenes.css`, `journey.css`, `welcome.css` (`:46-56`); no `view-transition-name` in `scenes.css`; markup `class="lesson-bar"`, `course-line`, `track`, `is-here`, `<div class="lesson-title">` (`:65-70`); `welcome-arch__tile` and a literal rule in `welcome.css` (`:73-78`); keyframes only use transform, opacity, clip-path and at least 9 exist (`:81-86`) |
| `tests/test_experience_redesign.py` | `data-rule` values and `data-miss` on the password field (`:58-67`); `signin.js` contents (`:59`); one `data-art-of` per course on home (`:129`); `class="art-ghost"` in cover SVG (`:137-138`); strings absent from `tokens.css`, `learner.css`, `studio.css` and every studio sheet (`:142-153`) |
| `tests/test_practice.py` | `class="practice"`, `hidden`, `data-some`, `<ol class="steps">` from `courses/learner/steps.html` (`:32-36`) |
| `tests/test_painted_cue.py` | `data-cue`, `class="activity__situation"` (`:137-138`); a literal line of `learner.js` (`:147`, `:228`) |
| `tests/test_journey_and_presence.py` | `<html lang dir>` (`:233`), `<h2>{month}</h2>` (`:240`), `lang="en"><a href=` (`:241`), `class="presence"` (`:354`), and English copy |
| `tests/test_scenario.py` | `data-to` attributes (`:82`) |
| `tests/test_experiences.py` | `experience.js` and `data-block` in the lesson page (`:217`) |
| `tests/test_course_learning.py` | `data-state="{` absent (`:360`) and summary copy (`:309`, `:326`) |
| `tests/test_courses.py` | `<span>` structure of options (`:314`); `docs/design-rationale/index.html` equals the build from `tokens.css` (`:456-460`) |
| `tests/test_course_refinement.py` | cover SVG files equal `covers.svg` output (`:44-47`, rerun `scripts/build_covers.py`); email asset paths under `static/studio/brand/email/` (`:151`, `:321-325`) |
| `tests/test_access_and_i18n.py` | `<html lang dir>` on legacy and management pages (`:65-82`) |
| `tests/test_portraits.py` | portrait `<img src="/portraits/` count and copy (`:159`, `:317`) |
| `tests/test_home_redirect.py`, `tests/test_authoring_center.py`, `tests/test_legacy_portal.py` | which routes redirect where, and that the console shows `studio:courses` and not `manage:dashboard` |
| `tests/test_visual_rules.py` | no ornament signs in any template text; no dotted, dashed, radial gradients, list bullets or symbol `content` in any studio sheet or `academy.css` |
| `tests/test_visible_english.py` | no apostrophe in any English string |

Legacy layer tests that break only if the legacy templates or apps are removed: `test_learning.py` (16 tests), `test_quiz.py` (13), `test_programs.py` (9), `test_certificates.py` (14), `test_awareness_admin.py` (15), `test_awareness_api.py` (51), `test_awareness_content.py` (15), `test_reports_and_reminders.py` (8), `test_legacy_portal.py` (6), `test_import.py` (1). The unit suite has 625 tests in all.

### 8.2 Playwright suites (Confirmed: selector counts from `locator`, `query_selector`, `wait_for_selector`)

| Suite | Tests | Selectors it relies on most |
|---|---|---|
| `e2e/test_studio.py` | 8 | `.rich__text`, `#journey`, `.block`, `.button`, `[aria-current]`, `[data-step]`, `.title-input`, `.lesson`, `#canvas`, `#save`, `#onward`, `#live`, `.start__go`, `.start__box`, `.resume__list`, `.begin__go`, `.is-missing` |
| `e2e/test_learner.py` | 5 | `.button`, `[data-activity]`, `.result`, `.onward`, `.share__row`, `.focus`, `.course-head__go`, `.cue`, `#id_password`, `.people__faces`, `.welcome-arch__tile--person` |
| `e2e/test_refinement.py` | 6 | `[data-activity]`, `.block`, `.rich__text`, `#live`, `.outline__search`, `.covers__item`, `.award`, `#look`, `.slash__item`, `.shelf__art`, `.rail`, `.poster__sheet` |
| `e2e/test_five_steps.py` | 2 | `#journey`, `[data-step]`, `.title-input`, `.todo`, `.resume__row`, `#outline`, `#canvas`, `.versions`, `.sealed`, `.purpose`, `#review-see` |
| `e2e/test_experience.py` | 3 | `.experience-part`, `.explorer__item`, `.decisions__node`, `.experience-editor__state`, `.decisions__summary`, `.writing__one` |
| `e2e/test_channels.py` | 2 | `.channels`, `.channels__caption`, `.channels--compare`, `.channels--rule` |
| `e2e/test_card_and_draft.py` | 2 | `.rule-card`, `.rule-card__rule`, `.rewrite`, `.experience-editor__add` |
| `e2e/test_motion.py` | 5 | `.practice__piece`, `.scenario__option`, `.scenario__step`, `[data-mark]`, `[data-now]`, `.activity__situation` |
| `e2e/test_compatibility.py` | 5 | `[data-activity]`, `.result`, `.contents`, `.onward__next`, `.course-head__go`, `#new-title` |
| `e2e/test_acceptance_flow.py`, `e2e/test_accessibility.py` | 18 | the retired Pause frontend and management pages; skipped unless `E2E_PAUSE=1` (`e2e/conftest.py:13-15`) |

Most affected by a redesign, in order: `e2e/test_studio.py`, `e2e/test_experience.py`, `e2e/test_learner.py`, `e2e/test_motion.py`, `e2e/test_refinement.py`, `tests/test_scenes.py`, `tests/test_experience_redesign.py`, and the two generator checks in `tests/test_courses.py:456` and `tests/test_course_refinement.py:44`.

---

## 9. Business rules the redesign must not break

| Rule | Enforced at (Confirmed) | Screens that show it |
|---|---|---|
| Published versions never change | `CourseVersion` unique `(course, number)` (`apps/courses/models.py:168-169`); `publish` builds a frozen snapshot and digest and refuses no changes (`services.py:973-996`); learner views read only snapshots (`learn_views.py:1`); `build.py` refuses to replace a published course (`docs/academy/programs/build.py:218-236`) | editor publish step, versions, preview by version |
| Publishing needs permission and a clean draft | `publish_course` check (`services.py:976-977`); revision check (`:978-979`); `review()` issues including sources and the six confirmed checks (`:77-123`, `:176-193`) | editor steps 4 and 5; content editors see "ready but no permission" |
| Experiences publish only with `publish_course` | `op_experience_publish` (`services.py:828-848`) | experience designer |
| Who may edit which course | `editable_courses` (`services.py:41-46`): own courses, or all with `manage_all_courses` | Studio lists, editor, preview, assets |
| Assigning is separate from authoring | `may_manage` requires `assign_course` (`learning.py:599-613`); share actions go through it (`sharing.py`) | publish step availability; individual training |
| Answers stay on the server | `blocks.public_data` strips right answers and feedback (`blocks.py:244-252`); marking in `learning.respond` (`learning.py:482-516`); rate limit (`learn_views.py:26`, `:404`) | lesson player, preview |
| Completion, score and pass mark | `Standing` (`learning.py:137-178`): complete when every lesson is opened and required activities done; score rounded down; pass compared without rounding; dates set once (`_settle`, `:329-349`) | course page, lesson status, summary, home |
| Retakes | one retake per missed single-attempt question, only within one question of the mark, 3 days after (`learning.py:227-310`); explanation held back meanwhile (`:313-326`); granted attempts replace the retake (`grant_attempt`, `:616-627`) | lesson feedback, summary |
| Moving learners to a new version | only unfinished enrolments; completed results never touched (`learning.py:629-649`) | publish step "move" with confirm |
| Certificate issue | one valid certificate per enrolment (`models.py:366`); issued once on pass, name and title copied (`certificates.py:81-96`); number has 60 random bits (`:53-55`) | summary, home, account |
| Certificate email | queued once with idempotency key `course-passed:<number>` (`learning.py:360-368`); reissue sends again (`results_views.py:122-124`) | email `course_passed` |
| Certificate verification | public, no sign-in, shows only name, course, dates and status (`check_views.py:1-2`, `:39-52`); tidy number redirect; 60 per 10 minutes; QR and link in the PDF (`certificates.py:73-75`, `:248-253`) | `/check/`, PDF |
| Revoke and reissue | reason required; reissue revokes and links the new one (`certificates.py:99-126`) | Hidden results person page only (F3) |
| The single Administrator | `User.save` refuses a second superuser (`apps/accounts/models.py:52-61`); separate backends by page (`backends.py:16-44`); recovery codes and links (`administrator.py`); password reset by code is refused for the Administrator and management roles (`recovery.py:55-56`) | Administrator pages |
| Registration and codes | anyone may register; no roster or domain check; same answer for every address (`registration.py:3-8`, `views.py:109-133`); 6 digits, HMAC stored, 30 minutes, 3 newest valid, 5 wrong tries cancel (`codes.py`); per address and per IP limits (`registration.py:38-42`); unconfirmed accounts are led to the code page (`views.py:169-176`); passwords 8 or more with upper, lower, digit (`passwords.py:15-46`) | sign up, code page, sign in |
| Privacy of counts and portraits | presence only from 5 on both sides (`learning.py:183-209`); welcome count only from 10 (`core/views.py:164-168`); portraits only approved and within consent (`portraits.py:219-231`) | home, welcome |
| No punctuation in visible text | `tests/test_visual_rules.py`, `tests/test_visible_english.py`, `experiences.VISIBLE_SIGNS` (`experiences.py:32`, `:46-53`), `docs/academy/programs/lint.py` | everywhere |
| Content security policy | no inline styles or scripts (`apps/core/middleware.py:6-10`); only the share preview allows inline styles (`views.py:513-517`) | every page; a redesign cannot use `style` attributes |

---

## 10. Assumptions and open questions

| # | Assumption or question | Why it matters |
|---|---|---|
| A1 | Live switches equal the defaults (`.env.academy` not readable). | Decides which 30 screens are live. |
| A2 | No live course uses the scenario block (none of the sources do). | Decides whether the scenario player must be redesigned now. |
| A3 | The roster, revoke, reissue and grant attempt are handled outside the live UI today (local Django admin or commands), because their pages are Hidden and the admin is Closed at the edge. | The redesign must either bring these into the Creation Center or keep a route to them. |
| A4 | The reporting viewer role has no usable page in production (Section 1.2). | Either drop the role from the active product or give it a results view. |
| A5 | The welcome page library and portraits depend on live data the audit could not see. | Empty and full states both need designs. |
