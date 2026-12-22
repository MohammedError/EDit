"""Employees taking published courses: who gets in, what is kept, when it counts as completed or passed, and what
happens to people's work when a new version appears. People, units and course text are made up for the tests."""

import datetime
import json

import pytest
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.core.models import AuditLog
from apps.courses import assigning, learning, services
from apps.courses.models import ActivityRecord, Assignment, Asset, Attempt, Block, Enrollment, LessonVisit
from apps.courses.services import CourseError
from apps.people.models import Branch, Department, Employee, EmployeeGroup

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _cache():
    cache.clear()


@pytest.fixture
def author(db):
    user = User.objects.create_user(email="author@example.test", password="Test-pass-123!", full_name="Test Author")
    user.groups.add(Group.objects.get(name="course_author"))
    return user


def manager():
    """Whoever runs training: the one who assigns courses (an author cannot)."""
    user, made = User.objects.get_or_create(email="training@example.test", defaults={"full_name": "Test Training Manager"})
    if made:
        user.groups.add(Group.objects.get(name="campaign_admin"))  # runs training; the full role is the Administrator's alone
    return User.objects.get(pk=user.pk)  # fresh, so the new group's permissions are seen


def person(name, **extra):
    user = User.objects.create_user(email=f"{name}@example.test", full_name=name.title())
    return Employee.objects.create(full_name=name.title(), email=user.email, user=user, **extra)


@pytest.fixture
def learner(db):
    return person("learner")


def options(*right):
    return [{"key": k, "text": k.upper(), "correct": k in right, "feedback": f"HIDDEN-{k}"} for k in ("a", "b", "c")]


class Draft:
    """A course with two lessons and every kind of activity, changed through the same service the editor uses."""

    def __init__(self, author):
        self.author = author
        self.course = services.create_course(author, "Placeholder course", "en")
        self.do("course.update", revision=0, data={"title": "Placeholder course", "goal": "Goal", "language": "en", "pass_mark": 60})
        self.first, self.second = self.lesson("First"), self.lesson("Second")
        self.text = self.block(self.first, "text", {"html": "<p>Body</p>"})
        self.question = self.block(self.first, "question", {"prompt": "Pick b", "options": options("b"), "points": 3, "attempts": 2, "explanation": "HIDDEN-WHY"})
        self.other = self.block(self.second, "question", {"mode": "multiple", "prompt": "Pick a, c", "options": options("a", "c"), "points": 2})
        self.checklist = self.block(self.second, "checklist", {"items": [{"key": "one", "text": "1"}, {"key": "two", "text": "2"}]})
        self.confirm = self.block(self.second, "acknowledgment", {"statement": "I have read it"})

    def do(self, op, **payload):
        return services.apply(self.author, self.course.pk, op, payload)

    def lesson(self, title):
        return self.do("lesson.add", title=title)["focus"]["id"]

    def block(self, lesson, kind, data):
        pk = self.do("block.add", lesson=lesson, kind=kind)["focus"]["id"]
        self.change(pk, data)
        return pk

    def change(self, pk, data):
        self.do("block.update", id=pk, revision=Block.objects.get(pk=pk).revision, data=data)

    def publish(self):
        self.course.refresh_from_db()
        return services.publish(self.author, self.course.pk, self.course.revision)[0]

    def open(self, scope="all", units=(), due_on=None, remind=False):
        """Assign the published course, as a training manager would. Nobody to reach: nothing is assigned."""
        rule = {"everyone": True} if scope == "all" else {scope: [u.pk for u in units]}
        try:
            return assigning.assign(manager(), self.course.pk, {"rule": rule, "due_on": due_on, "remind": remind, "language_policy": "fallback"})[0]
        except CourseError as exc:
            if exc.code != "nobody":
                raise
            return None


@pytest.fixture
def draft(author):
    return Draft(author)


@pytest.fixture
def live(draft):
    draft.publish()
    draft.open()
    return draft


