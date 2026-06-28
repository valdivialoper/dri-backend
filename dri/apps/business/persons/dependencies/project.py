import functools
import typing
import uuid

from dauto.utils import using
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from rest_framework.request import Request


class ProjectService(typing.Protocol):

    def get_project_members_url_by_person_id(
        self, person_id: uuid.UUID, request: Request
    ):
        pass


@functools.cache
def get_project_service() -> ProjectService:
    try:
        return using(settings.SERVICES.get("PROJECT"))()
    except Exception as e:
        raise ImproperlyConfigured(e)
