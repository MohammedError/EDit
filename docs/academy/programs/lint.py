"""Checks a course program (docs/academy/programs/<name>.py) before it is built, without Django or a database.

It checks what a script decides better than a reviewer: banned characters, a sources element in every lesson, both
languages present, how questions are built, the chance of passing by guessing, explanations that repeat the right answer
in questions that allow a retry, answer-length cues, "all of the above" options, negated stems, the same lesson shape
repeated, and phrases shared with other courses. The standard behind it is docs/academy/production/rubric.md.

    python docs/academy/programs/lint.py security_awareness
    python docs/academy/programs/lint.py --all
    python docs/academy/programs/lint.py --json ai_at_work
    python docs/academy/programs/lint.py --hook < event.json     (how .claude/settings.json calls it)

Exit code 1 means an error (something that must change before building); warnings and notes never stop a build alone.
What it cannot see (whether a distractor is a real mistake, whether an explanation gives the answer in other words) is
for the independent reviewer and the owner.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOT_PROGRAMS = {"build.py", "lint.py", "cues_in_place.py"}
GUESS_LIMIT = Fraction(1, 10)  # the rubric's default limit for passing by guessing; the owner may set another
LEVELS = ("error", "warning", "note")
LABELS = {"error": "خطأ", "warning": "تنبيه", "note": "ملاحظة"}
CODES = ("ar", "en")

ALL_OF_ABOVE = re.compile(r"(كل|جميع) (ما سبق|ما ذكر|الخيارات|الاجابات)|لا شيء مما سبق|ولا واحد مما|"
                          r"\b(all|none|both) of (the|these) (above|options|answers)\b")
NEGATED = re.compile(r"(^|\s)(ليس|ليست|عدا|باستثناء)(\s|$)|\b(not|except|never|least)\b")
# A reason or purpose clause ("because", "so that") on wrong options but not on right ones lets a test-wise reader spot
# the answer by its shape. Found by the reviewer in the Phase 4 pilot; thresholds set on 24 December 2026 (35 percent of
# scored distractors against at most 10 percent of right options).
# Widened on 24 December 2026 after the AI at work review: clauses with ما دام, لعل and a leading ف on a
# reason (فالعميل, فالرقم), and the absolute أبدا or never, were the same cue in a form the first pattern missed.
REASON = re.compile(r"(^|\s)(لان|لانه|لانها|لانني|لانك|حتي|كي|لكي|لاتاكد|ليتاكد|مادام|لعل|فلعل|لضيق|ابدا)(\s|$)|(^|\s)ما\s+دام(\s|$)"
                    r"|(^|\s)ف(الاداه|العميل|الرقم|اللائحه|المكتب|التوقف|المنتج|البطاقه|الشركه|هم|هي|هو)(\s|$)"
                    r"|\b(because|so that|to make sure|in case|since|as long as|never)\b")
# "You need three right answers to complete the course": on the platform, right answers decide passing, not completing
COMPLETE_FOR_PASS = re.compile(r"اجاب\w* صحيح\w*.{0,40}(لاكمال|لتكمل|لاتمام)|right answers?\b.{0,40}\bto (complete|finish)\b")
STOP = {"في", "من", "على", "الي", "عن", "مع", "هذا", "هذه", "ذلك", "تلك", "التي", "الذي", "او", "ثم", "لا", "ما",
        "هل", "كل", "قبل", "بعد", "عند", "ان", "لم", "لن", "قد", "منه", "منها", "له", "لها", "هو", "هي", "the", "and",
        "for", "with", "that", "this", "you", "your", "are", "from", "but", "not", "its", "was", "has", "have"}


# ---- Loading ---------------------------------------------------------------------------------------------------

def helpers():
    """build.py's writing helpers and check(), loaded without building anything."""
    saved = os.environ.pop("PROGRAM", None)
    try:
        namespace = {"__name__": "course_build_helpers"}
        exec((HERE / "build.py").read_text(encoding="utf-8"), namespace)  # noqa: S102 (our own file)
    finally:
        if saved is not None:
            os.environ["PROGRAM"] = saved
    return namespace


