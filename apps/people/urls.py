from django.urls import path

from . import views

app_name = "people"

urlpatterns = [
    path("", views.employee_list, name="list"),
    path("new/", views.employee_create, name="create"),
    path("<int:pk>/edit/", views.employee_edit, name="edit"),
    path("import/", views.import_upload, name="import"),
    path("import/<int:pk>/", views.import_review, name="import_review"),
    path("export.csv", views.employee_export, name="export"),
    path("organisation/", views.organisation, name="organisation"),
    path("organisation/add/", views.organisation_add, name="organisation_add"),
]
