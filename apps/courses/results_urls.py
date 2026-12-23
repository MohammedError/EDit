from django.urls import path

from . import results_views as views

app_name = "course_results"

urlpatterns = [
    path("", views.index, name="index"),
    path("<uuid:course_id>/", views.course, name="course"),
    path("<uuid:course_id>/<int:pk>/", views.person, name="person"),
    path("<uuid:course_id>/<int:pk>/attempt/", views.grant, name="grant"),
    path("<uuid:course_id>/<int:pk>/<str:number>/", views.change_certificate, name="certificate"),
    path("<uuid:course_id>/<int:pk>/<str:number>/pdf/", views.certificate_pdf, name="certificate_pdf"),
]
