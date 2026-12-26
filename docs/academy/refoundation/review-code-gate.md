# Code gate review: refoundation/creative against 3aa77e8

Independent review before a production release. Scope: `git diff 3aa77e8 -- apps config templates static scripts tests e2e .github`,
read on the working tree (commits 998fbfc and ac83858 plus the uncommitted changes, including the staged deletion of
`static/studio/learner.css`). Reviewed 2026-12-26 about 03:30 to 03:50. The working tree changed while I read it
(`docs/academy/programs/*_v3.py` became modified), so this report is a snapshot of that time.

## What I ran

| Check | Result |
|---|---|
| Unit suite, `pytest` with the dev environment, scratch SQLite | 1 failure (H1), every other test passes |
| The changed unit tests alone (`test_reveal`, `test_experiences`, `test_motion_rules`, `test_experience_redesign`) | pass |
| Every template compiled with `get_template` | 0 failures |
| Every `{% static %}`, literal `/static/`, JS relative import and CSS `url()` resolved against `static/` (scratch script, no collectstatic) | all found, no outside URL |
| `makemigrations --check --dry-run` | No changes detected |
| `lint.py` on the four v3 programs that CI now lints | exit 0 for all four |
| `mark_shape` and `mark_reveals` called directly on 12 edge-case lessons | behave as intended (table at the end) |

The browser suites in `e2e/` were not run. They need a server and a browser, and the PC limit allows one stack at a time.

## Findings

### H1 (high): the unit suite fails, so CI goes red

Evidence: `tests/test_courses.py::test_the_design_rationale_matches_the_real_tokens` fails at line 460. The generated page
`docs/design-rationale/index.html` (last built in 998fbfc) no longer matches `static/studio/tokens.css`. The uncommitted
change renamed `--sheet` to `--surface` at `tokens.css:60` and added tokens. The page still holds `--sheet:#ffffff`
where `build()` now gives `--surface:#ffffff`. The CI step `Tests` runs this file, so the release gate fails.

Fix: run `python scripts/build_design_rationale.py`, include the rebuilt `docs/design-rationale/index.html` in the same
commit as the `tokens.css` change, and rerun `pytest`.

### M1 (medium): a retired experience part is erased the next time the author saves or publishes that lesson

Evidence: `apps/courses/experiences.py:28-32` drops `decisions`, `explorer` and `rule` from `TYPES`. The comment there and
the test name `tests/test_experiences.py:227` say their stored parts stay untouched. They do while nobody edits:

- `studio_state` sends the designer `parts_of(row.draft)`, which filters the retired types out (`experiences.py:235-236`),
  so the designer never holds them.
- `op_experience_save` overwrites the whole draft with `_clean_parts(...)` (`services.py:822`), and `_clean_parts` drops
  every kind not in `TYPES` (`services.py:797`).
- `op_experience_publish` writes `row.config = {"parts": parts}` from the filtered `parts_of(row.draft)` (`services.py:838`, `:842`).

So when an author changes any kept part on a lesson that also had a path or explorer, both are gone from the draft, and
after publishing they are gone from `config` too. The audit record keeps only the type names. The test at
`tests/test_experiences.py:227` only opens a page and never saves, so it does not catch this.

Fix: in `op_experience_save`, append the stored retired parts unchanged:
`kept = [p for p in (row.draft or {}).get("parts", []) if isinstance(p, dict) and p.get("type") in experiences.RETIRED]`,
then `row.draft = {"parts": _clean_parts(...) + kept}`. In `op_experience_publish`, append the retired parts of the
current `row.config` the same way. `parts_of` already filters before slicing, so `MAX_PARTS` still holds for what is shown.
Extend the test so it saves a kept part and publishes, then asserts that the retired parts are still in `draft` and `config`.

### M2 (medium): the summary ring always draws full, whatever the score

Evidence: `templates/courses/learn/summary.html:11` passes the score through the presentation attribute
`stroke-dashoffset="{{ score|ring_gap }}"`. But `static/studio/learn.css:2071` sets `stroke-dashoffset: 0` on
`.ring-result .ring-result__done`. Any stylesheet rule beats an SVG presentation attribute, so the gap is never drawn.
A learner who passed with 80 sees a closed ring with 80 inside it. The keyframe at `learn.css:2078` then animates to 0.
The `ring_gap` filter (`apps/courses/templatetags/studio.py:39`) has no effect.

Fix: delete `stroke-dashoffset: 0;` at `learn.css:2071`. The attribute then supplies the value, and the `from` keyframe
still animates up to it. This needs no style attribute, so CSP is unaffected. If the intent was a ring that always
closes, remove the attribute and `ring_gap` instead. Either way, add a unit test that renders the summary with a score
of 70 and checks the gap.

### M3 (medium): screen readers hear the sentences of a reveal run together

Evidence: `static/studio/js/learner.js:186` builds the announcement from `el.textContent`. Course HTML joins its paragraphs
with no whitespace (`docs/academy/programs/build.py` `_rich` uses `"".join(...)` to produce `<p>A</p><p>B</p>`), and the
copy has no punctuation by rule. So `textContent` gives `AB`: the last word of one sentence and the first word of the
next become one token. For a notice, its label (`notice.html` `h2.notice__label`) also runs into the first word.

