from django.urls import path

from . import learn_views as views

app_name = "learn"

urlpatterns = [
    path("", views.home, name="home"),
    path("journey/", views.journey, name="journey"),
    path("<uuid:course_id>/", views.course, name="course"),
    path("<uuid:course_id>/enrol/", views.enrol, name="enrol"),
    path("<uuid:course_id>/certificate/", views.certificate, name="certificate"),
    path("<uuid:course_id>/certificate/image/", views.certificate_image, name="certificate_image"),
    path("<uuid:course_id>/summary/", views.summary, name="summary"),
    path("<uuid:course_id>/unveil/", views.unveil, name="unveil"),
    path("<uuid:course_id>/answer/", views.answer, name="answer"),
    path("<uuid:course_id>/language/", views.read_in, name="read_in"),
    path("<uuid:course_id>/files/<uuid:asset_id>/", views.asset, name="asset"),
    path("<uuid:course_id>/<uuid:lesson_id>/", views.lesson, name="lesson"),
]
