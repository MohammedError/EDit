"""Who a course is for, as a rule over the company's own units, and who that rule reaches today.

A rule is plain data, stored on the course (the audience its author has in mind) and on each assignment (the audience
actually chosen):

    {"everyone": false,
     "departments": [ids], "branches": [ids], "roles": [ids], "groups": [ids],   # within a kind: any of them
     "joined_within": 90,                                                        # days; only people with a start date
     "people": [ids], "except": [ids]}                                           # named people in, named people out

Across kinds the conditions all apply (marketing AND in this branch); within a kind any one is enough. Named people
are added whatever the units say, and `except` removes people whatever else matched. Only active roster staff are ever
reached: people who registered themselves on the public site are not company staff.
"""

import datetime

from django.db.models import Count, Q
from django.utils import timezone

from apps.people.models import Branch, Department, Employee, EmployeeGroup, JobRole

UNITS = {"departments": Department, "branches": Branch, "roles": JobRole, "groups": EmployeeGroup}
FIELD = {"departments": "department", "branches": "branch", "roles": "job_role", "groups": "groups"}
MAX_PEOPLE = 500  # named people in one rule


def staff():
    return Employee.objects.filter(source__in=Employee.ACADEMY_SOURCES, employment_status=Employee.EmploymentStatus.ACTIVE).exclude(
        account_status=Employee.AccountStatus.DISABLED)


def _ids(value, limit=None):
    rows = [x for x in value if type(x) is int and x > 0] if isinstance(value, list) else []
    return list(dict.fromkeys(rows))[:limit]


def clean(rule):
    """Keep only what a rule may hold. Unknown units are dropped later, when they are looked up."""
    rule = rule if isinstance(rule, dict) else {}
    found = {"everyone": rule.get("everyone") is True}
    for kind in UNITS:
        found[kind] = _ids(rule.get(kind), 200)
    days = rule.get("joined_within")
    found["joined_within"] = days if type(days) is int and 1 <= days <= 3650 else None
    found["people"] = _ids(rule.get("people"), MAX_PEOPLE)
    found["except"] = _ids(rule.get("except"), MAX_PEOPLE)
    return found


def is_empty(rule):
    rule = clean(rule)
    return not (rule["everyone"] or rule["people"] or rule["joined_within"] or any(rule[k] for k in UNITS))


def matching(rule):
    """The queryset of everyone the rule reaches."""
    rule = clean(rule)
    units = Q()
    chosen = False
    for kind in UNITS:
        if rule[kind]:
            units &= Q(**{f"{FIELD[kind]}__in": rule[kind]})
            chosen = True
    if rule["joined_within"]:
        units &= Q(hired_on__gte=timezone.localdate() - datetime.timedelta(days=rule["joined_within"]))
        chosen = True
    if rule["everyone"]:
        reach = Q() if not chosen else units
    else:
        reach = units if chosen else Q(pk__in=[])
    if rule["people"]:
        reach |= Q(pk__in=rule["people"])
    return staff().filter(reach).exclude(pk__in=rule["except"]).distinct()


def labels(rule):
    """{kind: {id: name}} for the units a rule names, as they are called today."""
    rule = clean(rule)
    return {kind: dict(UNITS[kind].objects.filter(pk__in=rule[kind]).values_list("pk", "name")) for kind in UNITS}


def reasons(rule, people):
    """Why each person is reached: {employee id: [[kind, label], ...]}, from the facts on their record only."""
    rule, names = clean(rule), labels(rule)
    named = set(rule["people"])
    found = {}
    for person in people:
        why = []
        for kind in ("departments", "branches", "roles"):
            pk = getattr(person, f"{FIELD[kind]}_id")
            if pk in names[kind]:
                why.append([kind, names[kind][pk]])
        for group in person.groups.all():
            if group.pk in names["groups"]:
                why.append(["groups", names["groups"][group.pk]])
        if rule["joined_within"] and person.hired_on:
            why.append(["joined", person.hired_on.isoformat()])
        if not why and rule["everyone"]:
            why.append(["everyone", ""])
        if person.pk in named:
            why.append(["named", ""])
        found[person.pk] = why
    return found


def breakdown(people, ready=None, fallback=False, first=None):
    """What a rule reaches, in numbers only (an author may see this; it names nobody):
    total, by language (with whether that language is ready), and the units represented."""
    people = people.order_by()
    by_language = dict(people.values_list("preferred_language").annotate(n=Count("pk", distinct=True)))
    total = people.count()
    languages = []
    for code, label in Employee.Language.choices:
        n = by_language.get(code, 0)
        if n:
            is_ready = ready is None or code in ready
            languages.append({"code": code, "label": str(label), "people": n, "ready": is_ready,
                              "gets": code if is_ready else (first if fallback else None)})
    unready = sum(x["people"] for x in languages if not x["ready"])
    units = {}
    for kind in ("departments", "branches", "roles"):
        field = FIELD[kind]
        rows = people.exclude(**{f"{field}": None}).values(f"{field}__name").annotate(n=Count("pk", distinct=True)).order_by("-n")
        units[kind] = [{"name": r[f"{field}__name"], "people": r["n"]} for r in rows[:12]]
    return {"total": total, "languages": languages, "units": units,
            "left_out": 0 if fallback else unready, "fallback": unready if fallback else 0}


def options():
    """Everything a rule can be built from, as the company has named it. Empty kinds are left out of the picker."""
    counts = {kind: dict(staff().exclude(**{FIELD[kind]: None}).values_list(f"{FIELD[kind]}").annotate(n=Count("pk", distinct=True)))
              for kind in UNITS}
    return {
        kind: [{"id": u.pk, "name": u.name, "people": counts[kind].get(u.pk, 0)} for u in model.objects.all()]
        for kind, model in UNITS.items()
    } | {"dated": staff().exclude(hired_on=None).exists(), "staff": staff().count()}