class Taker:
    def __init__(self, client, employee, draft):
        client.force_login(employee.user)
        self.client, self.employee, self.draft = client, employee, draft
        # People made after the course was assigned are added the way a manager adds newcomers.
        for made in learning.live_assignments().filter(course=draft.course):
            assigning.refresh(manager(), made.pk)

    def url(self, name, *args):
        return reverse(f"learn:{name}", args=[self.draft.course.pk, *args])

    def see(self, lesson, status=200):
        response = self.client.get(self.url("lesson", lesson))
        assert response.status_code == status
        return response.content.decode()

    def answer(self, block, value, status=200):
        response = self.client.post(self.url("answer"), json.dumps({"block": block, "answer": value}), content_type="application/json")
        assert response.status_code == status, response.content
        return response.json()

    @property
    def enrollment(self):
        return Enrollment.objects.get(employee=self.employee, course=self.draft.course)

    def finish(self, first=("b",), second=("a", "c")):
        self.see(self.draft.first)
        self.answer(self.draft.question, list(first))
        self.see(self.draft.second)
        self.answer(self.draft.other, list(second))
        self.answer(self.draft.checklist, ["one", "two"])
        return self.answer(self.draft.confirm, True)


@pytest.fixture
def taker(client, learner, live):
    return Taker(client, learner, live)


# ---- Who gets in -----------------------------------------------------------------------------------------------------

def test_a_published_course_is_invisible_until_it_is_assigned(client, learner, draft):
    draft.publish()
    taker = Taker(client, learner, draft)
    assert "Placeholder course" not in client.get(reverse("learn:home")).content.decode()
    assert client.get(taker.url("course")).status_code == 404
    taker.see(draft.first, status=404)
    taker.answer(draft.question, ["b"], status=404)
    draft.open()
    assert "Placeholder course" in client.get(reverse("learn:home")).content.decode()
    assert client.get(taker.url("course")).status_code == 200
    assert not Enrollment.objects.exists()  # looking at the cover does not start the course


def test_signed_out_visitors_go_to_the_sign_in_page(client, live):
    response = client.get(reverse("learn:home"))
    assert response.status_code == 302 and response.url.startswith(reverse("login"))  # which also offers the email link
    assert client.post(reverse("learn:answer", args=[live.course.pk]), "{}", content_type="application/json").status_code == 401


@pytest.mark.parametrize("scope", ["departments", "branches", "groups"])
def test_an_assignment_reaches_only_the_chosen_units(client, draft, scope):
    model = {"departments": Department, "branches": Branch, "groups": EmployeeGroup}[scope]
    chosen, other = model.objects.create(name="Chosen"), model.objects.create(name="Other")
    inside, outside, without = person("inside"), person("outside"), person("without")
    for employee, unit in ((inside, chosen), (outside, other)):
        if scope == "groups":
            employee.groups.add(unit)
        else:
            setattr(employee, scope.removesuffix("es").removesuffix("s") if scope == "branches" else "department", unit)
            employee.save()
    draft.publish()
    draft.open(scope, [chosen])
    assert learning.opening_state(draft.course)["reach"] == 1
    for employee, status in ((inside, 200), (outside, 404), (without, 404)):
        client.force_login(employee.user)
        assert client.get(reverse("learn:course", args=[draft.course.pk])).status_code == status
    member = Assignment.objects.get().members.get()
    assert member.employee == inside and member.reason == [[scope, "Chosen"]]  # why they were reached, as it was that day
    chosen.delete()  # the record keeps who was assigned; nobody "without a unit" is added
    client.force_login(without.user)
    assert client.get(reverse("learn:course", args=[draft.course.pk])).status_code == 404


def test_people_who_registered_on_the_public_site_are_not_staff(client, live):
    visitor = person("visitor", source=Employee.Source.SELF)
    client.force_login(visitor.user)
    assert client.get(reverse("learn:course", args=[live.course.pk])).status_code == 404
    assert learning.opening_state(live.course)["reach"] == 0


