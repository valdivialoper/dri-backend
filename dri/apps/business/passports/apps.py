from dauto.admin import register
from django.apps import AppConfig


class PassportsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.business.passports'
    verbose_name = 'Pasaportes'
    label = 'passports'
    
    def ready(self):
        from apps.business.passports import models

        register(models)
