"""Covers, getting work back, invitations and reminders, certificates, results. Everyone and everything is made up."""

import datetime
import io
import json
import re

import pypdfium2
import pytest
from django.contrib.auth.models import Group
from django.core import mail
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.core.models import AuditLog
from apps.courses import certificates, covers, learning, services, tasks
from apps.courses.models import Attempt, Block, CourseCertificate, Enrollment
from apps.outbox.models import OutboundEmail
from apps.outbox.tasks import deliver_now
from apps.people.models import Employee

from .test_course_learning import Draft, Taker, author, draft, learner, live, manager as training_manager, person, taker  # noqa: F401

pytestmark = pytest.mark.django_db


@pytest.fixture
def manager(db):
    user = User.objects.create_user(email="manager@example.test", password="Test-pass-123!", full_name="Manager")
    user.groups.add(Group.objects.get(name="campaign_admin"))
    return user


def post(client, name, course, status=200, **payload):
    response = client.post(reverse(f"studio:{name}", args=[course.pk]), json.dumps(payload), content_type="application/json")
    assert response.status_code == status, response.content
    return response.json()


# ---- Covers ----------------------------------------------------------------------------------------------------------

def test_the_cover_files_match_their_definitions(settings):
    folder = settings.BASE_DIR / "static" / "studio" / "covers"
    assert {f.stem for f in folder.glob("*.svg")} == set(covers.NAMES)
    for name in covers.NAMES:
        assert (folder / f"{name}.svg").read_text(encoding="utf-8") == covers.svg(name, live=True), "run scripts/build_covers.py"
        assert covers.LABELS["ar"][name] and covers.LABELS["en"][name]


def test_a_course_has_a_steady_cover_until_its_author_picks_one(draft):  # noqa: F811
    first = services.snapshot(draft.course)["course"]["cover"]
    assert first in covers.ARTS and first == services.snapshot(draft.course)["course"]["cover"]
    draft.course.refresh_from_db()
    data = {"title": "T", "goal": "G", "language": "en", "pass_mark": 60}
    draft.do("course.update", revision=1, data={**data, "cover": "spiral", "certificate": False})
    draft.do("course.update", revision=2, data={**data, "cover": "../../etc", "certificate": "yes"})  # ignored, not stored
    draft.course.refresh_from_db()
    assert (draft.course.cover, draft.course.certificate) == ("spiral", False)
    assert covers.of({"id": str(draft.course.pk)}) == first  # versions from before covers existed


# ---- Getting work back --------------------------------------------------------------------------------------------------

def test_deleted_parts_are_listed_and_come_back(client, draft):  # noqa: F811
    client.force_login(draft.author)
    draft.do("block.delete", id=draft.text)
    draft.do("lesson.delete", id=draft.second)
    gone = client.get(reverse("studio:api_history", args=[draft.course.pk])).json()["trash"]
    assert [g["at"] for g in gone] == ["lesson", "block"] and gone[1]["text"] == "Body" and gone[1]["lesson"] == "First"
    draft.do("lesson.restore", id=draft.second)
    assert [g["at"] for g in client.get(reverse("studio:api_history", args=[draft.course.pk])).json()["trash"]] == ["block"]


def test_a_module_is_duplicated_with_everything_in_it(draft):  # noqa: F811
    module = draft.do("lesson.update", id=draft.first, revision=0, title="First")["state"]["modules"][0]["id"]
    state = draft.do("module.duplicate", id=module)["state"]
    original, twin = state["modules"]
    assert [x["title"] for x in twin["lessons"]] == ["First", "Second"]
    assert [b["data"] for b in twin["lessons"][0]["blocks"]] == [b["data"] for b in original["lessons"][0]["blocks"]]
    assert {b["id"] for b in twin["lessons"][0]["blocks"]}.isdisjoint(b["id"] for b in original["lessons"][0]["blocks"])


