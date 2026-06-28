import functools
import typing
import uuid

from dauto.utils import using
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from rest_framework.request import Request


class ProgramService(typing.Protocol):

    def get_program_management_members_url_by_ids(self, ids, request):
        pass

    def get_program_management_members_url_by_person_id(
        self, person_id: uuid.UUID, request: Request
    ) -> str:
        pass


@functools.cache
def get_program_service() -> ProgramService:
    try:
        return using(settings.SERVICES.get("PROGRAM"))()
    except Exception as e:
        raise ImproperlyConfigured(e)
