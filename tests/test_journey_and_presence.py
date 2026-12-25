"""The personal journey, presence and the joined count (docs/academy/experience/decisions.md D2, D3 and D4).

What each one shows is read from real records only: nothing is invented, nothing is said twice, and nobody reaches
anyone else's journey. No count is ever small enough, on either side, to point at a person: a number is said only when
at least PRESENCE_MIN colleagues were learning and at least PRESENCE_MIN who could have been were not. People and
courses are made up for the tests."""

import datetime
import itertools
import uuid

import pytest
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.formats import date_format

from apps.accounts.models import User
from apps.courses import certificates, journey, learning
from apps.courses.models import Attempt, Course, CourseCertificate, CourseVersion, Enrollment, LessonVisit
from apps.courses.strings import strings
from apps.people.models import Employee

from .test_course_learning import Draft, Taker, _cache, author, manager  # noqa: F401  fixtures and helpers

pytestmark = pytest.mark.django_db

K = learning.PRESENCE_MIN
UTC = datetime.timezone.utc


# ---- People, courses and records -------------------------------------------------------------------------------------

def member(name, language="en", **extra):
    """A current employee with an active academy account, joined a year ago: someone a count may include."""
    user = User.objects.create_user(email=f"{name}@example.test", full_name=name.title(), preferred_language=language,
                                    date_joined=timezone.now() - datetime.timedelta(days=365))
    fields = {"source": Employee.Source.ACADEMY, "account_status": Employee.AccountStatus.ACTIVE, "preferred_language": language}
    return Employee.objects.create(full_name=name.title(), email=user.email, user=user, **{**fields, **extra})


def course(author, title):
    """A published course (two lessons, a scored question with two attempts) under `title`."""
    d = Draft(author)
    d.do("course.update", revision=1, data={"title": title, "goal": "Goal", "language": "en", "pass_mark": 60})
    d.publish()
    return d


def enrolled(employee, d, at):
    version = CourseVersion.objects.filter(course=d.course).latest("number")
    enrollment = Enrollment.objects.create(course=d.course, employee=employee, version=version, language="en")
    Enrollment.objects.filter(pk=enrollment.pk).update(started_at=at, last_activity_at=at)  # as if it began then
    return Enrollment.objects.get(pk=enrollment.pk)


def opened(enrollment, at):
    """A lesson opened at `at`. A visit is recorded once per lesson content, so each call is new content."""
    visit = LessonVisit.objects.create(enrollment=enrollment, lesson_id=uuid.uuid4(), content=uuid.uuid4().hex[:12])
    LessonVisit.objects.filter(pk=visit.pk).update(opened_at=at)


def answered(enrollment, at):
    attempt = Attempt.objects.create(enrollment=enrollment, version=enrollment.version, block_id=uuid.uuid4(), content="c",
                                     number=1, answer=["a"], passed=False, score=0, points=1)
    Attempt.objects.filter(pk=attempt.pk).update(created_at=at)


def kinds(employee):
    return [kind for kind, _, _ in journey.milestones(employee)]


def returns(employee):
    return [(when, details["days"]) for kind, when, details in journey.milestones(employee) if kind == "returned"]


# ---- The journey: real records, nothing invented, nothing twice --------------------------------------------------------

def test_the_journey_is_made_of_the_learners_own_records_with_their_own_dates(author, client):
    learner = member("learner")
    d = course(author, "Alpha course")
    d.open()
    taker = Taker(client, learner, d)
    taker.finish()
    enrollment = taker.enrollment
    certificate = CourseCertificate.objects.get(enrollment=enrollment)
    found = journey.milestones(learner)
    assert [kind for kind, _, _ in found] == ["joined", "started", "completed", "passed", "certificate"]
    assert {kind: when for kind, when, _ in found} == {
        "joined": learner.user.date_joined, "started": enrollment.started_at, "completed": enrollment.completed_at,
        "passed": enrollment.passed_at, "certificate": certificate.issued_at}
    details = {kind: about for kind, _, about in found}
    assert details["passed"]["score"] == enrollment.score == 100  # the score the platform recorded, not a guess
    assert details["certificate"]["number"] == certificate.shown_id
    assert {details[k]["title"] for k in ("started", "completed", "passed", "certificate")} == {"Alpha course"}
    assert details["joined"] == {}


def test_a_course_begun_but_not_finished_claims_nothing_more(author):
    learner = member("learner")
    d = course(author, "Unfinished course")
    enrollment = enrolled(learner, d, timezone.now() - datetime.timedelta(days=2))
    opened(enrollment, timezone.now() - datetime.timedelta(days=1))
    answered(enrollment, timezone.now())
    assert kinds(learner) == ["joined", "started"]  # no completion, pass, certificate or return that did not happen