def test_slash_replaces_an_empty_text_and_only_an_empty_one(draft):  # noqa: F811
    lesson = draft.lesson("Slash")
    empty = draft.do("block.add", lesson=lesson, kind="text")["focus"]["id"]
    blocks = draft.do("block.add", lesson=lesson, kind="steps", index=1, replace=empty)["state"]["modules"][0]["lessons"][2]["blocks"]
    assert [b["kind"] for b in blocks] == ["steps"]
    draft.do("block.add", lesson=draft.first, kind="notice", index=1, replace=draft.text)
    assert Block.objects.filter(pk=draft.text, deleted_at=None).exists()


def test_an_older_version_becomes_the_draft_and_that_can_be_undone(client, draft, learner):  # noqa: F811
    draft.publish()
    draft.open()
    Taker(client, learner, draft).see(draft.first)
    draft.change(draft.text, {"html": "<p>Second thoughts</p>"})
    draft.do("lesson.delete", id=draft.second)
    extra = draft.lesson("Extra")
    client.force_login(draft.author)
    state = post(client, "api_history", draft.course, action="restore", number=1)["state"]
    lessons = state["modules"][0]["lessons"]
    assert [x["id"] for x in lessons] == [draft.first, draft.second] and state["changed"] is False
    assert lessons[0]["blocks"][0]["data"]["html"] == "<p>Body</p>" and state["backup"]["number"] == 1
    assert Enrollment.objects.get().visits.count() == 1  # learners are untouched
    state = post(client, "api_history", draft.course, action="undo")["state"]
    assert [x["id"] for x in state["modules"][0]["lessons"]] == [draft.first, extra] and state["backup"] is None
    assert "Second thoughts" in state["modules"][0]["lessons"][0]["blocks"][0]["data"]["html"]
    post(client, "api_history", draft.course, 404, action="restore", number=9)
    post(client, "api_history", draft.course, 404, action="undo")


def test_only_the_embedded_preview_may_be_framed_and_only_by_us(client, draft):  # noqa: F811
    client.force_login(draft.author)
    url = reverse("studio:preview", args=[draft.course.pk])
    plain, framed = client.get(url), client.get(url + "?embed=1")
    assert plain["X-Frame-Options"] == "DENY" and "frame-ancestors 'none'" in plain["Content-Security-Policy"]
    assert framed["X-Frame-Options"] == "SAMEORIGIN" and "frame-ancestors 'self'" in framed["Content-Security-Policy"]


# ---- Telling people ------------------------------------------------------------------------------------------------------

def invite(course):
    """Invite everyone assigned who has not started, the way the Communication Center does."""
    from apps.mailings import services as mailings
    from apps.mailings.models import Mailing

    sender = training_manager()
    mailing = Mailing.objects.create(kind="invite", course=course, created_by=sender)  # rests people emailed lately
    found = mailings.audience(mailing)
    if not found["count"]:
        return 0
    mailings.confirm(mailing.pk, sender, count=found["count"])
    return mailings.dispatch_now(mailing.pk)


def test_everyone_assigned_is_invited_once_and_only_when_asked(draft):  # noqa: F811
    for name in ("one", "two"):
        person(name)
    person("visitor", source=Employee.Source.SELF)
    draft.publish()
    made = draft.open()
    assert not OutboundEmail.objects.exists()  # assigning a course sends nothing by itself
    invite(draft.course)
    assert OutboundEmail.objects.filter(kind="course_invite").count() == 2
    person("three")
    learning_assign = __import__("apps.courses.assigning", fromlist=["refresh"])
    learning_assign.refresh(training_manager(), made.pk)
    invite(draft.course)
    assert OutboundEmail.objects.filter(kind="course_invite").count() == 3  # nobody twice


