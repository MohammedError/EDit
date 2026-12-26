"""What employees do with a published course: who may take it, what is kept, and when it counts as completed or passed.

Rules (docs/academy/02-product-architecture.md):
- An enrolment stays on the version it began with. Moving it to a newer one is an explicit decision, never a side effect.
- Everything kept is tied to the exact content it was about (`content` is a fingerprint). After a move, work on
  unchanged content still counts and work on changed content does not, and nothing is ever rewritten or deleted.
- Opened, done, completed and passed are four different facts, stored separately.
"""

import datetime
import hashlib
import json

from django.db import transaction
from django.db.models import F, OuterRef, Q, Subquery, Sum
from django.utils import timezone

from apps.core import audit
from apps.people.models import Branch, Department, Employee, EmployeeGroup

from . import audience, blocks, language
from .models import (
    ActivityRecord, Assignment, AssignmentMember, Attempt, AttemptGrant, Course, CourseVersion, Enrollment, LessonVisit,
)
from .services import CourseError, locked

UNITS = {"departments": Department, "branches": Branch, "groups": EmployeeGroup}


# ---- Who ---------------------------------------------------------------------------------------------------------

def employee_for(user):
    """The active roster entry behind an account. An account is matched by address only while the entry has none."""
    if not user.is_authenticated or not user.is_active:
        return None
    found = Employee.objects.filter(Q(user=user) | Q(user=None, email__iexact=user.email)).order_by(F("user").asc(nulls_last=True))
    return _current(found).first()


def _current(employees):
    return employees.filter(employment_status=Employee.EmploymentStatus.ACTIVE).exclude(
        account_status=Employee.AccountStatus.DISABLED)


def live_assignments():
    return Assignment.objects.filter(ended_at=None, course__archived_at=None)


def reached(course):
    """Everyone a course is assigned to right now, through any assignment that has not ended."""
    return _current(Employee.objects.filter(
        source__in=Employee.ACADEMY_SOURCES, course_assignments__assignment__in=live_assignments().filter(course=course),
        course_assignments__removed_at=None)).distinct()


class Reach:
    """A course as it stands for messages and overviews: who it is assigned to now and the date that matters (the
    earliest due date among its live required assignments)."""

    def __init__(self, course):
        self.course, self.course_id = course, course.pk
        dates = live_assignments().filter(course=course, required=True).exclude(due_on=None).values_list("due_on", flat=True)
        self.due_on = min(dates, default=None)
        self.people = reached(course)


def reach_of(course_id):
    """The Reach of a course with at least one live assignment, else None."""
    from .models import Course

    course = Course.objects.filter(pk=course_id, archived_at=None, assignments__ended_at=None).distinct().first()
    return Reach(course) if course else None


def assigned_courses():
    from .models import Course

    return Course.objects.filter(archived_at=None, assignments__ended_at=None).distinct()


def join_matching(employee):
    """Add this person to live assignments whose rule they match now and that keep adding newcomers. Each addition is
    a member row with its own date and reason; someone taken off an assignment is never put back."""
    from . import assigning

    fresh = live_assignments().filter(keep_adding=True).exclude(members__employee=employee).select_related("version")
    for assignment in fresh:
        if audience.matching(assignment.rule).filter(pk=employee.pk).exists():
            snap = assignment.version.snapshot
            assigning.add_people(assignment, Employee.objects.filter(pk=employee.pk), language.ready_in(snap), snap["course"]["language"])


def memberships(employee):
    """The live assignments that reach this person, newest first."""
    if employee.source not in Employee.ACADEMY_SOURCES:
        return AssignmentMember.objects.none()
    join_matching(employee)
    return AssignmentMember.objects.filter(employee=employee, removed_at=None, assignment__in=live_assignments()).select_related(
        "assignment__version", "assignment__course").order_by("-assignment__created_at")


def due_of(rows):
    """The date that matters for someone with several assignments of one course: the earliest required one."""
    dates = [m.assignment.due_on for m in rows if m.assignment.required and m.assignment.due_on]
    return min(dates) if dates else None


