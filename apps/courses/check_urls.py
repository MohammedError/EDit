from django.urls import path

from . import check_views as views

app_name = "check"

urlpatterns = [path("", views.form, name="form"), path("<str:number>/", views.certificate, name="certificate")]
