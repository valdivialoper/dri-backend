import functools
import typing
import uuid
from typing import Any

from dauto.utils import using
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from rest_framework import serializers


class PersonService(typing.Protocol):
    read_serializer_v1: serializers.Serializer

    def get_person_by_id(
        self, id: uuid.UUID, request, parsed_query=None
    ) -> dict[str, Any] | None:
        pass

    def get_person_email_by_id(self, id: uuid.UUID) -> str:
        pass

    def get_person_full_name_by_id(self, id: uuid.UUID) -> str:
        pass

    def get_person_last_name_by_id(self, id: uuid.UUID) -> str:
        pass

    def get_person_first_name_by_id(self, id: uuid.UUID) -> str:
        pass

    def exists_person(self, id: uuid.UUID) -> bool:
        pass

    def get_person_object_by_id(self, id: uuid) -> dict[str, Any] | None:
        pass


@functools.cache
def get_person_service() -> PersonService:
    try:
        return using(settings.SERVICES.get("PERSON"))()
    except Exception as e:
        raise ImproperlyConfigured(e)
