import functools
import typing
import uuid

from dauto.utils import using
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django_restql.parser import Query
from rest_framework.serializers import Serializer


class EntityService(typing.Protocol):
    read_serializer_v1 = Serializer

    def exists_entity(self, id) -> bool:
        pass

    def get_entity_by_id(
        self,
        id: uuid.UUID,
        request,
        parsed_query: Query = None,
    ):
        pass

    def get_entity_url_by_id(self, id: str, request):
        pass

    def get_entity_management_members_url_by_ids(self, ids, request) -> str:
        pass

    def get_entity_management_members_url_by_person_id(self, person_id, request) -> str:
        """
        Devuelve la URL de una lista de directivos de entidades a partir del ID de persona

        :param person_id: ID de persona
        :param request: petición
        :return: URL
        """

        pass


@functools.cache
def get_entity_service() -> EntityService:
    try:
        return using(settings.SERVICES.get("ENTITY"))()
    except Exception as e:
        raise ImproperlyConfigured(e)