def test_coming_back_many_times_never_repeats_a_milestone(author, client):
    learner = member("learner")
    d = course(author, "Repeat course")
    d.open()
    taker = Taker(client, learner, d)
    for _ in range(3):
        taker.see(d.first)
    taker.answer(d.question, ["a"])
    taker.answer(d.question, ["b"])
    for _ in range(2):
        taker.see(d.second)
    taker.answer(d.other, ["a", "c"])
    taker.answer(d.checklist, ["one", "two"])
    taker.answer(d.confirm, True)
    assert sorted(kinds(learner)) == sorted(["joined", "started", "completed", "passed", "certificate"])

    old = CourseCertificate.objects.get(enrollment=taker.enrollment)
    new = certificates.reissue(old, actor=manager(), reason="Name corrected", holder_name="Learner Corrected")
    found = journey.milestones(learner)
    assert [details["number"] for kind, _, details in found if kind == "certificate"] == [new.shown_id]  # one, the valid one
    certificates.revoke(new, actor=manager(), reason="Issued in error")
    assert "certificate" not in kinds(learner)  # a revoked certificate is not an achievement


def test_a_return_after_two_weeks_is_marked_once_with_the_real_gap(author):
    learner = member("learner")
    d = course(author, "Return course")
    start = timezone.now() - datetime.timedelta(days=60)
    enrollment = enrolled(learner, d, start)
    for day in (0, 3, 20, 21, 34):  # gaps of 3, 17, 1 and 13 days
        opened(enrollment, start + datetime.timedelta(days=day))
    assert returns(learner) == [(start + datetime.timedelta(days=20), 17)]


def test_fourteen_days_away_is_a_return_and_a_minute_less_is_not(author):
    learner = member("learner")
    d = course(author, "Boundary course")
    start = timezone.now() - datetime.timedelta(days=60)
    enrollment = enrolled(learner, d, start)
    opened(enrollment, start)
    almost = start + datetime.timedelta(days=14, minutes=-1)
    opened(enrollment, almost)
    assert returns(learner) == []
    opened(enrollment, almost + datetime.timedelta(days=14))
    assert returns(learner) == [(almost + datetime.timedelta(days=14), 14)]


def test_answering_after_a_long_break_is_a_return_even_in_a_lesson_opened_before(author):
    """A lesson is recorded as opened only the first time, so coming back to it shows in the answers instead."""
    learner = member("learner")
    d = course(author, "Answer course")
    start = timezone.now() - datetime.timedelta(days=40)
    enrollment = enrolled(learner, d, start)
    opened(enrollment, start)
    answered(enrollment, start + datetime.timedelta(days=16))
    assert returns(learner) == [(start + datetime.timedelta(days=16), 16)]
    assert journey.milestones(learner)[-1][2]["title"] == "Answer course"


def test_milestones_run_in_time_order_and_the_page_reads_newest_first_by_local_month(author, settings):
    settings.TIME_ZONE = "Asia/Riyadh"
    learner = member("learner")
    User.objects.filter(pk=learner.user_id).update(date_joined=datetime.datetime(2026, 10, 5, 9, 0, tzinfo=UTC))
    d = course(author, "Ordered course")
    enrollment = enrolled(learner, d, datetime.datetime(2026, 11, 10, 8, 0, tzinfo=UTC))
    late = datetime.datetime(2026, 11, 30, 22, 30, tzinfo=UTC)  # already 1 December in Riyadh
    Enrollment.objects.filter(pk=enrollment.pk).update(completed_at=late, passed_at=late, score=80)
    learner = Employee.objects.get(pk=learner.pk)
    found = journey.milestones(learner)
    assert [when for _, when, _ in found] == sorted(when for _, when, _ in found)
    assert [kind for kind, _, _ in found] == ["joined", "started", "completed", "passed"]
    months = journey.by_month(found)
    assert [month for month, _ in months] == [datetime.date(2026, 12, 1), datetime.date(2026, 11, 1), datetime.date(2026, 10, 1)]
    assert [[kind for kind, _, _ in items] for _, items in months] == [["passed", "completed"], ["started"], ["joined"]]


# ---- The journey: whose it is ------------------------------------------------------------------------------------------

def test_nobody_reaches_anyone_elses_journey(author, client):
    mine = member("mine")
    theirs = member("theirs")
    d = course(author, "Bravo private course")
    d.open()
    Taker(client, theirs, d).finish()
    number = CourseCertificate.objects.get(enrollment__employee=theirs).shown_id
    client.force_login(mine.user)
    base = reverse("learn:journey")
    for url in (base, f"{base}?employee={theirs.pk}", f"{base}?user={theirs.user_id}"):
        page = client.get(url).content.decode()
        assert "Bravo private course" not in page and number not in page and "Theirs" not in page
    assert client.get(f"{base}{theirs.pk}/").status_code == 404  # there is no address for another person's journey


