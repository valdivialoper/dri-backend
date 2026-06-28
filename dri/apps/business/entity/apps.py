from dauto.admin import register
from django.apps import AppConfig


class EntityConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.business.entity"

    def ready(self):
        from dauto.admin import register
        from apps.business.entity import models

        register(models)
