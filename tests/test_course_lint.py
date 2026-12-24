"""The course lint (docs/academy/programs/lint.py): its arithmetic, each check on a small program made for the test, and
that it reads every real program. Plain Python: no database and no Django."""

import importlib.util
import io
import json
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_SPEC = importlib.util.spec_from_file_location("course_lint", ROOT / "docs" / "academy" / "programs" / "lint.py")
lint = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lint)
BASE = lint.helpers()
T, S, option, question, text, sources, lesson, module = (
    BASE[n] for n in ("T", "S", "option", "question", "text", "sources", "lesson", "module"))
REF = ("A test reference", "ناشر تجريبي", "Test publisher", "https://example.org/reference")
LIVE = ("ai_at_work", "workplace_devices", "security_awareness", "responsible_marketing")


def course(*lessons_, pass_mark=75):
    return {"title": T("دورة تجربة", "Trial course"), "summary": T("ملخص", "Summary"), "goal": T("هدف", "Goal"),
            "audience": T("فئة", "People"), "purpose": "", "minutes": None, "pass_mark": pass_mark, "cover": "relay",
            "certificate": True, "modules": [module(T("وحدة", "Module"), *lessons_)]}


def three(attempts=2, required=True, explanation=None, right="أتحقق من المرسل بطريقة أعرفها", wrong="أرد على الرسالة"):
    return question(T("ما التصرف الصحيح", "What is the right thing to do"), [
        option(right, "Check the sender a way I know", "هكذا تتحقق دون الاعتماد على الرسالة", "You check without the message",
               correct=True),
        option(wrong, "Reply to the message", "الرد يصل إلى المرسل نفسه", "A reply reaches the sender"),
        option("أنفذ الطلب فورا", "Do what it asks at once", "التنفيذ دون تحقق يعرضك للخطر", "Acting unchecked is risky"),
    ], explanation=explanation, attempts=attempts, required=required)


def plain_lesson(*blocks, title="درس"):
    return lesson(T(title, "Lesson"), text("شرح قصير", "A short explanation"), *blocks, sources(REF))


def codes(found, level=None):
    return [f["code"] for f in found if level is None or f["level"] == level]


def test_guess_chance_of_one_question():
    assert lint.guess_chance(three()["ar"]) == Fraction(2, 3)
    assert lint.guess_chance(three(attempts=1)["ar"]) == Fraction(1, 3)
    assert lint.guess_chance(three(attempts=None)["ar"]) == 1
    multiple = three()["ar"] | {"mode": "multiple"}
    assert lint.guess_chance(multiple) == Fraction(2, 7)


def test_pass_by_guessing_matches_a_hand_count():
    """Four questions of three options and two attempts, pass mark 75: three or four right by guessing."""
    program = course(plain_lesson(three(), three(), three(), three()))
    assert lint.pass_by_guessing(program) == Fraction(48, 81)
    assert lint.pass_by_guessing(course(plain_lesson(three()), pass_mark=None)) is None
    found = lint.lint(program, base=BASE)
    assert "guess_pass" in codes(found, "warning")


def test_a_low_guess_chance_is_only_a_note():
    program = course(plain_lesson(*[three(attempts=1) for _ in range(8)]))
    assert lint.pass_by_guessing(program) < lint.GUESS_LIMIT
    assert "guess_pass" in codes(lint.lint(program, base=BASE), "note")


def test_banned_character_is_an_error():
    program = course(lesson(T("درس", "Lesson"), text("جملة تنتهي بنقطة.", "A sentence"), sources(REF)))
    assert "banned_character" in codes(lint.lint(program, base=BASE), "error")


def test_lesson_without_sources_is_an_error():
    program = course(lesson(T("درس", "Lesson"), text("شرح", "Explanation")))
    assert "lesson_no_source" in codes(lint.lint(program, base=BASE), "error")


def test_missing_english_is_an_error():
    program = course(lesson(T("درس", "Lesson"), text("شرح", ""), sources(REF)))
    assert "english_missing" in codes(lint.lint(program, base=BASE), "error")


def test_explanation_that_repeats_the_answer_is_flagged_only_when_a_retry_exists():
    explanation = S("التحقق من المرسل بطريقة تعرفها هو الصحيح", "Checking the sender a way you know is right")
    retry = lint.lint(course(plain_lesson(three(explanation=explanation))), base=BASE)
    assert "answer_repeated" in codes(retry, "warning")
    assert "explanation_after_wrong" in codes(retry, "warning")
    once = lint.lint(course(plain_lesson(three(attempts=1, explanation=explanation))), base=BASE)
    assert "answer_repeated" not in codes(once)


def test_all_of_the_above_is_flagged():
    program = course(plain_lesson(three(wrong="كل ما سبق")))
    assert "all_of_above" in codes(lint.lint(program, base=BASE), "warning")


def test_completion_wording_for_the_pass_mark_is_flagged():
    wrong = text("أربعة مواقف\nتحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة", "Four situations\nYou need three right answers to complete the course")
    right = text("أربعة مواقف\nتحتاج إلى ثلاث إجابات صحيحة للنجاح", "Four situations\nYou need three right answers to pass")
    flagged = lint.lint(course(lesson(T("درس", "Lesson"), wrong, three(), sources(REF))), base=BASE)
    assert codes(flagged, "warning").count("pass_wording") == 2
    clean = lint.lint(course(lesson(T("درس", "Lesson"), right, three(), sources(REF))), base=BASE)
    assert "pass_wording" not in codes(clean)


