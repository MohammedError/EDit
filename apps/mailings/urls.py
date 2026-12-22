from django.urls import path

from . import broadcast_views, views

app_name = "mailings"

urlpatterns = [
    path("", views.index, name="index"),
    path("broadcasts/", broadcast_views.index, name="broadcasts"),
    path("broadcasts/new/", broadcast_views.create, name="broadcast_new"),
    path("broadcasts/<uuid:pk>/", broadcast_views.edit, name="broadcast"),
    path("broadcasts/<uuid:pk>/addresses/", broadcast_views.addresses, name="broadcast_addresses"),
    path("broadcasts/<uuid:pk>/remove/", broadcast_views.remove, name="broadcast_remove"),
    path("broadcasts/<uuid:pk>/look/", broadcast_views.look, name="broadcast_look"),
    path("broadcasts/<uuid:pk>/test/", broadcast_views.test, name="broadcast_test"),
    path("broadcasts/<uuid:pk>/confirm/", broadcast_views.confirm, name="broadcast_confirm"),
    path("broadcasts/<uuid:pk>/status/", broadcast_views.status, name="broadcast_status"),
    path("broadcasts/<uuid:pk>/act/", broadcast_views.act, name="broadcast_act"),
    path("new/", views.create, name="create"),
    path("<uuid:pk>/", views.page, name="page"),
    path("<uuid:pk>/save/", views.save, name="save"),
    path("<uuid:pk>/look/<str:language>/", views.look, name="look"),
    path("<uuid:pk>/test/", views.test, name="test"),
    path("<uuid:pk>/send/", views.send, name="send"),
    path("<uuid:pk>/unschedule/", views.unschedule, name="unschedule"),
    path("<uuid:pk>/retry/", views.retry, name="retry"),
    path("<uuid:pk>/delete/", views.delete, name="delete"),
]