# ---- What a learner has done ---------------------------------------------------------------------------------------

def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:32]


# What only explains an answer once it is settled (the painted cue) does not change what was asked or read, so adding
# or rewording it keeps every learner's work when they move to the new version. Data without it prints as it always did.
# The same holds for whether the learner may practise the order of numbered steps (docs/academy/experience-research.md).
# Whether a paragraph waits for the answer before it (a reveal) changes when it is read, not what is read.
NOT_ASKED = {"question": ("cue",), "steps": ("practice",), "text": ("reveal",), "notice": ("reveal",)}


def _asked(block):
    drop = NOT_ASKED.get(block["kind"], ())
    return {k: v for k, v in block["data"].items() if k not in drop} if drop else block["data"]


def block_print(block):
    return fingerprint([block["kind"], _asked(block)])


def lesson_print(lesson):
    return fingerprint([[b["id"], b["kind"], _asked(b)] for b in lesson["blocks"]])


def lessons_of(snap):
    return [lesson for module in snap["modules"] for lesson in module["lessons"]]


class Standing:
    """Where an enrolment stands, worked out from the version's content and the stored records."""

    def __init__(self, snap, enrollment=None):
        visits, records = set(), {}
        if enrollment is not None:
            visits = {(str(pk), content) for pk, content in enrollment.visits.values_list("lesson_id", "content")}
            records = {(str(r.block_id), r.content): r for r in enrollment.records.all()}
        self.states, self.left, self.records = {}, [], {}
        self.earned = self.points = 0
        for lesson in lessons_of(snap):
            opened = bool(visits) and (lesson["id"], lesson_print(lesson)) in visits
            missing = [] if opened else [{"code": "lesson", "lesson": lesson, "block": None}]
            for block in lesson["blocks"]:
                if block["kind"] not in blocks.ACTIVITY_KINDS:
                    continue
                record = records.get((block["id"], block_print(block))) if records else None
                self.records[block["id"]] = record
                if not block["data"]["required"]:
                    continue
                if record is None or record.done_at is None:
                    missing.append({"code": block["kind"], "lesson": lesson, "block": block})
                if block["kind"] == "question":
                    self.points += block["data"]["points"]
                    self.earned += block["data"]["points"] if record and record.passed_at else 0
            self.states[lesson["id"]] = "ready" if not missing else "partial" if opened else "empty"
            self.left += missing
        self.total = len(self.states)
        self.done = sum(1 for s in self.states.values() if s == "ready")
        self.complete = self.total > 0 and not self.left
        mark = snap["course"]["pass_mark"]
        self.scored = mark is not None  # practice questions (no pass mark) never decide the result
        # Compared without rounding; the shown score is rounded down so it never claims a mark that was not reached.
        self.score = self.earned * 100 // self.points if self.points and self.scored else None
        self.reached_mark = not self.points or not self.scored or self.earned * 100 >= mark * self.points
        self.resume = next((x for x in lessons_of(snap) if self.states[x["id"]] != "ready"), None)

    @property
    def passed(self):
        return self.complete and self.reached_mark


# Presence (docs/academy/experience/decisions.md, D4): how many colleagues are learning, never who. A number is said
# only when it cannot point at anyone: at least PRESENCE_MIN colleagues were learning AND at least PRESENCE_MIN who could
# have been were not, so "all of them", "all but one" or "only two" is never said. With fewer than 2 x PRESENCE_MIN
# colleagues (eleven people with the one asking) nothing is said at all. The person asking is never counted.
PRESENCE_MIN = 5


def colleagues(employee=None):
    """Everyone a count can include: current employees with an active academy account, never `employee` themselves.
    People who could not have been learning (former, disabled, switched off, public sign-ups) are left out on both
    sides, so they never pad the group of people not learning."""
    found = _current(Employee.objects.filter(source__in=Employee.ACADEMY_SOURCES, user__is_active=True))
    return found.exclude(pk=employee.pk) if employee is not None else found


