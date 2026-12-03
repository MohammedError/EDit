from django.urls import path

from . import views

app_name = "learning"

urlpatterns = [
    path("my-progress/", views.my_progress, name="progress"),
    path("settings/", views.account_settings, name="settings"),
    path("programs/<slug:slug>/", views.program_detail, name="program"),
    path("programs/<slug:slug>/<slug:lesson_slug>/", views.lesson_detail, name="lesson"),
    path("programs/<slug:slug>/<slug:lesson_slug>/answer/", views.lesson_answer, name="lesson_answer"),
    path("programs/<slug:slug>/<slug:lesson_slug>/retry/", views.lesson_retry, name="lesson_retry"),
]
