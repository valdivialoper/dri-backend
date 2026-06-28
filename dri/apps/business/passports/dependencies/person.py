import functools
import typing
import uuid


from dauto.utils import using
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from rest_framework import serializers


class PersonService(typing.Protocol):
    read_serializer_v1: serializers.Serializer

    def exists_person(self, id: uuid.UUID) -> bool:
        pass




@functools.cache
def get_person_service() -> PersonService:
    try:
        return using(settings.SERVICES.get("PERSON"))()
    except Exception as e:
        raise ImproperlyConfigured(e)