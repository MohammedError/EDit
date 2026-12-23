"""Fill the new fields from what already exists, and record each course opening as an assignment.

Nothing is deleted or rewritten: CourseOpening rows stay as they were (the code no longer reads them), and every
enrolment keeps its version and its results.
"""

from django.db import migrations


def forward(apps, schema_editor):
    Course = apps.get_model("courses", "Course")
    Enrollment = apps.get_model("courses", "Enrollment")
    CourseOpening = apps.get_model("courses", "CourseOpening")
    CourseVersion = apps.get_model("courses", "CourseVersion")
    Assignment = apps.get_model("courses", "Assignment")
    AssignmentMember = apps.get_model("courses", "AssignmentMember")
    Employee = apps.get_model("people", "Employee")

    for course in Course.objects.all():
        course.languages = [course.language]
        # Before this, a course with questions could not be published without a pass mark: that meant "scored".
        course.scored = True if course.pass_mark is not None else None
        course.save(update_fields=["languages", "scored"])

    for enrollment in Enrollment.objects.select_related("course").filter(language=""):
        enrollment.language = enrollment.course.language
        enrollment.save(update_fields=["language"])

    for opening in CourseOpening.objects.select_related("course"):
        version = CourseVersion.objects.filter(course=opening.course).order_by("-number").first()
        if version is None:
            continue
        rule = {"everyone": opening.scope == "all"}
        staff = Employee.objects.filter(source="roster", employment_status="active").exclude(account_status="disabled")
        labels = []
        if opening.scope in ("departments", "branches", "groups"):
            units = list(getattr(opening, opening.scope).all())
            rule[opening.scope] = [u.pk for u in units]
            field = {"departments": "department__in", "branches": "branch__in", "groups": "groups__in"}[opening.scope]
            staff = staff.filter(**{field: units}).distinct()
            labels = [u.name for u in units]
        assignment = Assignment.objects.create(
            course=opening.course, version=version, required=opening.due_on is not None, rule=rule,
            due_on=opening.due_on, created_by_id=opening.opened_by_id, language_policy="fallback",
            ended_at=opening.closed_at, ended_by_id=opening.opened_by_id if opening.closed_at else None)
        Assignment.objects.filter(pk=assignment.pk).update(created_at=opening.opened_at)
        language = opening.course.language
        for person in staff:
            if opening.scope == "all":
                reason = [["everyone", ""]]
            else:
                mine = {"departments": [person.department_id], "branches": [person.branch_id],
                        "groups": list(person.groups.values_list("pk", flat=True))}[opening.scope]
                reason = [[opening.scope, u.name] for u in getattr(opening, opening.scope).all() if u.pk in mine]
            AssignmentMember.objects.create(assignment=assignment, employee=person, language=language, reason=reason)
        Enrollment.objects.filter(course=opening.course, assignment=None).update(assignment=assignment)


class Migration(migrations.Migration):
    dependencies = [("courses", "0005_academy_model"), ("people", "0004_academy_model")]
    operations = [migrations.RunPython(forward, migrations.RunPython.noop)]
