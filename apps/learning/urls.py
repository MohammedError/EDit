from django.urls import path

from . import views

app_name = "learning"

urlpatterns = [
    path("my-progress/", views.my_progress, name="progress"),
    path("settings/", views.account_settings, name="settings"),
    path("programs/<slug:slug>/", views.program_detail, name="program"),
    # Quiz routes come before lesson routes ("quiz" is a reserved lesson slug).
    path("programs/<slug:slug>/quiz/", views.quiz_intro, name="quiz"),
    path("programs/<slug:slug>/quiz/start/", views.quiz_start, name="quiz_start"),
    path("programs/<slug:slug>/quiz/<int:number>/", views.quiz_attempt, name="quiz_attempt"),
    path("programs/<slug:slug>/quiz/<int:number>/result/", views.quiz_result, name="quiz_result"),
    path("programs/<slug:slug>/<slug:lesson_slug>/", views.lesson_detail, name="lesson"),
    path("programs/<slug:slug>/<slug:lesson_slug>/answer/", views.lesson_answer, name="lesson_answer"),
    path("programs/<slug:slug>/<slug:lesson_slug>/retry/", views.lesson_retry, name="lesson_retry"),
]
