from django.urls import path

from . import manage_views as views

app_name = "learning_manage"

urlpatterns = [
    path("", views.programs, name="programs"),
    path("<slug:slug>/settings/", views.program_settings, name="settings"),
    path("<slug:slug>/report/", views.report, name="report"),
    path("<slug:slug>/report.<str:fmt>", views.report_export, name="report_export"),
    path("<slug:slug>/learners/<int:employee_pk>/", views.learner, name="learner"),
    path("<slug:slug>/learners/<int:employee_pk>/attempts/", views.grant_attempts, name="grant_attempts"),
]