def safe_count(active, pool):
    """`active` out of `pool` when neither those counted nor the rest are fewer than PRESENCE_MIN, otherwise None."""
    return active if active >= PRESENCE_MIN and pool - active >= PRESENCE_MIN else None


def presence(employee, course_id=None, days=7):
    """How many colleagues opened a lesson or answered a question in the last `days`, or None when that number or
    its complement could point at people (safe_count). Counts only: no names, no times, no online status."""
    since = timezone.now() - datetime.timedelta(days=days)
    visits = LessonVisit.objects.filter(opened_at__gte=since)
    answers = Attempt.objects.filter(created_at__gte=since)
    if course_id is not None:
        visits, answers = visits.filter(enrollment__course_id=course_id), answers.filter(enrollment__course_id=course_id)
    pool = set(colleagues(employee).values_list("pk", flat=True))
    people = set(visits.values_list("enrollment__employee_id", flat=True)) | set(answers.values_list("enrollment__employee_id", flat=True))
    return safe_count(len(people & pool), len(pool))


def retryable(snap, enrollment, standing):
    """Questions not yet passed that still have attempts, for someone who finished below the pass mark. A retake that
    has not opened yet is listed too, marked "later"."""
    found = []
    for lesson in lessons_of(snap):
        for block in lesson["blocks"]:
            record = standing.records.get(block["id"])
            if block["kind"] == "question" and block["data"]["required"] and record and not record.passed_at:
                if attempts_left(enrollment, block) != 0:
                    found.append({"lesson": lesson, "block": block})
                elif retake_pending(enrollment, block) == "later":
                    found.append({"lesson": lesson, "block": block, "code": "later"})
    return found


# The retake (docs/academy/production/retakes.md). Once every single-attempt scored question has had its attempt, a
# learner below the pass mark who is within one question of it may take each such question they missed once more,
# RETAKE_AFTER its attempt. Further from the mark there is no retake: a wrong answer rules its option out, so a retake
# is a coin flip between the other two, and open to everyone it would let a pure guesser pass about one time in three
# (found on 24 December 2026). Near the mark it stays under the guessing limit, and it serves the person a single slip
# kept from passing. Until that is settled the explanation of a missed question stays hidden, so it cannot give the
# answer away before a retake. Questions with more than one attempt keep their attempts as they are, and an attempt an
# administrator granted replaces the retake.
RETAKE_AFTER = datetime.timedelta(days=3)


def _counts(enrollment, block):
    about = {"block_id": block["id"], "content": block_print(block)}
    extra = enrollment.grants.filter(**about).aggregate(n=Sum("extra"))["n"] or 0
    return about, extra, enrollment.attempts.filter(**about).count()


def _single(block):
    return block["kind"] == "question" and block["data"]["required"] and block["data"]["attempts"] == 1


def _unused_retake(enrollment, block):
    """The moment this missed question's retake would open, if it still has one to use (before any rule about the mark)."""
    about, extra, made = _counts(enrollment, block)
    if not _single(block) or extra or made != 1:
        return None
    last = enrollment.attempts.filter(**about).order_by("-number").first()
    return None if last is None or last.passed else last.created_at + RETAKE_AFTER


def _assessment(enrollment):
    """("open" while some single-attempt scored question still waits for its attempt, else "near" or "far"), and None
    when retakes do not apply (no pass mark, the course is passed, or it has no such question)."""
    snap = enrollment.version.snapshot
    mark = snap["course"]["pass_mark"]
    singles = [b for x in lessons_of(snap) for b in x["blocks"] if _single(b)]
    if mark is None or enrollment.passed_at or not singles:
        return None
    standing = Standing(snap, enrollment)
    if any(not (standing.records.get(b["id"]) and standing.records[b["id"]].done_at) for b in singles):
        return "open"
    missed = [b["data"]["points"] for b in singles if _unused_retake(enrollment, b) is not None]
    near = bool(missed) and (standing.earned + max(missed)) * 100 >= mark * standing.points
    return "near" if near else "far"


