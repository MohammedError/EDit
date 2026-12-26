# Load the read-only course export into a fresh local database with synthetic users only.
import json, os
from django.contrib.auth.models import Group
from django.core import serializers
from apps.accounts.models import User
from apps.people.models import Employee
pw = os.environ["REPLICA_PASSWORD"]
admin = User.objects.create_superuser(email="admin@example.test", password=pw, full_name="Local Administrator")
author = User.objects.create_user(email="author@example.test", password=pw, full_name="Local Author")
author.groups.add(Group.objects.get(name="course_author"))
for email, lang, name in (("learner@example.test", "ar", "موظف تجريبي"), ("learner-en@example.test", "en", "Local Learner")):
    u = User.objects.create_user(email=email, password=pw, full_name=name, preferred_language=lang)
    Employee.objects.create(email=email, full_name=name, user=u, preferred_language=lang, source=Employee.Source.ACADEMY,
                            account_status=Employee.AccountStatus.ACTIVE)
data = json.load(open(os.environ["REPLICA_JSON"], encoding="utf-8"))
USER_FIELDS = {"owner", "updated_by", "library_by", "uploaded_by", "published_by", "opened_by"}
for o in data:
    for f in USER_FIELDS & set(o["fields"]):
        if o["fields"][f] is not None:
            o["fields"][f] = admin.pk
    for f in ("departments", "branches", "groups"):
        if f in o["fields"]:
            o["fields"][f] = []
for obj in serializers.deserialize("json", json.dumps(data)):
    obj.save()
from apps.courses.models import Course
print("E2E:", Course.objects.count(), "courses loaded")
