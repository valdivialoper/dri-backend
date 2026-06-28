import functools
import typing
import uuid

from dauto.utils import using
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django_restql.parser import Query
from rest_framework.serializers import Serializer


class CountryService:
    read_serializer_v1 = Serializer

    def get_entity_object_by_id(self, id: int):
        pass


@functools.cache
def get_country_service() -> CountryService:
    try:
        return using(settings.SERVICES.get("COUNTRY"))()
    except Exception as e:
        raise ImproperlyConfigured(e)