def _retake(enrollment, block, about, extra, made):
    """When this question's retake opens, if it has one still to use; None otherwise."""
    opens = _unused_retake(enrollment, block)
    if opens is None or _assessment(enrollment) != "near":
        return None
    return opens


def attempts_left(enrollment, block):
    limit = block["data"]["attempts"]
    if not limit:
        return None
    about, extra, made = _counts(enrollment, block)
    left = max(0, limit + extra - made)
    if not left:
        opens = _retake(enrollment, block, about, extra, made)
        if opens is not None and opens <= timezone.now():
            left = 1
    return left


def retake_pending(enrollment, block):
    """None when the question has no retake to come; "undecided" while the other single-attempt questions still wait
    for their attempt; else whether the retake is still waiting ("later") or open ("now")."""
    if not block["data"]["attempts"]:
        return None
    about, extra, made = _counts(enrollment, block)
    if block["data"]["attempts"] + extra - made > 0:
        return None
    opens = _unused_retake(enrollment, block)
    if opens is None:
        return None
    standing = _assessment(enrollment)
    if standing == "open":
        return "undecided"
    if standing != "near":
        return None
    return "now" if opens <= timezone.now() else "later"


def _hold_back(enrollment, block, shown):
    """While a retake is to come, a wrong answer shows its verdict and what was said about the chosen option, not the
    explanation that gives the right one away.

    The painted cue (the words of the situation that decide it) is a hint as much as a lesson, so a scored question
    shows it only once it is settled: passed, or no attempt left. A practice question shows it after every answer."""
    if shown.get("passed"):
        return shown
    if block["data"]["required"] and shown.get("left") != 0:
        shown = {**shown, "cue": []}
    pending = retake_pending(enrollment, block)
    if pending:
        shown = {**shown, "explanation": "", "cue": [], "retake": pending}
    return shown


def _settle(enrollment):
    """Record completion and the result once they are reached. Dates are set once and never move."""
    standing = Standing(enrollment.version.snapshot, enrollment)
    now, changed = timezone.now(), ["last_activity_at"]
    enrollment.last_activity_at = now
    if enrollment.score != standing.score:
        enrollment.score = standing.score
        changed.append("score")
    if standing.complete and not enrollment.completed_at:
        enrollment.completed_at = now
        changed.append("completed_at")
        audit.record("course.completed", actor=enrollment.employee.user, target=enrollment.course,
                     details={"version": enrollment.version.number, "score": standing.score})
    if standing.passed and not enrollment.passed_at:
        enrollment.passed_at = now
        changed.append("passed_at")
    enrollment.save(update_fields=changed)
    if "passed_at" in changed:
        _award(enrollment)
    return standing


def _award(enrollment):
    """Issue the certificate and send it, once, when a course that gives one is passed."""
    from . import certificates

    certificate = certificates.issue(enrollment)
    if certificate:
        send_certificate(certificate)


def send_certificate(certificate):
    from apps.outbox import service
    from apps.outbox.models import OutboundEmail

    employee = certificate.enrollment.employee
    service.enqueue(OutboundEmail.Kind.COURSE_PASSED, to_email=employee.email, language=employee.preferred_language, person=employee,
                    idempotency_key=f"course-passed:{certificate.public_id}", options={"certificate": certificate.public_id})


# ---- Taking a course ----------------------------------------------------------------------------------------------

def find(employee, course_id):
    """(course version, enrolment or None) for a course this person may open now, else a 404. Someone who has not
    begun reaches a course only through an assignment."""
    enrollment = Enrollment.objects.select_related("version", "course", "employee__user", "assignment").filter(
        employee=employee, course_id=course_id).first()
    if enrollment:
        return enrollment.version, enrollment
    member = memberships(employee).filter(assignment__course_id=course_id).first()
    if member is None and not library().filter(pk=course_id).exists():
        raise CourseError("not_found", 404)
    # Someone who has not begun takes the newest published version; people who began stay on theirs.
    return CourseVersion.objects.select_related("course").filter(course_id=course_id).first(), None


