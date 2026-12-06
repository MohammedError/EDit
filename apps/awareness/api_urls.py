from django.urls import path

from . import api

app_name = "awareness_api"

urlpatterns = [
    path("health", api.health, name="health"),
    path("config", api.config, name="config"),
    path("auth/request-code", api.request_code, name="request_code"),
    path("auth/verify-code", api.verify_code, name="verify_code"),
    path("auth/logout", api.logout, name="logout"),
    path("me", api.me, name="me"),
    path("progress", api.progress, name="progress"),
    path("assessment/answer", api.answer, name="answer"),
    path("assessment/submit", api.submit, name="submit"),
    path("certificate", api.certificate, name="certificate"),
    path("certificate/pdf", api.certificate_pdf, name="certificate_pdf"),
    path("certificate/preview.png", api.certificate_preview, name="certificate_preview"),
    path("certificates/<str:public_id>", api.verify_certificate, name="verify_certificate"),
]
