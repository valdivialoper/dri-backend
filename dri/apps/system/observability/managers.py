from django.db.models import QuerySet
from easyaudit.models import CRUDEvent

from shared.managers import ModelManager


class _CRUDEventManager(ModelManager, model=CRUDEvent):

    def get_user_events(self) -> QuerySet[CRUDEvent]:
        """
        Devuelve los registros de eventos de usuarios, excluyendo los eventos del sistema.

        :return:
        """
        return self.exclude(user=None)


CRUDEventManager = _CRUDEventManager()