def wanted(employee):
    """The language someone wants to read a course they have not begun in: the interface they are using now when the
    page set it (learn_views.learner_page), else the one saved on their record. Never saved from here."""
    return getattr(employee, "reading_now", None) or employee.preferred_language


def reading(employee, version, enrollment):
    """The language this person reads this version in: the one on their enrolment, else what their assignment gave
    them, else their own when it is ready, else the course's first."""
    snap = version.snapshot
    if enrollment and enrollment.language:
        return language.reading_language(snap, enrollment.language)
    member = memberships(employee).filter(assignment__version=version).first()
    return language.reading_language(snap, member.language if member else wanted(employee))


def seen(employee, version, enrollment):
    """The version's snapshot in the language this person reads it in."""
    return language.snapshot_in(version.snapshot, reading(employee, version, enrollment))


@transaction.atomic
def choose_language(employee, course_id, code):
    """A learner switches the language they read a course in, among those the version is ready in."""
    version, enrollment = find(employee, course_id)
    if code not in language.ready_in(version.snapshot):
        raise CourseError("not_found", 404)
    if enrollment is not None:
        Enrollment.objects.filter(pk=enrollment.pk).update(language=code)
    return code


@transaction.atomic
def open_lesson(employee, course_id, lesson_id):
    """Start the course if needed and note that the lesson was opened. Returns None when the lesson is not in it."""
    version, enrollment = find(employee, course_id)
    lesson = next((x for x in lessons_of(version.snapshot) if x["id"] == str(lesson_id)), None)
    if lesson is None:
        return None
    if enrollment is None:
        member = memberships(employee).filter(assignment__course_id=course_id).first()
        enrollment, created = Enrollment.objects.get_or_create(employee=employee, course_id=course_id, defaults={
            "version": version, "assignment": member.assignment if member else None,
            "language": language.reading_language(version.snapshot, member.language if member else wanted(employee))})
        if created:
            audit.record("course.started", actor=employee.user, target=version.course, details={"version": version.number})
    enrollment = _hold(enrollment.pk)
    _, fresh = LessonVisit.objects.get_or_create(enrollment=enrollment, lesson_id=lesson["id"], content=lesson_print(lesson))
    if enrollment.moved:
        enrollment.moved = False
        enrollment.save(update_fields=["moved"])
    if fresh:
        _settle(enrollment)
    else:  # reading again is activity too: it ends the welcome back and orders the home by what was last touched
        Enrollment.objects.filter(pk=enrollment.pk).update(last_activity_at=timezone.now())
    enrollment.first_visit = fresh
    return enrollment


def library():
    """Courses open for anyone to enrol in: opened by the Administrator, published at least once, not archived."""
    return Course.objects.filter(library_since__isnull=False, archived_at=None, versions__isnull=False).distinct()


@transaction.atomic
def enrol(employee, course_id):
    """Enrol this person in a course they may take. Enrolling twice is the same enrolment; nothing is completed by it."""
    version, enrollment = find(employee, course_id)
    if enrollment is not None:
        return enrollment, False
    member = memberships(employee).filter(assignment__course_id=course_id).first()
    enrollment, created = Enrollment.objects.get_or_create(employee=employee, course_id=course_id, defaults={
        "version": version, "assignment": member.assignment if member else None,
        "language": language.reading_language(version.snapshot, member.language if member else wanted(employee))})
    if created:
        audit.record("course.enrolled", actor=employee.user, target=version.course, details={"version": version.number, "self": member is None})
    return enrollment, created


@transaction.atomic
def set_library(user, course_id, open_it, request=None):
    """Open or close a published course in the library. Closing never touches people already enrolled."""
    if not user.is_superuser:
        raise CourseError("forbidden", 403)
    course = Course.objects.select_for_update().filter(pk=course_id, archived_at=None).first()
    if course is None or not course.versions.exists():
        raise CourseError("not_found", 404)
    course.library_since, course.library_by = (timezone.now(), user) if open_it else (None, None)
    course.save(update_fields=["library_since", "library_by"])
    audit.record("course.library_opened" if open_it else "course.library_closed", request=request, actor=user, target=course)
    return course