def program_path(name):
    path = Path(name)
    return path if path.suffix == ".py" and path.exists() else HERE / f"{name}.py"


def load(name, base=None):
    namespace = dict(base or helpers())
    exec(program_path(name).read_text(encoding="utf-8"), namespace)  # noqa: S102 (our own files)
    return namespace["PROGRAM"]


def program_names():
    return sorted(p.stem for p in HERE.glob("*.py") if p.name not in NOT_PROGRAMS)


# ---- Words ------------------------------------------------------------------------------------------------------

def plain(value):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", value or "")).strip()


def normal(text):
    text = re.sub("[\u064b-\u0652\u0670\u0640]", "", plain(text).lower())
    return re.sub("[إأآٱ]", "ا", text).replace("ة", "ه").replace("ى", "ي")


def stem(word):
    """A light stem so that a word and its prefixed or suffixed form meet (والتحقق and تحقق). Not a real analyser."""
    for prefix in ("وال", "بال", "كال", "فال", "لل", "ال", "و", "ف", "ب"):
        if word.startswith(prefix) and len(word) - len(prefix) >= 3:
            word = word[len(prefix):]
            break
    for suffix in ("هما", "ها", "هم", "كم", "نا", "ون", "ين", "ات", "ه"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[:-len(suffix)]
            break
    if word[:1] in ("ا", "ي", "ت", "ن") and len(word) >= 4 and not word.isascii():
        word = word[1:]
    return word


def content_words(text):
    return {stem(w) for w in re.findall(r"\w+", normal(text)) if len(w) >= 3 and w not in STOP}


def grams(text, n=6):
    words = re.findall(r"\w+", normal(text))
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


# ---- Walking the program --------------------------------------------------------------------------------------

def lessons(program):
    for m, module in enumerate(program["modules"]):
        for n, lesson in enumerate(module["lessons"]):
            yield m, n, lesson


def place(m, n, lesson, k=None):
    where = f"الوحدة {m + 1} الدرس {n + 1}"
    if k is not None:
        where += f" العنصر {k + 1}"
    return f"{where} ({plain(lesson['title']['ar'])[:40]})"


def visible_texts(block, code):
    """Every string a reader sees in one block and language, sources excluded."""
    side = block.get(code) or {}
    if block["kind"] == "sources":
        return []
    found = []

    def walk(value, key=""):
        if isinstance(value, str) and key not in ("key", "mode", "kind", "url", "scene", "to", "ending"):
            found.append(plain(value))
        elif isinstance(value, dict):
            for k, v in value.items():
                walk(v, k)
        elif isinstance(value, list):
            for v in value:
                walk(v)

    walk(side)
    return [t for t in found if t]


# ---- Guessing -------------------------------------------------------------------------------------------------

def guess_chance(data):
    """The chance that someone who guesses at random passes one question within its attempts, trying a new answer
    each time. A question with no attempts limit is always passed in the end."""
    if not data.get("attempts"):
        return Fraction(1)
    count = len(data["options"])
    answers = 2 ** count - 1 if data["mode"] == "multiple" else count
    return min(Fraction(data["attempts"], answers), Fraction(1))


def retake_chance(data):
    """The chance of guessing a single-attempt question on its retake: the option first chosen is known to be wrong."""
    if data.get("attempts") != 1:
        return None
    count = len(data["options"])
    answers = 2 ** count - 1 if data["mode"] == "multiple" else count
    return Fraction(1, answers - 1) if answers > 1 else Fraction(1)


def pass_by_guessing(program, retake=True):
    """The chance of reaching the pass mark by guessing every required question, worked out exactly, including the
    platform's retake (apps/courses/learning.py, docs/academy/production/retakes.md): a learner within one question of
    the mark retakes each single-attempt question they missed, and the retake is guessed among the options left. None
    when the course has no pass mark or no required question. Same rule as learning.Standing: earned * 100 >= mark *
    points."""
    from itertools import product

    mark = program.get("pass_mark")
    required = [b["ar"] for _, _, les in lessons(program) for b in les["blocks"]
                if b["kind"] == "question" and b["ar"]["required"]]
    if mark is None or not required:
        return None
    total = sum(q["points"] for q in required)
    rows = [(guess_chance(q), q["points"], retake_chance(q) if retake else None) for q in required]
    sure = [r for r in rows if r[0] == 1]
    unsure = [r for r in rows if r[0] < 1]
    if len(unsure) > 18:  # too many to list every outcome: first attempts only
        return pass_by_guessing(program, retake=False) if retake else _first_attempts(rows, mark, total)
    base = sum(points for _, points, _ in sure)
    found = Fraction(0)
    for outcome in product((True, False), repeat=len(unsure)):
        p, earned, missed = Fraction(1), base, []
        for (chance, points, again), right in zip(unsure, outcome):
            p *= chance if right else 1 - chance
            if right:
                earned += points
            elif again is not None:
                missed.append((points, again))
        if not p:
            continue
        if earned * 100 >= mark * total:
            found += p
            continue
        if not missed or (earned + max(points for points, _ in missed)) * 100 < mark * total:
            continue
        gained = {0: Fraction(1)}
        for points, again in missed:
            after = Counter()
            for g, q in gained.items():
                after[g + points] += q * again
                after[g] += q * (1 - again)
            gained = after
        found += p * sum((q for g, q in gained.items() if (earned + g) * 100 >= mark * total), Fraction(0))
    return found


def _first_attempts(rows, mark, total):
    spread = {0: Fraction(1)}
    for chance, points, _ in rows:
        after = Counter()
        for earned, p in spread.items():
            after[earned + points] += p * chance
            after[earned] += p * (1 - chance)
        spread = after
    return sum((p for earned, p in spread.items() if earned * 100 >= mark * total), Fraction(0))


def percent(value):
    return f"{float(value) * 100:.0f} بالمئة"


# ---- Checks ---------------------------------------------------------------------------------------------------

def lint(program, others=None, guess_limit=GUESS_LIMIT, base=None):
    """Findings for one program: [{"level", "code", "where", "message"}]. `others` maps names of other programs to
    their loaded dicts, for shared phrases; leave it out to skip that check."""
    found = []

    def add(level, code, where, message):
        found.append({"level": level, "code": code, "where": where, "message": message})

    check = (base or helpers())["check"]
    for where, char, text in check(program):
        add("error", "banned_character", where, f"علامة ممنوعة «{char}» في نص يراه الموظف: {text}")

    shapes, scored_retry, length_cue, singles = [], [], 0, 0
    for m, n, lesson in lessons(program):
        blocks = lesson["blocks"]
        shapes.append(tuple(b["kind"] for b in blocks))
        if not any(b["kind"] == "sources" and any(i["title"].strip() for i in b["ar"]["items"]) for b in blocks):
            add("error", "lesson_no_source", place(m, n, lesson), "الدرس بلا عنصر مصادر فيه مصدر واحد على الأقل")
        if not plain(lesson["title"].get("en", "")):
            add("error", "english_missing", place(m, n, lesson), "عنوان الدرس الإنجليزي فارغ")
        for k, block in enumerate(blocks):
            where = place(m, n, lesson, k)
            ar, en = visible_texts(block, "ar"), visible_texts(block, "en")
            if block["kind"] in ("text", "notice") and block["ar"].get("reveal"):
                asked = next((x for x in reversed(blocks[:k]) if x["kind"] == "question"), None)
                if asked is None:
                    add("error", "reveal_alone", where, "نص يظهر بعد الإجابة ولا سؤال قبله في الدرس فيظهر دائما")
                elif asked["ar"].get("required", True):
                    add("error", "reveal_after_scored", where, "نص يظهر بعد سؤال محسوب وقد يكشف الإجابة قبل الإعادة. "
                        "اجعله بعد سؤال تدريب")
            if block["kind"] in ("text", "notice"):
                for code, texts in (("ar", ar), ("en", en)):
                    if any(COMPLETE_FOR_PASS.search(normal(t)) for t in texts):
                        add("warning", "pass_wording", where, "النص يربط الإجابات الصحيحة بإكمال الدورة، والمنصة تربطها "
                            f"بالنجاح. الإكمال فتح كل الدروس وإنجاز كل نشاط إلزامي ({code})")
            if len(ar) != len(en) or any(a and not e for a, e in zip(ar, en)):
                add("error", "english_missing", where, "نص عربي بلا مقابل إنجليزي في هذا العنصر")
            if block["kind"] != "question":
                continue
            data = block["ar"]
            options = data["options"]
            right = [o for o in options if o["correct"]]
            if not plain(data["prompt"]):
                add("error", "question_prompt", where, "السؤال بلا نص")
            if len(options) < 2 or any(not plain(o["text"]) for o in options):
                add("error", "question_options", where, "أقل من خيارين أو خيار فارغ")
            if not right:
                add("error", "question_answer", where, "لا خيار صحيح")
            elif data["mode"] != "multiple" and len(right) > 1:
                add("error", "question_answer", where, "أكثر من إجابة صحيحة في سؤال بإجابة واحدة")
            # The painted cue: the same decision in every language, copied word for word from that language's situation
            cues = {code: [p for p in (block[code].get("cue") or "").split("\n") if p.strip()] for code in CODES}
            if any(cues.values()):
                for code in CODES:
                    lost = [p for p in cues[code] if p not in block[code]["situation"]]
                    if not cues[code]:
                        add("error", "question_cue", where, f"كلمات الحسم مكتوبة في لغة دون أخرى ({code} بلا كلمات)")
                    elif lost:
                        add("error", "question_cue", where, f"كلمات الحسم ليست في الموقف كما هي ({code}): {lost[0]}")
                    if len(cues[code]) > 3:
                        add("error", "question_cue", where, f"أكثر من ثلاث عبارات حسم ({code})")
                    if any(len(p.split()) > 12 for p in cues[code]):
                        add("warning", "question_cue_long", where, f"عبارة حسم طويلة تلون الموقف كله تقريبًا ({code})")
            silent = sum(1 for o in options if not plain(o["feedback"]))
            if silent:
                add("warning", "option_feedback", where, f"{silent} من الخيارات بلا تغذية راجعة تشرح السبب")
            if data["required"] and not plain(data["explanation"]) and silent == len(options):
                add("warning", "question_why", where, "سؤال محسوب بلا شرح ولا تغذية راجعة")
            if data["required"] and program.get("pass_mark") is not None and not data.get("attempts"):
                add("warning", "unlimited_attempts", where, "سؤال محسوب بمحاولات غير محدودة، فيُجتاز دائمًا في النهاية")
            retry = data["required"] and data.get("attempts") != 1
            if retry and plain(data["explanation"]):
                scored_retry.append(where)
            for code in CODES:
                side = block[code]
                texts = " ".join([side["prompt"], side["situation"], *(o["text"] for o in side["options"])])
                if ALL_OF_ABOVE.search(normal(texts)):
                    add("warning", "all_of_above", where, f"خيار من نوع «كل ما سبق» أو «لا شيء مما سبق» ({code})")
                if NEGATED.search(normal(side["prompt"])):
                    add("note", "negated_stem", where, f"صيغة نفي في السؤال، قد تلتبس دون علامة استفهام ({code})")
                if retry and right:
                    answer = content_words(" ".join(o["text"] for o in side["options"] if o["correct"]))
                    shown = {"الشرح": side["explanation"]}
                    shown.update({f"تغذية الخيار {i + 1}": o["feedback"] for i, o in enumerate(side["options"])
                                  if not o["correct"]})
                    for label, text in shown.items():
                        if len(answer) >= 2 and len(answer & content_words(text)) / len(answer) >= 0.5:
                            add("warning", "answer_repeated", where,
                                f"{label} يكرر كلمات الإجابة الصحيحة ويظهر بعد الخطأ والمحاولة الثانية متاحة ({code})")
            if data["mode"] != "multiple" and len(options) >= 3 and right:
                singles += 1
                lengths = [len(plain(o["text"])) for o in options]
                key = len(plain(right[0]["text"]))
                if key > max(x for o, x in zip(options, lengths) if not o["correct"]):
                    length_cue += 1

    # A scored question that repeats a practice question measures memory of that example, not transfer. Thresholds were
    # set on 24 December 2026 against the reviewer's judgement in the calibration (docs/academy/production/evals).
    asked = []
    for m, n, lesson in lessons(program):
        for k, block in enumerate(lesson["blocks"]):
            if block["kind"] == "question":
                data = block["ar"]
                right = " ".join(o["text"] for o in data["options"] if o["correct"])
                asked.append((data["required"], place(m, n, lesson, k), content_words(right),
                              content_words(" ".join([data["situation"], data["prompt"], right]))))
    overlap = lambda a, b: len(a & b) / len(a | b) if a and b else 0  # noqa: E731
    for required, where, answer, whole in asked:
        if not required:
            continue
        for practised, there, answer2, whole2 in asked:
            if not practised and (overlap(answer, answer2) >= 0.6 or overlap(whole, whole2) >= 0.4):
                add("warning", "assessment_repeats_practice", where, f"السؤال المحسوب يكرر تمرين {there} في موقفه أو "
                    "إجابته، فيقيس تذكر المثال لا تطبيق القاعدة على حالة جديدة")
                break

    told = {True: [0, 0], False: [0, 0]}  # right or wrong option: [with a reason clause, all]
    for _, _, lesson in lessons(program):
        for block in lesson["blocks"]:
            if block["kind"] == "question" and block["ar"]["required"]:
                for code in CODES:
                    for o in block[code]["options"]:
                        told[o["correct"]][0] += bool(REASON.search(normal(o["text"])))
                        told[o["correct"]][1] += 1
    wrong_share = told[False][0] / told[False][1] if told[False][1] else 0
    right_share = told[True][0] / told[True][1] if told[True][1] else 0
    if told[True][1] >= 8 and wrong_share >= 0.35 and right_share <= 0.10:
        add("warning", "reason_cue", "الدورة", f"{round(wrong_share * 100)} بالمئة من البدائل الخاطئة المحسوبة تحمل تعليلا "
            f"مثل لأن أو حتى مقابل {round(right_share * 100)} بالمئة من الإجابات الصحيحة، فشكل الخيار يدل على الإجابة")

    if singles >= 4 and length_cue * 2 >= singles:
        add("warning", "length_cue", "الدورة", f"الإجابة الصحيحة هي الأطول في {length_cue} من {singles} سؤالًا بإجابة "
            "واحدة، والطول وحده قد يدل عليها")
    if scored_retry:
        add("warning", "explanation_after_wrong", "الدورة",
            f"أسئلة محسوبة تتيح محاولة ثانية ولها شرح يظهر بعد الإجابة الخاطئة: {len(scored_retry)}. راجع ألا يقرّب "
            "الشرح الإجابة الصحيحة، أو اجعل المحاولة واحدة")
    chance = pass_by_guessing(program)
    if chance is not None:
        level = "warning" if chance > guess_limit else "note"
        add(level, "guess_pass", "الدورة", f"احتمال بلوغ درجة النجاح بالتخمين وحده {percent(chance)} مع إعادة "
            f"الأسئلة لمن يبعد عن النجاح سؤالا واحدا، والحد {percent(guess_limit)}، قبل احتساب ما يكشفه الشرح بين المحاولتين")

    firsts = Counter(shape[0] for shape in shapes if shape)
    if len(shapes) >= 4 and len(firsts) == 1:
        add("warning", "same_opening", "الدورة", f"كل الدروس ({len(shapes)}) تبدأ بالعنصر نفسه ({next(iter(firsts))})")
    run = 1
    for i in range(1, len(shapes) + 1):
        if i < len(shapes) and shapes[i] == shapes[i - 1]:
            run += 1
            continue
        if run > 2:
            add("warning", "same_shape", f"الدروس من {i - run + 1} إلى {i}", f"الشكل نفسه في {run} دروس متتالية: "
                + " ثم ".join(shapes[i - 1]))
        run = 1
    kinds = Counter(k for shape in shapes for k in shape)
    if not kinds["image"]:
        add("note", "no_image", "الدورة", "لا صورة في الدورة. مسار البناء لا يحمل الصور اليوم")

    for name, other in (others or {}).items():
        for code in CODES:
            mine = set().union(*(grams(t) for _, _, les in lessons(program) for b in les["blocks"]
                                 for t in visible_texts(b, code)))
            theirs = set().union(*(grams(t) for _, _, les in lessons(other) for b in les["blocks"]
                                   for t in visible_texts(b, code)))
            shared = mine & theirs
            if shared:
                sample = " و ".join(sorted(shared, key=len, reverse=True)[:2])
                add("note", "shared_phrases", "الدورة", f"{len(shared)} عبارة من ست كلمات مشتركة مع {name} ({code})، "
                    f"منها: {sample}")
    return sorted(found, key=lambda f: LEVELS.index(f["level"]))


# ---- Hook -----------------------------------------------------------------------------------------------------

def hook(stream, base=None, home=None):
    """Claude Code PostToolUse hook (.claude/settings.json): lint a program right after Claude edits it with Edit or
    Write. Errors go to stderr with exit code 2, which Claude Code shows to Claude; anything that is not a program
    file in this folder passes silently. Changes made by scripts never reach a hook, so the skill also runs the lint."""
    home = Path(home or HERE)
    try:
        event = json.load(stream)
        target = Path((event.get("tool_input") or {}).get("file_path") or "")
        mine = os.path.normcase(str(target.resolve().parent)) == os.path.normcase(str(home.resolve()))
    except (ValueError, AttributeError, OSError):
        return 0
    if not mine or target.suffix != ".py" or target.name in NOT_PROGRAMS or not target.exists():
        return 0
    base = base or helpers()
    try:
        program = load(str(target), base)
    except Exception as exc:  # noqa: BLE001 (a half-written file must be reported, whatever broke)
        print(f"lint.py could not read {target.name}: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    errors = [f for f in lint(program, base=base) if f["level"] == "error"]
    if not errors:
        return 0
    lines = [f"lint.py found {len(errors)} errors in {target.name}"]
    lines += [f"{f['code']}  {f['where']}  {f['message']}" for f in errors[:20]]
    print("\n".join(lines), file=sys.stderr)
    return 2


# ---- Command line ---------------------------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(description="Check course programs before building them.")
    parser.add_argument("names", nargs="*", help="program names in docs/academy/programs, or paths")
    parser.add_argument("--all", action="store_true", help="check every program")
    parser.add_argument("--json", action="store_true", help="print findings as JSON")
    parser.add_argument("--guess-limit", type=float, default=float(GUESS_LIMIT), help="highest acceptable guess chance")
    parser.add_argument("--hook", action="store_true", help="read a Claude Code hook event from stdin")
    args = parser.parse_args(argv)
    if args.hook:
        return hook(sys.stdin)
    names = program_names() if args.all else args.names
    if not names:
        parser.error("name a program or use --all")
    base = helpers()
    loaded = {Path(n).stem: load(n, base) for n in sorted(set(names) | set(program_names()))}
    report, failed = {}, False
    for name in names:
        key = Path(name).stem
        others = {k: v for k, v in loaded.items() if k != key}
        findings = lint(loaded[key], others, Fraction(args.guess_limit).limit_denominator(1000), base)
        report[key] = findings
        failed = failed or any(f["level"] == "error" for f in findings)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    else:
        for key, findings in report.items():
            counts = Counter(f["level"] for f in findings)
            print(f"\n{key}  {plain(loaded[key]['title']['ar'])}")
            print("  " + "  ".join(f"{LABELS[lv]} {counts[lv]}" for lv in LEVELS))
            for f in findings:
                print(f"  [{LABELS[f['level']]}] {f['code']}  {f['where']}\n      {f['message']}")
    return 1 if failed else 0


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    sys.exit(main())