def test_a_scored_question_that_repeats_practice_is_flagged():
    from_practice = three(required=False, attempts=None)
    repeated = three(attempts=1)
    fresh = question(T("ما أول ما تفعله", "What do you do first"), [
        option("أتوقف وأتصل بالبنك من الرقم المطبوع على بطاقتي", "Stop and call the bank on the number on my card", "قناة تعرفها أنت", "A channel you know", correct=True),
        option("أعطي الرمز ثم أراجع الحساب", "Give the code and check the account after", "الرمز يفتح الحساب للمتصل", "The code opens the account to the caller"),
        option("أطلب من المتصل رقمه لأعاود الاتصال", "Ask the caller for a number to call back", "رقمه قد يكون رقم المحتال", "Their number may be the scammer"),
    ], attempts=1, situation=S("اتصل بك شخص يقول إنه من البنك ويطلب رمزا وصلك في رسالة", "A caller says they are from the bank and asks for a texted code"))
    found = lint.lint(course(plain_lesson(from_practice), plain_lesson(repeated, fresh, title="تقييم")), base=BASE)
    flagged = [f["where"] for f in found if f["code"] == "assessment_repeats_practice"]
    assert len(flagged) == 1 and "العنصر 2" in flagged[0]


def test_reasons_only_on_wrong_options_are_flagged():
    def item(n, reasons):
        wrong = "أرد عليه لأنه طلب ذلك" if reasons else "أرد على المرسل"
        wrong2 = "أفتح الرابط حتى أتأكد" if reasons else "أفتح الرابط الآن"
        return question(T(f"ما التصرف {n}", f"What to do {n}"), [
            option("أبلغ عنه وأحذفه", "Report and delete it", "صحيح", "Right", correct=True),
            option(wrong, "Reply because it asked" if reasons else "Reply to the sender", "لا", "No"),
            option(wrong2, "Open the link so that I can check" if reasons else "Open the link now", "لا", "No"),
        ], attempts=1)
    cued = course(plain_lesson(*[item(n, True) for n in range(4)]))
    assert "reason_cue" in codes(lint.lint(cued, base=BASE), "warning")
    plain = course(plain_lesson(*[item(n, False) for n in range(4)]))
    assert "reason_cue" not in codes(lint.lint(plain, base=BASE))


def test_other_ways_of_justifying_a_wrong_option_are_flagged():
    def item(n):
        return question(T(f"ما التصرف {n}", f"What to do {n}"), [
            option("أسأل إدارتي أولا", "Ask my management first", "صحيح", "Right", correct=True),
            option("أستعملها ما دام الزملاء يستعملونها", "Use it as long as colleagues do", "لا", "No"),
            option("أرسله فالعميل لن يعرف", "Send it since the customer will not know", "لا", "No"),
        ], attempts=1)
    found = lint.lint(course(plain_lesson(*[item(n) for n in range(4)])), base=BASE)
    assert "reason_cue" in codes(found, "warning")


def test_same_opening_and_repeated_shape_are_flagged():
    program = course(*[plain_lesson(three(required=False), title=f"درس {n}") for n in range(4)], pass_mark=None)
    found = codes(lint.lint(program, base=BASE), "warning")
    assert "same_opening" in found and "same_shape" in found


def test_every_program_loads_and_the_live_ones_have_no_errors():
    names = lint.program_names()
    assert set(LIVE) <= set(names)
    loaded = {name: lint.load(name, BASE) for name in names}
    for name, program in loaded.items():
        found = lint.lint(program, {k: v for k, v in loaded.items() if k != name}, base=BASE)
        assert all(f["level"] in lint.LEVELS for f in found)
        if name in LIVE:
            assert codes(found, "error") == [], (name, [f for f in found if f["level"] == "error"])


def test_command_line_exit_code(capsys):
    assert lint.main(["security_awareness"]) == 0
    assert "security_awareness" in capsys.readouterr().out


def event(path):
    return io.StringIO(json.dumps({"hook_event_name": "PostToolUse", "tool_name": "Edit", "tool_input": {"file_path": str(path)}}))


def test_hook_passes_a_clean_program_and_ignores_other_files():
    assert lint.hook(event(lint.HERE / "security_awareness.py"), base=BASE) == 0
    assert lint.hook(event(lint.HERE / "build.py"), base=BASE) == 0
    assert lint.hook(event(ROOT / "apps" / "courses" / "models.py"), base=BASE) == 0
    assert lint.hook(io.StringIO("not json"), base=BASE) == 0


def test_hook_reports_errors_with_exit_code_two(tmp_path, capsys):
    bad = tmp_path / "trial_course.py"
    bad.write_text('PROGRAM = {"title": T("دورة", "Course"), "summary": T("س", "s"), "goal": T("هدف", "Goal"), '
                   '"audience": T("فئة", "People"), "purpose": "", "minutes": None, "pass_mark": None, "cover": "relay", '
                   '"certificate": True, "modules": [module(T("وحدة", "Module"), lesson(T("درس", "Lesson"), '
                   'text("جملة بنقطة.", "A sentence")))]}\n', encoding="utf-8")
    assert lint.hook(event(bad), base=BASE, home=tmp_path) == 2
    err = capsys.readouterr().err
    assert "banned_character" in err and "lesson_no_source" in err
    broken = tmp_path / "half_written.py"
    broken.write_text("PROGRAM = {", encoding="utf-8")
    assert lint.hook(event(broken), base=BASE, home=tmp_path) == 2


def test_settings_hook_points_at_the_lint():
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    entry = settings["hooks"]["PostToolUse"][0]
    assert entry["matcher"] == "Edit|Write"
    assert "docs/academy/programs/lint.py" in entry["hooks"][0]["command"]
    assert "--hook" in entry["hooks"][0]["command"]
