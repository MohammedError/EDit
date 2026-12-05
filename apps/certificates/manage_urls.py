from django.urls import path

from . import views

app_name = "certificates_manage"

urlpatterns = [
    path("", views.manage_list, name="list"),
    path("<str:code>/", views.manage_detail, name="detail"),
    path("<str:code>/pdf/", views.manage_pdf, name="pdf"),
    path("<str:code>/revoke/", views.manage_revoke, name="revoke"),
    path("<str:code>/reissue/", views.manage_reissue, name="reissue"),
]