def test_the_invitation_says_what_is_needed_in_both_languages(draft):  # noqa: F811
    for language in ("ar", "en"):
        person(f"reader-{language}", preferred_language=language)
    draft.publish()
    draft.open(due_on="2035-05-20")
    invite(draft.course)
    for email in OutboundEmail.objects.all():
        assert deliver_now(email.pk) == "accepted"
    arabic, english = sorted(mail.outbox, key=lambda m: m.to[0])
    html = arabic.alternatives[0][0]
    assert 'dir="rtl"' in html and "20 مايو 2035" in html and "cid:academy-logo" in html and "{" not in arabic.subject
    assert english.subject == "A new course is available to you Placeholder course" and "20 May 2035" in english.body
    assert reverse("learn:course", args=[draft.course.pk]) in english.body
    raw = arabic.message()
    assert raw.get_content_subtype() == "related"  # the logo belongs to the message and is not a file to download
    assert not re.search(r"<script|javascript:|http://(?!localhost)[^\s\"]*\.(png|jpg|gif)", html)


def test_messages_that_became_pointless_are_not_sent(client, live, learner):  # noqa: F811
    live.open()  # the learner exists now, so there is someone to assign it to
    taker = Taker(client, learner, live)
    invite(live.course)
    email = OutboundEmail.objects.get()
    taker.see(live.first)
    assert deliver_now(email.pk) == "cancelled"
    late = person("late")
    from apps.courses import assigning
    from apps.courses.models import Assignment

    assigning.refresh(training_manager(), Assignment.objects.get().pk)
    invite(live.course)
    assigning.end(training_manager(), Assignment.objects.get().pk)
    assert deliver_now(OutboundEmail.objects.get(person=late).pk) == "cancelled"
    assert not mail.outbox


def test_reminders_go_out_three_days_before_and_on_the_day_to_those_who_need_them(client, live, learner):  # noqa: F811
    from apps.courses.models import Assignment

    today = timezone.localdate()
    finished = Taker(client, person("finished"), live)
    Assignment.objects.update(ended_at=timezone.now())
    live.open()  # reaches the newcomer too
    finished.finish()
    OutboundEmail.objects.all().delete()
    for days, expected in ((3, 1), (2, 0), (0, 1)):
        Assignment.objects.update(ended_at=timezone.now())
        live.open(due_on=(today + datetime.timedelta(days=days)).isoformat(), remind=True)
        assert tasks.send_reminders() == expected
        assert tasks.send_reminders() == 0  # running twice sends nothing twice
    assert set(OutboundEmail.objects.values_list("person__email", flat=True)) == {"learner@example.test"}
    assert deliver_now(OutboundEmail.objects.first().pk) == "accepted"
    assert "لم تبدأ هذه الدورة بعد" in mail.outbox[0].body and "تذكير بموعد" in mail.outbox[0].subject
    Assignment.objects.update(ended_at=timezone.now())
    live.open(due_on=today.isoformat())  # reminders not asked for
    OutboundEmail.objects.all().delete()
    assert tasks.send_reminders() == 0


def test_the_sign_in_message_carries_the_academy_identity(learner):  # noqa: F811
    from apps.accounts import magic_link

    Employee.objects.filter(pk=learner.pk).update(preferred_language="ar")
    User.objects.filter(pk=learner.user_id).update(preferred_language="ar")
    learner.user.refresh_from_db()
    magic_link.send_link_email(learner.user, "t" * 32)
    message = mail.outbox[0]
    assert "رابط الدخول" in message.subject and "/sign-in/link/" in message.body and "#0d4170" in message.alternatives[0][0]


# ---- Certificates ---------------------------------------------------------------------------------------------------------