def test_the_journey_is_only_for_a_signed_in_current_employee(author, client):
    assert client.get(reverse("learn:journey")).status_code == 302
    client.force_login(author)  # an account with no employee record
    assert client.get(reverse("learn:journey")).status_code == 403
    for gone in (member("disabled", account_status=Employee.AccountStatus.DISABLED),
                 member("former", employment_status=Employee.EmploymentStatus.INACTIVE)):
        client.force_login(gone.user)
        assert client.get(reverse("learn:journey")).status_code == 403


def test_someone_who_has_not_started_is_shown_where_to_begin(client):
    newcomer = member("newcomer")
    assert kinds(newcomer) == ["joined"]
    client.force_login(newcomer.user)
    page = client.get(reverse("learn:journey")).content.decode()
    assert "Your journey begins when you start your first course" in page  # the invitation the page was built with
    assert reverse("learn:home") + "#library" in page
    assert "You joined the Academy" in page  # the one true fact so far
    assert "Courses started" not in page  # no row of zeros
    roster_only = Employee.objects.create(full_name="Roster Only", email="roster@example.test")
    assert journey.milestones(roster_only) == []


@pytest.mark.parametrize("language", ["ar", "en"])
def test_the_journey_reads_in_the_learners_language(author, client, language):
    learner = member("reader", language=language)
    d = course(author, "Language course")
    d.open()
    taker = Taker(client, learner, d)
    taker.finish()
    number = CourseCertificate.objects.get(enrollment=taker.enrollment).shown_id
    page = client.get(reverse("learn:journey")).content.decode()
    t, other = strings(language), strings("en" if language == "ar" else "ar")
    assert f'<html lang="{language}" dir="{"rtl" if language == "ar" else "ltr"}"' in page
    for text in (t["j_title"], t["j_joined"], t["j_started"], t["j_completed"], t["j_passed"].replace("{score}", "100"),
                 t["j_certificate"].replace("{number}", number)):
        assert text in page
    assert other["j_title"] not in page and other["j_joined"] not in page
    with translation.override(language):
        month = date_format(timezone.localtime(taker.enrollment.started_at).date().replace(day=1), "F Y")
    assert f"<h2>{month}</h2>" in page
    assert 'lang="en"><a href=' in page  # the English course title keeps its own language on either page


# ---- Presence: when a number may be said -------------------------------------------------------------------------------

def test_a_number_is_said_only_when_neither_those_counted_nor_the_rest_are_few():
    assert K == 5
    for pool in range(30):
        for active in range(pool + 1):
            assert learning.safe_count(active, pool) == (active if active >= K and pool - active >= K else None)
    # with fewer than ten colleagues (eleven people with the one asking) nothing can ever be said
    assert all(learning.safe_count(active, pool) is None for pool in range(2 * K) for active in range(pool + 1))


def test_with_four_employees_no_count_is_said_whoever_is_learning(author):
    d = course(author, "Shared course")
    people = [member(f"person{i}") for i in range(4)]
    visit = {}
    for person in people:
        enrollment = enrolled(person, d, timezone.now() - datetime.timedelta(days=90))
        visit[person.pk] = LessonVisit.objects.create(enrollment=enrollment, lesson_id=uuid.uuid4(), content="x").pk
    for size in range(len(people) + 1):
        for active in itertools.combinations(people, size):
            for person in people:
                days = 1 if person in active else 60
                LessonVisit.objects.filter(pk=visit[person.pk]).update(opened_at=timezone.now() - datetime.timedelta(days=days))
            for viewer in people:
                assert learning.presence(viewer) is None, (size, viewer.full_name)
                assert learning.presence(viewer, d.course.pk, days=30) is None, (size, viewer.full_name)


def crowd(author, size, active, days_ago=1):
    """A viewer and `size` colleagues, the first `active` of them learning `days_ago` days ago, all in one course."""
    d = course(author, "Busy course")
    viewer = member("viewer")
    others = [member(f"colleague{i}") for i in range(size)]
    for i, person in enumerate(others):
        enrollment = enrolled(person, d, timezone.now() - datetime.timedelta(days=90))
        if i < active:
            opened(enrollment, timezone.now() - datetime.timedelta(days=days_ago))
    return viewer, others, d


@pytest.mark.parametrize("size, active, said", [
    (10, 4, None),  # fewer than five learning
    (10, 5, 5),  # five learning and five not: the smallest number ever said
    (10, 6, None),  # only four not learning would narrow down who they are
    (11, 6, 6),
    (11, 7, None),
    (9, 5, None),  # nine colleagues can never make two groups of five
    (20, 15, 15),
    (20, 16, None),
])
def test_presence_at_and_around_its_thresholds(author, size, active, said):
    viewer, _, d = crowd(author, size, active)
    assert learning.presence(viewer) == said
    assert learning.presence(viewer, d.course.pk, days=30) == said


