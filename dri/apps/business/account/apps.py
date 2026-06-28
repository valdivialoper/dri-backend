from dauto.admin import register
from django.apps import AppConfig


class AccountConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.business.account"
    label = "account"

    def ready(self):
        from apps.business.account import models, signals  # noqa

        register(models)