Fix: announce block by block, for example
`[...el.querySelectorAll("h2, h3, p, li")].map((n) => n.textContent.trim()).filter(Boolean).join("\n")`, with
`el.textContent.trim()` as the fallback when there are none. `el.innerText` also works, since the element is shown
by that point.

### M4 (medium): the new "focus is never hidden" check in `scan` almost never fails

Evidence: `e2e/test_studio.py:151`, `FOCUS_HIDDEN` treats the focused element as visible when
`on.closest('label') === e.closest('label')`. When neither element is inside a label, both sides are `null`, the
comparison is true, and the check passes. A link covered by the sticky lesson bar passes this way. The WCAG 2.4.11
coverage the comment claims holds only for controls inside labels.

Fix: `(e.closest('label') && on.closest('label') === e.closest('label'))`. Then confirm the suites still pass, or fix
what the corrected check finds.

### L1 (low): the account page sends anyone without an employee record to a dead end

Evidence: `templates/accounts/account.html:5` now includes `courses/learn/bar.html`. In that bar the lockup and "My courses"
links go to `learn:home`. The old account bar linked to `/`, which routes by role (`apps/core/views.py` `home`). An
administrator or author with no employee record who opens `/account/` (linked from `templates/manage/base_manage.html:54`)
and follows the bar gets `no_record.html` with a 403, which offers only a sign out. `learning` is also missing from the
account context, so the journey link disappears there even for employees.

Fix: in the bar, link the lockup to `{% url 'home' %}`. Pass `learning=bool(employee)` from `apps/accounts/views.py:93`,
and show "My courses" only when it is true.

### L2 (low): accessibility details in the new markup

- `templates/courses/learn/bar.html:1` and `:3`: the banner and the nav have the same label (`frame.academy`). Give the nav
  its own label, for example `frame.my_courses`.
- `templates/courses/learner/lesson.html:34`: the link name of the "next" control says "Next" twice (`onward__label`
  and the button span). Mark one of them `aria-hidden="true"`.
- `static/studio/learn.css:1675`: the new rule `.scenario__text:focus { outline: 0 }` is on a programmatic focus target
  (`tabIndex = -1` in `scenario.js:46`). That is acceptable, but a soft marker such as a navy start border keeps a sighted
  keyboard user oriented.
- The account menu (`bar.html:4`, native `details`) does not close on Escape or on a click outside. That is acceptable
  for native `details`. Note it if the menu grows.

Checked and fine: one `main` per page in every changed template. The `header` elements inside `main`
(`desk__head`, `signin__top`, `dossier`) are not banners. Heading order goes h1, h2, h3 on home, cover, lesson and
summary. Labels are present. The global `:focus-visible` outline stays (`tokens.css:278`), and the night stage recolours
it (`learn.css:312`).

### L3 (low): tests that lost coverage

- Deleting `tests/test_scenes.py` removed `test_the_welcome_needs_no_style_attribute`. Only the lesson page
  (`tests/test_motion_rules.py:81`) and the scenario page still assert that there is no `style="`. Add the same
  assertion for `/`, the sign-in page, home, cover and summary. I found no style attribute in any of them today.
- `tests/test_motion_rules.py` `test_every_keyframe_moves_only_what_may_move` dropped the guard the old test had
  (`len(found) >= 9`), so the test passes trivially if the regex stops matching. Assert a minimum count for
  `learn.css` and `tokens.css`.
- `e2e/test_motion.py`: the less-motion test went from `getAnimations().length == 0` to counting only running
  animations. This fits the new global 0s reset (`tokens.css:712-724`), but finished animations now pass. The assertions
  on the wrong-answer edge and the button state were removed along with the old design. These changes are legitimate
  but weaker.
- `e2e/test_studio.py:159`: `scan` scrolls to the top before axe runs, so the stuck state of sticky bars is never
  scanned for contrast or target size. Keep the scroll, and also scan one scrolled lesson state per suite.
- The new reveal tests (`tests/test_reveal.py`) test `mark_reveals` on hand-built items. Nothing tests the real path
  through `learn_views.lesson` (an answered practice question then a reload shows the reveal), and no e2e test answers
  a question and sees a reveal. Add one of each.

The other changed tests still test real behaviour. `test_experiences.py` now exercises key cleaning on the `card` part
(`"<script>"` and `7` still become empty keys). `test_channels.py` asserts that the retired rule part draws nothing and
that the closing notice carries the rule. `test_experience.py` asserts that no experience script is loaded for retired
parts, and it still covers the designer from build through preview, publish and discard for a kept type.

### L4 (low): `scripts/replica` can leak a password file into git

Evidence: `scripts/replica/experience_gate.py:7-8` reads `replica_password.txt` and `lesson_ids.json` next to itself.
Neither is in `.gitignore`, so a `git add -A` after a replica run commits the password file. The README says the
export is read only, and `export_replica.py` does only read.

Fix: read the password from `REPLICA_PASSWORD`, as `replica_load.py` already does, and add
`scripts/replica/*.txt` and `scripts/replica/*.json` to `.gitignore`.

