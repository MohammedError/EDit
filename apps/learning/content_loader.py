"""Load version-controlled program content (content/<program>/) into the database, idempotently."""

import json
from datetime import date
from pathlib import Path

from django.conf import settings
from django.db import transaction

from .models import Lesson, Module, Program

CONTENT_ROOT = Path(settings.BASE_DIR) / "content"
LANG_KEYS = ("title", "objectives", "explanation", "example", "scenario", "steps", "check", "summary")


class ContentError(Exception):
    pass


def validate_lesson(data, where):
    errors = []
    for key in ("slug", "order", "minutes", "sources", "ar", "en"):
        if key not in data:
            errors.append(f"{where}: missing '{key}'")
    if errors:
        return errors
    if not data["sources"]:
        errors.append(f"{where}: at least one source is required")
    for src in data["sources"]:
        if not str(src.get("url", "")).startswith("https://") or not src.get("title") or not src.get("publisher"):
            errors.append(f"{where}: each source needs title, publisher and an https:// url")
    if not 3 <= int(data["minutes"]) <= 10:
        errors.append(f"{where}: lessons should take 3-10 minutes")
    for lang in ("ar", "en"):
        block = data[lang]
        for key in LANG_KEYS:
            if not block.get(key):
                errors.append(f"{where}/{lang}: missing '{key}'")
        check = block.get("check") or {}
        options = check.get("options") or []
        if len(options) < 2 or not isinstance(check.get("answer"), int) or not 0 <= check["answer"] < len(options):
            errors.append(f"{where}/{lang}: check needs >=2 options and a valid answer index")
        if not check.get("explain") or not check.get("question"):
            errors.append(f"{where}/{lang}: check needs a question and an explanation")
    if not errors:
        if data["ar"]["check"]["answer"] != data["en"]["check"]["answer"] or len(data["ar"]["check"]["options"]) != len(
            data["en"]["check"]["options"]
        ):
            errors.append(f"{where}: Arabic and English check questions must have equivalent options and answer")
    return errors


def read_program(directory):
    directory = Path(directory)
    program = json.loads((directory / "program.json").read_text(encoding="utf-8"))
    lessons = {}
    errors = []
    for module in program["modules"]:
        for name in module["lessons"]:
            path = directory / "lessons" / name
            data = json.loads(path.read_text(encoding="utf-8"))
            errors += validate_lesson(data, f"{directory.name}/{name}")
            lessons[name] = data
    if errors:
        raise ContentError("\n".join(errors))
    return program, lessons


@transaction.atomic
def load_program(directory, *, publish=None):
    spec, lessons = read_program(directory)
    program, _ = Program.objects.update_or_create(
        slug=spec["slug"],
        defaults={
            "title_ar": spec["title_ar"], "title_en": spec["title_en"],
            "summary_ar": spec.get("summary_ar", ""), "summary_en": spec.get("summary_en", ""),
            "order": spec.get("order", 0),
        },
    )
    if publish is not None:
        program.is_published = publish
        program.save(update_fields=["is_published"])
    seen_modules = []
    for m_order, mspec in enumerate(spec["modules"], start=1):
        module, _ = Module.objects.update_or_create(
            program=program, key=mspec["key"],
            defaults={
                "order": m_order, "title_ar": mspec["title_ar"], "title_en": mspec["title_en"],
                "summary_ar": mspec.get("summary_ar", ""), "summary_en": mspec.get("summary_en", ""),
            },
        )
        seen_modules.append(module.pk)
        for name in mspec["lessons"]:
            data = lessons[name]
            Lesson.objects.update_or_create(
                module=module, slug=data["slug"],
                defaults={
                    "order": data["order"], "minutes": data["minutes"],
                    "title_ar": data["ar"]["title"], "title_en": data["en"]["title"],
                    "content_ar": data["ar"], "content_en": data["en"], "sources": data["sources"],
                    "reviewed_on": date.fromisoformat(data["reviewed_on"]) if data.get("reviewed_on") else None,
                },
            )
    return program


def program_directories():
    return sorted(p for p in CONTENT_ROOT.iterdir() if (p / "program.json").exists()) if CONTENT_ROOT.exists() else []