def test_former_and_disabled_employees_are_shut_out_even_mid_course(taker):
    taker.see(taker.draft.first)
    for change in ({"employment_status": "inactive"}, {"employment_status": "active", "account_status": "disabled"}):
        Employee.objects.filter(pk=taker.employee.pk).update(**change)
        assert taker.client.get(reverse("learn:home")).status_code == 403
        taker.answer(taker.draft.question, ["b"], status=404)


def test_an_account_without_a_record_is_told_so(client, live, author):
    client.force_login(author)
    assert client.get(reverse("learn:home")).status_code == 403


def test_an_account_is_matched_by_address_only_when_the_record_is_free(author):
    record = Employee.objects.create(full_name="Author", email="AUTHOR@example.test")
    assert learning.employee_for(author) == record
    other = User.objects.create_user(email="someone@example.test")
    Employee.objects.filter(pk=record.pk).update(user=other)
    assert learning.employee_for(author) is None


def test_ending_an_assignment_stops_new_starts_but_not_people_who_began(taker, client):
    taker.see(taker.draft.first)
    assigning.end(manager(), Assignment.objects.get().pk)
    taker.see(taker.draft.second)
    newcomer = person("newcomer")
    client.force_login(newcomer.user)
    assert client.get(taker.url("course")).status_code == 404


# ---- Assigning ----------------------------------------------------------------------------------------------------------

def assign(client, draft, status=200, **payload):
    response = client.post(reverse("assignments:create", args=[draft.course.pk]), json.dumps(payload), content_type="application/json")
    assert response.status_code == status, response.content
    return response.json()


def test_assigning_is_for_training_managers_and_is_recorded(client, author, draft):
    person("one", preferred_language="en")  # the course is written in English
    client.force_login(author)  # an author publishes; assigning is not theirs
    assert client.post(reverse("assignments:create", args=[draft.course.pk]), "{}", content_type="application/json").status_code == 403
    client.force_login(manager())
    assert assign(client, draft, 409, rule={"everyone": True})["error"] == "not_published"
    draft.publish()
    assert assign(client, draft, 400, rule={})["error"] == "audience_empty"
    assert assign(client, draft, 400, rule={"departments": ["x", True]})["error"] == "audience_empty"
    assert assign(client, draft, 400, rule={"departments": [999]})["error"] == "nobody"
    assert assign(client, draft, 400, rule={"everyone": True}, due_on="soon")["error"] == "due"
    assign(client, draft, rule={"everyone": True}, due_on="2030-01-31")
    made = Assignment.objects.get()
    assert made.required and str(made.due_on) == "2030-01-31" and made.version.number == 1 and made.members.count() == 1
    opening = client.get(reverse("assignments:assignment", args=[made.pk]))
    assert opening.status_code == 200 and "One" in opening.content.decode()
    client.post(reverse("assignments:act", args=[made.pk]), {"action": "end"})
    made.refresh_from_db()
    assert made.ended_at and not learning.opening_state(draft.course)["open"]
    assert set(AuditLog.objects.filter(action__startswith="course.assign").values_list("action", flat=True)) == {"course.assigned", "course.assignment_ended"}


def test_newcomers_are_added_only_when_asked_and_kept_apart(client, draft):
    person("first")
    draft.publish()
    made = draft.open()
    person("later")
    assert made.members.count() == 1  # the record says who was reached that day
    assigning.refresh(manager(), made.pk)
    assert made.members.count() == 2


def test_the_preview_says_who_is_left_out_by_language(client, draft):
    person("arabic", preferred_language="ar")
    person("english", preferred_language="en")
    draft.publish()  # written in English only
    client.force_login(manager())
    found = client.post(reverse("assignments:preview", args=[draft.course.pk]), json.dumps({"rule": {"everyone": True}}), content_type="application/json").json()
    assert found["total"] == 2 and found["left_out"] == 1 and [p["name"] for p in found["people"] if p["left_out"]] == ["Arabic"]
    fallback = client.post(reverse("assignments:preview", args=[draft.course.pk]), json.dumps({"rule": {"everyone": True}, "language_policy": "fallback"}), content_type="application/json").json()
    assert fallback["left_out"] == 0