def _hold(pk):
    # `of` keeps PostgreSQL from locking the shared version and course rows along with the enrolment.
    return Enrollment.objects.select_for_update(of=("self",)).select_related("version", "course", "employee__user").get(pk=pk)


@transaction.atomic
def respond(employee, course_id, block_id, answer):
    """Store one answer, tick list or confirmation, and say what the page should show."""
    _, enrollment = find(employee, course_id)
    if enrollment is None:
        raise CourseError("not_found", 404)
    enrollment = _hold(enrollment.pk)
    block = next((b for x in lessons_of(enrollment.version.snapshot) for b in x["blocks"]
                  if b["id"] == block_id and b["kind"] in blocks.ACTIVITY_KINDS), None)
    if block is None:
        raise CourseError("not_found", 404)
    content = block_print(block)
    record, _ = ActivityRecord.objects.get_or_create(enrollment=enrollment, block_id=block["id"], content=content,
                                                     defaults={"kind": block["kind"]})
    reply = {}
    if block["kind"] == "question":
        reply = _attempt(enrollment, block, content, record, answer, in_words(enrollment, block))
    elif block["kind"] == "checklist":
        keys = [i["key"] for i in block["data"]["items"]]
        ticked = [k for k in keys if isinstance(answer, list) and k in answer]
        record.state = {"ticked": ticked}
        if len(ticked) == len(keys):
            record.done_at = record.done_at or timezone.now()
        elif not enrollment.completed_at:
            record.done_at = None
        record.save(update_fields=["state", "done_at"])
    else:
        if answer is not True:
            raise CourseError("answer")
        record.done_at = record.done_at or timezone.now()
        record.save(update_fields=["done_at"])
    standing = _settle(enrollment)
    if block["kind"] == "question":
        reply = _hold_back(enrollment, block, reply)  # after settling: passing the course ends the retake
    return {**reply, "done": standing.done, "total": standing.total, "complete": enrollment.completed_at is not None}


def in_words(enrollment, block):
    """The block's data in the learner's language (same structure, so marking is identical; only the words differ)."""
    snap = enrollment.version.snapshot
    code = language.reading_language(snap, enrollment.language or snap["course"]["language"])
    if code == snap["course"]["language"]:
        return block["data"]
    return language.view(block["kind"], block["data"], (block.get("texts") or {}).get(code, {}))


def _attempt(enrollment, block, content, record, answer, words=None):
    if record.passed_at:
        raise CourseError("already_passed", 409)
    left = attempts_left(enrollment, block)
    if left == 0:
        raise CourseError("no_attempts", 409)
    try:
        result = blocks.mark(words or block["data"], answer)
    except blocks.InvalidAnswer:
        raise CourseError("answer") from None
    number = enrollment.attempts.filter(block_id=block["id"]).count() + 1
    Attempt.objects.create(enrollment=enrollment, version=enrollment.version, block_id=block["id"], content=content, number=number,
                           answer=sorted(set(answer)), passed=result["passed"], score=result["score"], points=result["points"])
    now = timezone.now()
    record.done_at = record.done_at or now
    if result["passed"]:
        record.passed_at = now
    record.save(update_fields=["done_at", "passed_at"])
    return {**result, "left": None if left is None else left - 1}


def saved_state(enrollment, block, record):
    """What the learner's page shows for an activity when it is opened again."""
    if record is None:
        return None
    if block["kind"] == "checklist":
        return {"ticked": record.state.get("ticked", [])}
    if block["kind"] == "acknowledgment":
        return {"done": record.done_at is not None}
    last = enrollment.attempts.filter(block_id=block["id"], content=record.content).order_by("-number").first()
    if last is None:
        return None
    shown = {"answer": last.answer, **blocks.mark(in_words(enrollment, block), last.answer), "left": attempts_left(enrollment, block)}
    return _hold_back(enrollment, block, shown)


