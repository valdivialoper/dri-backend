from django.apps import AppConfig


class PersonsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.business.persons"

    def ready(self):
        from dauto.admin import register
        from apps.business.persons import models

        register(models)
