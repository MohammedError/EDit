from django.apps import AppConfig


class CampaignsConfig(AppConfig):
    name = "apps.campaigns"
    label = "campaigns"

    def ready(self):
        from . import webhooks  # noqa: F401  (connects django-anymail tracking signal)
