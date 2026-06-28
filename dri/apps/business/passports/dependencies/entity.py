import functools
import typing


from dauto.utils import using
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from rest_framework.serializers import Serializer


class EntityService(typing.Protocol):
    read_serializer_v1 = Serializer

    def exists_entity(self, id) -> bool:
        pass



@functools.cache
def get_entity_service() -> EntityService:
    try:
        return using(settings.SERVICES.get("ENTITY"))()
    except Exception as e:
        raise ImproperlyConfigured(e)