def test_the_studio_sees_numbers_and_never_names(client, author, taker):
    taker.finish()
    client.force_login(author)
    body = client.get(reverse("studio:api_course", args=[taker.draft.course.pk])).content.decode()
    assert json.loads(body)["state"]["opening"]["passed"] == 1
    assert "learner@example.test" not in body and "Learner" not in body


# ---- Taking it --------------------------------------------------------------------------------------------------------

def test_the_whole_course_from_first_lesson_to_passed(taker):
    d = taker.draft
    taker.see(d.first)
    assert taker.enrollment.version.number == 1 and not taker.enrollment.completed_at
    reply = taker.answer(d.question, ["b"])
    assert reply["passed"] and reply["done"] == 1 and reply["total"] == 2 and not reply["complete"]
    taker.see(d.second)
    taker.answer(d.other, ["c", "a"])
    taker.answer(d.checklist, ["one"])
    taker.answer(d.confirm, True)
    assert not taker.enrollment.completed_at
    assert taker.answer(d.checklist, ["one", "two"])["complete"]
    done = taker.enrollment
    assert done.completed_at and done.passed_at and done.score == 100
    page = taker.client.get(taker.url("summary")).content.decode()
    assert "passed the course" in page and "100 percent" in page
    assert AuditLog.objects.filter(action="course.completed").count() == 1


def test_opened_done_completed_and_passed_are_separate(taker):
    d = taker.draft
    taker.see(d.first)
    assert LessonVisit.objects.count() == 1 and not ActivityRecord.objects.exists()
    taker.answer(d.question, ["a"])
    record = ActivityRecord.objects.get()
    assert record.done_at and not record.passed_at  # answered, not answered correctly
    taker.see(d.second)
    for block, value in ((d.other, ["a"]), (d.checklist, ["one", "two"]), (d.confirm, True)):
        taker.answer(block, value)
    done = taker.enrollment
    assert done.completed_at and not done.passed_at and done.score == 0
    page = taker.client.get(taker.url("summary")).content.decode()
    assert "not reached the pass mark" in page and "retake" in page


def test_a_learner_below_the_mark_can_still_raise_the_score(taker):
    taker.finish(first=("a",))
    before = taker.enrollment
    assert before.score == 40 and not before.passed_at
    assert taker.answer(taker.draft.question, ["b"])["passed"]
    after = taker.enrollment
    assert after.score == 100 and after.passed_at and after.completed_at == before.completed_at


def test_attempts_run_out_and_every_one_is_kept(taker):
    d = taker.draft
    taker.see(d.first)
    reply = taker.answer(d.question, ["a"])
    assert reply["left"] == 1 and reply["left_text"] == "1 attempt left"
    assert taker.answer(d.question, ["c"])["left"] == 0
    assert taker.answer(d.question, ["b"], status=409)["error"] == "no_attempts"
    assert list(Attempt.objects.values_list("number", "answer", "passed")) == [(1, ["a"], False), (2, ["c"], False)]
    with pytest.raises(ValueError):
        Attempt.objects.first().save()


def test_a_passed_question_is_settled(taker):
    taker.see(taker.draft.first)
    taker.answer(taker.draft.question, ["b"])
    assert taker.answer(taker.draft.question, ["a"], status=409)["error"] == "already_passed"
    assert Attempt.objects.count() == 1


def test_the_page_comes_back_as_it_was_left(taker):
    d = taker.draft
    fresh = taker.see(d.first)
    assert "HIDDEN" not in fresh and 'data-state="{' not in fresh
    taker.answer(d.question, ["a"])
    page = taker.see(d.first)
    assert "HIDDEN-a" in page and "HIDDEN-WHY" in page and "HIDDEN-b" not in page  # only what they chose
    taker.see(d.second)
    taker.answer(d.checklist, ["two"])
    assert "ticked" in taker.see(d.second)