### L5 (low): smaller correctness and hygiene points

- `apps/courses/views.py:400-411`: the docstring of `mark_reveals` says the practice question "just before it", but the
  code takes the nearest earlier question at any distance. `static/studio/js/main.js` does the same, so the two agree.
  Fix the docstring or the rule.
- A reveal after an incomplete practice question stays hidden in the Studio preview, because the question renders as
  "unfinished" and cannot be answered. Published versions cannot hold incomplete blocks, so this affects the preview only.
  Fix: in `mark_reveals`, treat an `incomplete` question as no question.
- `as_lines` (`studio.py:54-60`) uses `conditional_escape`. An input that is already a `SafeString` would pass HTML
  through and could be split in the middle of a tag. Today every caller passes plain text. Hardening:
  `escape(str(value or ""))` before splitting.
- `scripts/check_static_references.py` follows only `./` imports, not `../`. No current module uses `../`.
- Stale references to the removed files: the orphaned comment at `config/settings.py:168`, `static/studio/studio.css:1`
  (mentions `learner.css`) and `static/studio/js/learner.js:51` (mentions `scenes.css`). `templates/courses/learn/who.html`
  is no longer included anywhere.
- The reading position saved in `localStorage` (`learner.js:293-317`) is an index into `#flow`. Taking the lead out of the
  flow shifts positions saved before the release by one paragraph or more, once. This is harmless.

## Verified with no finding

1. Security. The CSP is unchanged (`apps/core/middleware.py:6-10`, `script-src 'self'`, `style-src 'self'`). The diff
   adds no `style=`, `<style>` or inline script to any template. The JS changes set CSSOM properties only
   (`journey.js` `nav.style.setProperty`) and use no `innerHTML`. The diff adds no outside URL, and no CSS `url()` points
   outside. `|safe` appears only on `data.html`, which comes from `clean_html`, as before (`lesson.html` plate lead,
   `text.html`, `notice.html`). `ring_gap` returns an int, and `cut_words` output is autoescaped. `as_lines` escapes,
   as tested in `tests/test_reveal.py`. `services.py` is untouched, so both the publish permission and the experience
   publish check (`has_perm("courses.publish_course")`) are unchanged.
2. Data integrity. No migration and no model change. No new code deletes or rewrites enrolments, attempts, certificates,
   activity records or audit logs. Viewing a page never writes the experience row. `NOT_ASKED` excludes `reveal` for
   `text` and `notice` (`learning.py:118`), and blocks without the flag print exactly as before, so moved learners keep
   their work. `clean_data` stores only `reveal: True`. Editing in the second language keeps the flag, because
   `language.restructure` takes structure from the new data.
3. Behaviour. `mark_reveals` runs twice on the learner page: in `learner_context` and again after the saved states are
   attached (`learn_views.py:311`). `after` is the same both times, so the `mark_shape` result stays valid. A practice
   answer creates an `ActivityRecord` (`learning.py:493-495`), so a reveal shows at once on a later visit. `[hidden]`
   has `display: none !important` (`tokens.css:283`), so CSS display rules cannot show a waiting reveal. In `learner.js`,
   `learner`, `play` and `before` are in scope, and `play` defaults to `fill: backwards`, so a delayed reveal does not
   flash. Contents show question counts in both languages (`strings.py` `count_questions`). Every template that uses a
   `studio` filter loads the library (`question.html` now does). Every static file that a template names exists.
4. Studio. `h()` drops null children (`dom.js:38`), so `reveal()` returning `null` is safe. `editorFor` defaults `tools`
   to `{}` (`blocks.js:325`). `designer.js` no longer references the removed `details`, and `fresh()` covers every
   offered type. `journey.js` has `n` in scope in the map callback. `channels.js` still uses `noticeOf` and `linesOf`
   for compare. `experience.js` loads only modules that exist. Turning a reveal off deletes the key, and
   `op_block_update` replaces the data rather than merging it, so the flag really goes away.
5. Settings and CI. Removing `ACADEMY_SCENES` and `SCENES` leaves no reference in code, templates or compose files. The
   new CI step collects static files with the production manifest storage before running the reference check. The v3
   programs it lints exist and pass.

## Edge cases run against `mark_shape(mark_reveals(...))`

| Lesson | Result |
|---|---|
| text, practice question, reveal, sources | text leads, the reveal waits for the question, no closing (the last block is a reveal) |
| text, scored question, reveal, sources | the reveal is shown at once and becomes the closing |
| reveal first, practice question, text | the reveal leads (nothing comes before it), the text closes |
| incomplete text first, text, sources | no lead, the second text closes |
| text, sources, divider | the text leads, no closing (lead and closing never coincide) |
| sources only, or empty | nothing marked, no error |
| notice first, question, notice | a notice never leads, the last notice closes |
| practice question, text, reveal | the reveal waits for the question across the text (see L5) |
| answered practice question, reveal | `waits` empty, the reveal is shown |
| practice, scored, reveal | the scored question resets it, the reveal is shown and closes |
| text, text, incomplete text | the first text leads, no closing |
