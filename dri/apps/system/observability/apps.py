from django.apps import AppConfig


class ObservabilityConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.system.observability"
    label = "observability"

    def ready(self):
        from .signals import handle_user_logged_in, handle_user_locked_out  # noqa
