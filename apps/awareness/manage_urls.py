from django.urls import path

from . import manage_views as views

app_name = "awareness_manage"

urlpatterns = [
    path("", views.results, name="results"),
    path("results.csv", views.results_export, name="results_export"),
    path("participants/<int:pk>/", views.participant, name="participant"),
    path("certificates/", views.certificates, name="certificates"),
    path("certificates/<str:public_id>/pdf/", views.certificate_pdf, name="certificate_pdf"),
    path("certificates/<str:public_id>/revoke/", views.certificate_revoke, name="certificate_revoke"),
    path("certificates/<str:public_id>/reissue/", views.certificate_reissue, name="certificate_reissue"),
]
