from django.urls import path

from . import views

app_name = "studio"

urlpatterns = [
    path("", views.index, name="index"),
    path("courses/", views.courses, name="courses"),
    path("individual/", views.individual_section, name="individual"),
    path("courses/<uuid:course_id>/", views.editor, name="editor"),
    path("courses/<uuid:course_id>/archive/", views.archive, name="archive"),
    path("courses/<uuid:course_id>/preview/", views.preview, name="preview"),
    path("courses/<uuid:course_id>/preview/answer/", views.preview_answer, name="preview_answer"),
    path("courses/<uuid:course_id>/preview/<uuid:lesson_id>/", views.preview, name="preview_lesson"),
    path("assets/<uuid:asset_id>/", views.asset, name="asset"),
    path("api/courses/<uuid:course_id>/", views.api_course, name="api_course"),
    path("api/courses/<uuid:course_id>/publish/", views.api_publish, name="api_publish"),
    path("courses/<uuid:course_id>/certificate/", views.certificate_sample, name="certificate_sample"),
    path("api/courses/<uuid:course_id>/history/", views.api_history, name="api_history"),
    path("api/courses/<uuid:course_id>/intended/", views.api_intended, name="api_intended"),
    path("api/courses/<uuid:course_id>/assets/", views.api_assets, name="api_assets"),
    path("api/courses/<uuid:course_id>/links/", views.api_links, name="api_links"),
    path("api/courses/<uuid:course_id>/share/", views.api_share, name="api_share"),
    path("courses/<uuid:course_id>/share/preview/", views.share_preview, name="share_preview"),
]