def uses_asset(snap, asset_id):
    return any(b["data"].get("asset") == str(asset_id) for x in lessons_of(snap) for b in x["blocks"])


def courses_of(employee):
    """The employee's own list: what they began, then what has been assigned to them and not begun yet. `mine` maps each
    course to the assignments that reach them (required or not, by when, why), newest first."""
    # An archived course leaves the list, except for people who completed it: a result outlives the course.
    begun = list(Enrollment.objects.filter(employee=employee).exclude(course__archived_at__isnull=False, completed_at=None)
                 .select_related("version", "course", "assignment").order_by("-last_activity_at"))
    mine = {}
    for member in memberships(employee):
        mine.setdefault(member.assignment.course_id, []).append(member)
    started = {e.course_id for e in begun}
    waiting = [rows[0].assignment.version for course_id, rows in mine.items() if course_id not in started]
    return begun, waiting, mine


# ---- What an author may see about who takes their course: counts, never who ------------------------------------------

def opening_state(course):
    latest = course.versions.defer("snapshot").first()
    if latest is None:
        return None
    live = live_assignments().filter(course=course)
    begun = course.enrollments.all()
    reach = reached(course)
    return {
        "open": live.exists(), "assignments": live.count(), "reach": reach.count(), "library": bool(course.library_since),
        "required": reach.filter(course_assignments__assignment__in=live.filter(required=True)).distinct().count(),
        "started": begun.count(), "completed": begun.exclude(completed_at=None).count(),
        "passed": begun.exclude(passed_at=None).count(), "latest": latest.number,
        "behind": begun.filter(completed_at=None, version__number__lt=latest.number).count(),
    }


def may_manage(user, course_id):
    """A published, unarchived course, for someone allowed to assign courses (authors are not)."""
    from .models import Course

    if not user.has_perm("courses.assign_course"):
        raise CourseError("assign_denied", 403)
    course = Course.objects.select_for_update().filter(pk=course_id).first()
    if course is None:
        raise CourseError("not_found", 404)
    if course.archived_at:
        raise CourseError("archived", 409)
    if not course.versions.exists():
        raise CourseError("not_published", 409)
    return course


@transaction.atomic
def grant_attempt(user, enrollment, block_id, request=None):
    """One more attempt at a question a learner has used up."""
    enrollment = _hold(enrollment.pk)
    block = next((b for x in lessons_of(enrollment.version.snapshot) for b in x["blocks"]
                  if b["id"] == str(block_id) and b["kind"] == "question"), None)
    if block is None or attempts_left(enrollment, block) != 0:
        raise CourseError("not_found", 404)
    AttemptGrant.objects.create(enrollment=enrollment, block_id=block["id"], content=block_print(block), granted_by=user)
    audit.record("course.attempt_granted", request=request, actor=user, target=enrollment.course,
                 details={"employee": enrollment.employee_id, "question": block["id"]})


@transaction.atomic
def move_learners(user, course_id, request=None):
    """Bring everyone who has not completed the course to its newest version. Completed results are never touched."""
    course = may_manage(user, course_id)
    latest = course.versions.first()
    behind = Enrollment.objects.select_for_update(of=("self",)).filter(
        course=course, completed_at=None, version__number__lt=latest.number).values_list("pk", flat=True)
    moved = 0
    for pk in list(behind):
        enrollment = _hold(pk)
        enrollment.version, enrollment.moved = latest, True
        if enrollment.language not in language.ready_in(latest.snapshot):
            enrollment.language = latest.snapshot["course"]["language"]
        enrollment.save(update_fields=["version", "moved", "language"])
        active = enrollment.last_activity_at
        _settle(enrollment)
        Enrollment.objects.filter(pk=pk).update(last_activity_at=active)  # a move is not the learner's activity
        moved += 1
    if moved:
        audit.record("course.learners_moved", request=request, actor=user, target=course,
                     details={"version": latest.number, "learners": moved})
    return course
