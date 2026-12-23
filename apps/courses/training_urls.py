from django.urls import path

from . import training_views as views

app_name = "assignments"

urlpatterns = [
    path("", views.overview, name="overview"),
    path("library/<uuid:course_id>/", views.library, name="library"),
    path("people/", views.people, name="people"),
    path("assign/<uuid:course_id>/", views.new, name="new"),
    path("assign/<uuid:course_id>/preview/", views.preview, name="preview"),
    path("assign/<uuid:course_id>/create/", views.create, name="create"),
    path("assignments/<int:pk>/", views.assignment, name="assignment"),
    path("assignments/<int:pk>/act/", views.act, name="act"),
]
