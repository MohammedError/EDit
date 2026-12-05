from django.urls import path

from . import views

app_name = "certificates"

urlpatterns = [
    path("verify/", views.verify, name="verify_form"),
    path("verify/<str:code>/", views.verify, name="verify"),
    path("certificates/", views.mine, name="mine"),
    path("certificates/<str:code>.pdf", views.download, name="download"),
]