def test_junk_is_refused(taker):
    d = taker.draft
    taker.see(d.first)
    for block, value in ((d.question, []), (d.question, "b"), (d.question, ["zzz"]), (d.question, ["a", "b"]), (d.confirm, "yes")):
        assert taker.answer(block, value, status=400)["error"] == "answer"
    taker.answer(d.text, ["b"], status=404)
    taker.answer(None, None, status=404)
    taker.answer(d.checklist, ["nope", "one"])
    assert ActivityRecord.objects.get(block_id=d.checklist).state == {"ticked": ["one"]}
    assert taker.client.post(taker.url("answer"), "[]", content_type="application/json").status_code == 400
    assert not Attempt.objects.exists()


def test_answering_needs_a_started_course(taker):
    taker.answer(taker.draft.question, ["b"], status=404)


def test_the_pass_mark_is_compared_without_rounding(author, client, learner):
    d = Draft(author)
    d.change(d.question, {"prompt": "q", "options": options("b"), "points": 2})
    d.change(d.other, {"mode": "multiple", "prompt": "q", "options": options("a", "c"), "points": 1})
    d.do("course.update", revision=1, data={"title": "T", "goal": "G", "language": "en", "pass_mark": 67})
    d.publish()
    d.open()
    taker = Taker(client, learner, d)
    taker.finish(second=("a",))
    assert taker.enrollment.score == 66 and not taker.enrollment.passed_at  # 66.67 is below 67


def test_optional_questions_neither_block_nor_count(author, client, learner):
    d = Draft(author)
    d.change(d.other, {"mode": "multiple", "prompt": "q", "options": options("a", "c"), "points": 50, "required": False})
    d.publish()
    d.open()
    taker = Taker(client, learner, d)
    taker.see(d.first)
    taker.answer(d.question, ["b"])
    taker.see(d.second)
    taker.answer(d.checklist, ["one", "two"])
    taker.answer(d.confirm, True)
    assert taker.enrollment.score == 100 and taker.enrollment.passed_at


def test_a_course_without_questions_is_passed_by_completing_it(author, client, learner):
    d = Draft(author)
    for pk in (d.question, d.other):
        d.do("block.delete", id=pk)
    d.publish()
    d.open()
    taker = Taker(client, learner, d)
    taker.see(d.first)
    taker.see(d.second)
    taker.answer(d.checklist, ["one", "two"])
    taker.answer(d.confirm, True)
    assert taker.enrollment.passed_at and taker.enrollment.score is None
    assert "completed the course" in taker.client.get(taker.url("summary")).content.decode()


# ---- Versions -----------------------------------------------------------------------------------------------------------

def test_a_new_version_changes_nothing_for_people_who_began(taker, client):
    d = taker.draft
    taker.see(d.first)
    d.change(d.text, {"html": "<p>Rewritten</p>"})
    d.publish()
    assert taker.enrollment.version.number == 1 and "Body" in taker.see(d.first)
    newcomer = Taker(client, person("newcomer"), d)
    assert "Rewritten" in newcomer.see(d.first) and newcomer.enrollment.version.number == 2


def test_moving_keeps_work_on_unchanged_content_only(taker):
    d = taker.draft
    taker.see(d.first)
    taker.answer(d.question, ["a"])
    taker.see(d.second)
    taker.answer(d.other, ["a", "c"])
    d.change(d.question, {"prompt": "Reworded", "options": options("b"), "points": 3, "attempts": 2})
    d.publish()
    assert learning.opening_state(d.course)["behind"] == 1
    learning.move_learners(manager(), d.course.pk)
    moved = taker.enrollment
    assert moved.version.number == 2 and moved.moved and learning.opening_state(d.course)["behind"] == 0
    standing = learning.Standing(moved.version.snapshot, moved)
    assert standing.states[d.first] == "empty"  # its content changed, so it has to be opened again
    assert standing.earned == 2  # the untouched question still counts
    assert "has been updated" in taker.client.get(taker.url("course")).content.decode()
    taker.see(d.first)
    assert "has been updated" not in taker.client.get(taker.url("course")).content.decode()
    assert taker.answer(d.question, ["c"])["left"] == 1  # attempts on the old wording are not held against them
    assert list(Attempt.objects.filter(block_id=d.question).values_list("number", "version__number")) == [(1, 1), (2, 2)]