def test_the_person_asking_is_never_counted(author):
    viewer, others, d = crowd(author, 11, 5)
    opened(enrolled(viewer, d, timezone.now() - datetime.timedelta(days=90)), timezone.now())
    assert learning.presence(viewer) == 5
    assert learning.presence(others[-1]) == 6  # from a colleague's side the viewer is one of those learning


def test_only_recent_learning_counts_and_each_person_once(author):
    viewer, others, d = crowd(author, 10, 5, days_ago=8)  # outside the week, inside the thirty days of a course row
    assert learning.presence(viewer) is None
    assert learning.presence(viewer, d.course.pk, days=30) == 5
    for person in others[:5]:  # the same five open and answer again this week: still five people
        enrollment = Enrollment.objects.get(employee=person, course=d.course)
        answered(enrollment, timezone.now())
        opened(enrollment, timezone.now())
    assert learning.presence(viewer) == 5


def test_people_who_cannot_learn_are_not_counted_and_never_hide_anyone(author):
    viewer, others, d = crowd(author, 10, 5)
    assert learning.presence(viewer) == 5
    outsiders = [member("former", employment_status=Employee.EmploymentStatus.INACTIVE),
                 member("disabled", account_status=Employee.AccountStatus.DISABLED),
                 member("public", source=Employee.Source.SELF),
                 member("switched")]
    User.objects.filter(pk=outsiders[-1].user_id).update(is_active=False)
    for person in outsiders:
        opened(enrolled(person, d, timezone.now() - datetime.timedelta(days=90)), timezone.now())
    assert learning.presence(viewer) == 5  # their learning is not counted
    Employee.objects.filter(pk=others[5].pk).update(employment_status=Employee.EmploymentStatus.INACTIVE)
    assert learning.presence(viewer) is None  # and they do not pad the group of people not learning


# ---- Presence on the page ---------------------------------------------------------------------------------------------

@pytest.mark.parametrize("language, week, row", [
    ("en", "5 of your colleagues are learning this week", "5 of your colleagues are taking this course"),
    ("ar", "يتعلم هذا الأسبوع 5 من زملائك", "5 من زملائك يتعلمون هذه الدورة"),
])
def test_the_home_page_says_how_many_and_never_who(author, client, language, week, row):
    viewer, others, d = crowd(author, 10, 5)
    User.objects.filter(pk=viewer.user_id).update(preferred_language=language)
    Course.objects.filter(pk=d.course.pk).update(library_since=timezone.now())
    client.force_login(viewer.user)
    page = client.get(reverse("learn:home")).content.decode()
    assert week in page and row in page
    assert not any(person.full_name in page or person.email in page for person in others)


def test_a_small_academy_shows_no_number_on_the_home_page(author, client):
    viewer, _, d = crowd(author, 3, 3)  # four employees, the three others all learning this week
    Course.objects.filter(pk=d.course.pk).update(library_since=timezone.now())
    client.force_login(viewer.user)
    page = client.get(reverse("learn:home")).content.decode()
    assert 'class="presence"' not in page


# ---- The joined count before sign-in -----------------------------------------------------------------------------------

def welcome(client, language):
    client.cookies["academy_language"] = language
    return client.get("/").content.decode()


@pytest.mark.parametrize("joined, said", [(9, False), (10, True), (11, True)])
def test_the_joined_count_is_said_from_ten_up_in_both_languages(client, settings, joined, said):
    settings.LEGACY_EMPLOYEE_PORTAL = False
    people = [member(f"joined{i}") for i in range(joined)]
    english, arabic = welcome(client, "en"), welcome(client, "ar")
    assert (f"{joined} people of EVES ARTS have joined the Academy" in english) is said
    assert (f"انضم إلى الأكاديمية {joined} من موظفي فنون حواء" in arabic) is said
    if not said:
        assert "have joined the Academy" not in english and "انضم إلى الأكاديمية" not in arabic
    assert not any(person.full_name in english + arabic for person in people)


def test_only_current_employees_with_an_active_account_count_as_joined(client, settings):
    settings.LEGACY_EMPLOYEE_PORTAL = False
    for i in range(9):
        member(f"joined{i}")
    member("invited", account_status=Employee.AccountStatus.INVITED)
    member("disabled", account_status=Employee.AccountStatus.DISABLED)
    member("former", employment_status=Employee.EmploymentStatus.INACTIVE)
    member("public", source=Employee.Source.SELF)
    User.objects.filter(pk=member("switched").user_id).update(is_active=False)
    assert "have joined the Academy" not in welcome(client, "en")  # nine who count: nothing is said
    member("tenth")
    assert "10 people of EVES ARTS have joined the Academy" in welcome(client, "en")