def test_passing_issues_one_certificate_and_one_message(taker):  # noqa: F811
    taker.finish(first=("a",))
    assert not CourseCertificate.objects.exists()  # completed below the mark
    assert taker.client.get(taker.url("certificate")).status_code == 404
    taker.answer(taker.draft.question, ["b"])
    certificate = CourseCertificate.objects.get()
    assert re.fullmatch(r"AC-[0-9A-HJKMNP-TV-Z]{4}(-[0-9A-HJKMNP-TV-Z]{4}){2}", certificate.public_id)
    assert (certificate.holder_name, certificate.title) == ("Learner", "Placeholder course")
    taker.see(taker.draft.first)
    assert CourseCertificate.objects.count() == 1
    email = OutboundEmail.objects.get(kind="course_passed")
    assert deliver_now(email.pk) == "accepted"
    names = [part.get_filename() for part in mail.outbox[0].message().walk() if part.get_filename()]
    assert f"certificate-{certificate.public_id}.pdf" in names
    assert certificate.public_id in taker.client.get(taker.url("summary")).content.decode()


def test_a_course_can_give_no_certificate(author, client, learner):  # noqa: F811
    d = Draft(author)
    d.do("course.update", revision=1, data={"title": "T", "goal": "G", "language": "en", "pass_mark": 60, "certificate": False})
    d.publish()
    d.open()
    taker = Taker(client, learner, d)  # noqa: F811
    taker.finish()
    assert taker.enrollment.passed_at and not CourseCertificate.objects.exists() and not OutboundEmail.objects.exists()


def test_the_pdf_is_one_landscape_page_with_embedded_fonts(taker):  # noqa: F811
    taker.finish()
    for language in ("", "?lang=ar"):
        response = taker.client.get(taker.url("certificate") + language)
        assert response["Content-Type"] == "application/pdf" and response["Cache-Control"] == "private, no-store"
        document = pypdfium2.PdfDocument(io.BytesIO(response.content))
        assert len(document) == 1 and [round(x) for x in document[0].get_size()] == [842, 595]
        assert b"/FontFile2" in response.content and b"Rubik-ExtraBold" in response.content and b"Helvetica-Bold" not in response.content
    assert "Placeholder course" in pypdfium2.PdfDocument(io.BytesIO(taker.client.get(taker.url("certificate")).content))[0].get_textpage().get_text_range()


@pytest.mark.parametrize(("text", "drawn"), [
    ("(Level 2)", "(Level 2)"),
    ("دورة (Word) ثانية", "(Word)"),
    ("دورة (ثانية)", None),
])
def test_brackets_face_the_right_way_in_arabic(text, drawn):
    shaped = certificates.shape(text, rtl=True)
    assert shaped.index("(") < shaped.index(")")  # drawn left to right, an opening bracket always comes first
    if drawn:
        assert drawn in shaped


@pytest.mark.parametrize("rtl", [True, False])
def test_long_names_and_titles_always_fit(rtl):
    certificates._fonts()
    from reportlab.pdfbase import pdfmetrics

    for text in ("Wolfeschlegelsteinhausenbergerdorff " * 6, "عبدالرحمن بن عبدالعزيز " * 12, "X" * 200):
        lines, size = certificates._lines(text, rtl, "Rubik-ExtraBold", (40, 30, 21), 480, 2)
        assert len(lines) <= 2 and all(pdfmetrics.stringWidth(certificates.shape(x, rtl), "Rubik-ExtraBold", size) <= 481 for x in lines)


@pytest.mark.parametrize("typed", ["ac-{0}", " {0} ", "AC {0}", "{0}"])
def test_numbers_are_read_the_way_people_type_them(typed):
    assert certificates.tidy_number(typed.format("01ab-cdef-2345")) == "AC-01AB-CDEF-2345"
    assert certificates.tidy_number(typed.format("O1AB CDEF 2345")) == "AC-01AB-CDEF-2345"