def test_moving_never_touches_a_completed_course(taker):
    taker.finish()
    before = taker.enrollment
    taker.draft.change(taker.draft.text, {"html": "<p>Later</p>"})
    taker.draft.publish()
    learning.move_learners(manager(), taker.draft.course.pk)
    after = taker.enrollment
    assert (after.version_id, after.completed_at, after.score, after.passed_at) == (before.version_id, before.completed_at, before.score, before.passed_at)
    assert "Body" in taker.see(taker.draft.first)


def test_a_link_to_a_lesson_the_version_does_not_have_goes_to_the_cover(taker):
    extra = taker.draft.lesson("Not published")
    response = taker.client.get(taker.url("lesson", extra))
    assert response.status_code == 302 and response.url == taker.url("course")


# ---- Home and files ---------------------------------------------------------------------------------------------------

def test_home_is_ordered_by_what_to_do_next(taker):
    today = timezone.localdate()
    Assignment.objects.update(required=True, due_on=today - datetime.timedelta(days=1))  # a date that has passed
    page = taker.client.get(reverse("learn:home"), HTTP_ACCEPT_LANGUAGE="en")
    # Nothing begun: the required course due first becomes the one thing to start, with its date and why it is theirs
    focus = page.context["focus"]
    assert focus["late"] and focus["required"] and focus["why"] and focus["go"] in ("Start the course", "ابدأ الدورة")
    assert not page.context["required"] and not page.context["optional"]
    taker.see(taker.draft.first)
    page = taker.client.get(reverse("learn:home"))
    assert page.context["focus"]["resume"] == "First" and not page.context["optional"]
    taker.finish()
    page = taker.client.get(reverse("learn:home"))
    assert page.context["focus"] is None and len(page.context["done"]) == 1
    services.set_archived(taker.draft.author, taker.draft.course.pk, True)
    assert len(taker.client.get(reverse("learn:home")).context["done"]) == 1  # a result outlives the course


def test_only_files_used_by_the_learners_version_are_served(taker):
    used, stray = (Asset.objects.create(course=taker.draft.course, kind="file", name="a.pdf", content_type="application/pdf", size=1, content=b"x")
                   for _ in range(2))
    taker.draft.block(taker.draft.first, "file", {"asset": str(used.pk), "label": ""})
    assert taker.client.get(taker.url("asset", used.pk)).status_code == 404  # still only in the draft
    taker.draft.publish()
    assert taker.client.get(taker.url("asset", used.pk)).status_code == 200
    assert taker.client.get(taker.url("asset", stray.pk)).status_code == 404
    assert taker.client.get(reverse("studio:asset", args=[used.pk])).status_code == 403  # the Studio's own address stays closed


def test_one_learner_cannot_see_anothers_work(taker, client):
    taker.see(taker.draft.first)
    taker.answer(taker.draft.question, ["a"])
    other = Taker(client, person("other"), taker.draft)
    assert "HIDDEN" not in other.see(taker.draft.first)
    assert Assignment.objects.count() == 1 and Enrollment.objects.count() == 2


def test_answers_are_rate_limited(taker, monkeypatch):
    from apps.core import ratelimit
    from apps.courses import learn_views

    monkeypatch.setattr(learn_views, "ANSWERS", ratelimit.Limit(2, 60))
    taker.see(taker.draft.second)
    taker.answer(taker.draft.checklist, ["one"])
    taker.answer(taker.draft.checklist, ["two"])
    assert taker.answer(taker.draft.checklist, [], status=429)["error"] == "too_fast"
