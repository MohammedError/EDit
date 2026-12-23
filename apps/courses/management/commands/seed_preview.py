"""Accounts, units and two sample courses for the public preview. Refuses to run anywhere else.

Everything is visibly a sample: people are called "sample employee", and the courses only describe the platform's own
elements, so nothing here could be taken for the company's training, policies or staff.
"""

import os

from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import User
from apps.courses import assigning, services
from apps.courses.models import Course
from apps.people.models import Department, Employee, JobRole


def _lesson(title, *blocks):
    return title, blocks


ARABIC = {
    "title": "عينة: جولة في عناصر الدرس", "goal": "دورة تجريبية تعرض كل عنصر يستطيع المنشئ إضافته. احذفها متى شئت.", "audience": "من يجرّب المنصة", "summary": "جولة قصيرة في عناصر الدرس: النص والتنبيه والخطوات والتفاصيل والسؤال والإقرار.",
    "language": "ar", "minutes": 6, "pass_mark": 50, "cover": "horizon",
    "modules": [
        ("القراءة", [
            _lesson("النص والتنبيه",
                    ("text", {"html": "<p>هذا نص تجريبي يوضح شكل الفقرة في صفحة الدرس. يكتبه المنشئ مباشرة، ويظهر للموظف كما هو.</p><h3>عنوان داخل الدرس</h3><ul><li>بند أول</li><li>بند فيه <strong>كلمة بارزة</strong></li></ul>"}),
                    ("notice", {"html": "<p>التنبيه لجملة واحدة يجب ألا تفوت القارئ.</p>"})),
            _lesson("الخطوات والتفاصيل",
                    ("steps", {"items": [{"text": "افتح مركز التأليف"}, {"text": "اكتب عنوان الدرس"}, {"text": "أضف العنصر الذي يحتاجه"}]}),
                    ("details", {"items": [{"title": "متى تُستخدم التفاصيل؟", "html": "<p>حين تكون المعلومة مفيدة لبعض القراء فقط.</p>"}]})),
        ]),
        ("التفاعل", [
            _lesson("سؤال وإقرار",
                    ("question", {"mode": "single", "situation": "سؤال تجريبي عن المنصة نفسها.", "prompt": "أي عنصر يصلح لجملة يجب ألا تفوت القارئ؟", "points": 1, "attempts": 3,
                                  "explanation": "يظهر التفسير بعد الإجابة، صحيحة كانت أو خاطئة.",
                                  "options": [{"key": "a", "text": "التفاصيل", "feedback": "التفاصيل مطوية، وقد لا يفتحها القارئ."}, {"key": "b", "text": "التنبيه", "correct": True}, {"key": "c", "text": "الفاصل"}]}),
                    ("checklist", {"prompt": "قائمة تجريبية", "items": [{"key": "one", "text": "جرّبت الإجابة عن السؤال"}, {"key": "two", "text": "خرجت وعدت إلى الدرس نفسه"}]}),
                    ("acknowledgment", {"statement": "أقر بأن هذه دورة تجريبية"})),
        ]),
    ],
}
ENGLISH = {
    "title": "Sample: how a course works", "goal": "A placeholder course that shows progress, attempts and the certificate. Delete it whenever you like.", "audience": "Anyone trying the platform", "summary": "A short placeholder course: two lessons, one question, and a certificate at the end.",
    "language": "en", "minutes": 4, "pass_mark": 100, "cover": "spiral",
    "modules": [("", [
        _lesson("Progress", ("text", {"html": "<p>Opening a lesson is recorded. Leave at any point and you'll come back to the same place.</p>"})),
        _lesson("Attempts", ("question", {"mode": "truefalse", "prompt": "Finishing a course and passing it are the same thing.", "points": 1, "explanation": "A course is finished when every lesson is opened and every activity is done. It's passed when the score reaches the mark its author chose.",
                                          "options": [{"key": "t", "text": "True"}, {"key": "f", "text": "False", "correct": True}]})),
    ])],
}


def address(name):
    """A sample account's address. With PREVIEW_INBOX set (an inbox the owner reads, e.g. a Gmail account), every
    sample account is a "+" alias of it, so real emails from the preview reach only that inbox; otherwise a made-up
    address that receives nothing."""
    inbox = os.environ.get("PREVIEW_INBOX", "").strip().lower()
    if "@" in inbox:
        local, domain = inbox.split("@", 1)
        return f"{local}+{name}@{domain}"
    return f"{name}@preview.example"


def preview_addresses():
    return [address(n) for n in ("manager", "author", "employee1", "employee2", "employee3")]


class Command(BaseCommand):
    help = "Fill the public preview with sample accounts and courses"

    @transaction.atomic
    def handle(self, **options):
        if os.environ.get("ACADEMY_PREVIEW") != "true":
            raise CommandError("seed_preview only runs in the preview environment")
        passwords = {role: os.environ[f"PREVIEW_{role}_PASSWORD"] for role in ("MANAGER", "AUTHOR", "EMPLOYEE")}
        manager = self._user(address("manager"), "مسؤول تجريبي", passwords["MANAGER"], "campaign_admin")
        author = self._user(address("author"), "منشئ تجريبي", passwords["AUTHOR"], "course_author")
        units = [Department.objects.get_or_create(name=name)[0] for name in ("قسم تجريبي أول", "قسم تجريبي ثان")]
        roles = [JobRole.objects.get_or_create(name=name)[0] for name in ("دور تجريبي أول", "دور تجريبي ثان")]
        for number, (name, language) in enumerate((("موظف تجريبي أول", "ar"), ("موظف تجريبي ثان", "ar"), ("Sample Employee", "en")), 1):
            email = address(f"employee{number}")
            user = self._user(email, name, passwords["EMPLOYEE"], None, language)
            person, _ = Employee.objects.get_or_create(email=email, defaults={"full_name": name, "user": user, "preferred_language": language, "department": units[number % 2]})
            if person.job_role_id is None:
                person.job_role = roles[number % 2]
                person.save(update_fields=["job_role"])
        if not Course.objects.exists():
            for sample in (ARABIC, ENGLISH):
                course = self._course(author, sample)
                assigning.assign(manager, course.pk, {"rule": {"everyone": True}, "required": False, "language_policy": "fallback"})
        self.stdout.write(f"Preview ready: {User.objects.count()} accounts, {Course.objects.count()} courses ({manager.get_full_name()})")

    def _user(self, email, name, password, role, language="ar"):
        user, _ = User.objects.get_or_create(email=email, defaults={"full_name": name, "preferred_language": language})
        user.set_password(password)
        user.save()
        if role:
            user.groups.add(Group.objects.get(name=role))
        return user

    def _course(self, author, sample):
        course = services.create_course(author, sample["title"], fallback=sample["language"])

        def do(op, **payload):
            return services.apply(author, course.pk, op, payload)

        do("course.update", revision=0, data={**{key: sample[key] for key in ("title", "summary", "goal", "audience", "minutes", "pass_mark", "cover")},
                                              "scored": sample["pass_mark"] is not None})
        for title, lessons in sample["modules"]:
            module = do("module.add", title=title)["focus"]["id"] if title else None
            for name, blocks in lessons:
                lesson = do("lesson.add", title=name, **({"module": module} if module else {}))["focus"]["id"]
                for kind, data in blocks:
                    block = do("block.add", lesson=lesson, kind=kind)["focus"]["id"]
                    do("block.update", id=block, revision=0, data=data)
        course.refresh_from_db()
        services.publish(author, course.pk, course.revision, "عينة" if sample["language"] == "ar" else "Sample")
        return course