def test_anyone_can_check_a_certificate_and_sees_only_what_is_printed_on_it(taker, client):  # noqa: F811
    taker.finish()
    certificate = CourseCertificate.objects.get()
    client.logout()
    page = client.get(reverse("check:form"), {"number": certificate.public_id.lower().replace("-", " ")}, follow=True)
    html = page.content.decode()
    assert page.status_code == 200 and "Learner" in html and "Placeholder course" in html
    assert "example.test" not in html and "100" not in re.sub(r'<svg.*?</svg>|width="\d+"|height="\d+"', "", html, flags=re.S)
    assert page["X-Robots-Tag"] == "noindex, nofollow"
    assert client.get(reverse("check:certificate", args=["AC-0000-0000-0000"])).status_code == 404
    assert client.get(reverse("check:certificate", args=["nonsense"])).status_code == 404


# ---- Results for administrators ------------------------------------------------------------------------------------------------

def test_authors_do_not_see_results_and_managers_do(client, taker, manager):  # noqa: F811
    taker.finish()
    urls = [reverse("course_results:index"), reverse("course_results:course", args=[taker.draft.course.pk]),
            reverse("course_results:person", args=[taker.draft.course.pk, taker.enrollment.pk])]
    client.force_login(taker.draft.author)
    assert {client.get(u).status_code for u in urls} == {403}
    client.force_login(manager)
    assert {client.get(u).status_code for u in urls} == {200}
    listed = client.get(urls[1], {"stage": "passed", "q": "learn"}).content.decode()
    assert "Learner" in listed and "Learner" not in client.get(urls[1], {"stage": "below"}).content.decode()


def test_a_viewer_reads_results_and_changes_nothing(client, taker):  # noqa: F811
    taker.finish()
    viewer = User.objects.create_user(email="viewer@example.test")
    viewer.groups.add(Group.objects.get(name="reporting_viewer"))
    client.force_login(viewer)
    args = [taker.draft.course.pk, taker.enrollment.pk]
    assert client.get(reverse("course_results:person", args=args)).status_code == 200
    number = CourseCertificate.objects.get().public_id
    assert client.post(reverse("course_results:certificate", args=[*args, number]), {"action": "revoke", "reason": "x"}).status_code == 403
    assert client.post(reverse("course_results:grant", args=args), {"question": taker.draft.question}).status_code == 403


def test_one_more_attempt_lets_a_stuck_learner_pass(client, taker, manager):  # noqa: F811
    taker.finish(first=("a",))
    taker.answer(taker.draft.question, ["c"])
    taker.answer(taker.draft.question, ["b"], status=409)
    url = reverse("course_results:grant", args=[taker.draft.course.pk, taker.enrollment.pk])
    client.force_login(manager)
    assert client.post(url, {"question": taker.draft.question}).status_code == 302
    assert client.post(url, {"question": taker.draft.question}).status_code == 404  # only for someone who has none left
    client.force_login(taker.employee.user)
    assert taker.answer(taker.draft.question, ["b"])["passed"]
    assert taker.enrollment.passed_at and Attempt.objects.filter(block_id=taker.draft.question).count() == 3
    assert AuditLog.objects.filter(action="course.attempt_granted").count() == 1


def test_a_corrected_certificate_replaces_the_old_one(client, taker, manager):  # noqa: F811
    taker.finish()
    old = CourseCertificate.objects.get()
    url = reverse("course_results:certificate", args=[taker.draft.course.pk, taker.enrollment.pk, old.public_id])
    client.force_login(manager)
    client.post(url, {"action": "reissue", "name": "Corrected Name", "reason": " "})
    old.refresh_from_db()
    assert old.status == "valid"  # a reason is required
    client.post(url, {"action": "reissue", "name": "Corrected Name", "reason": "Spelling"})
    old.refresh_from_db()
    assert old.status == "revoked" and old.replaced_by.holder_name == "Corrected Name"
    page = client.get(reverse("check:certificate", args=[old.public_id])).content.decode()
    assert old.replaced_by.public_id in page and "Spelling" not in page
    assert OutboundEmail.objects.filter(kind="course_passed").count() == 2
    with pytest.raises(services.CourseError):
        certificates.revoke(old, actor=manager, reason="again")
