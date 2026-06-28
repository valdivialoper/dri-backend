import uuid
from typing import Any

from django_restql.parser import Query
from rest_framework.reverse import reverse

from apps.business.entity.managers.entity import EntityManager
from apps.business.entity.serializers.v1.entity import EntitySerializerV1
from apps.business.entity.models.entity import Entity
from shared.utils import (
    DjangoRestqlUtils,
    ObjectResolverByUrl,
    list_to_comma_separated_str,
    reverse_querystring,
)


class EntityService:
    read_serializer_v1 = EntitySerializerV1
    serializer = EntitySerializerV1
    django_restql_utils = DjangoRestqlUtils()

    def exists_entity(self, id):
        return EntityManager().filter(id=id).exists()

    def get_entity_url(self, id: int, request) -> str:
        return reverse_querystring(
            view_name="entities-detail",
            kwargs={"pk": id},
            request=request,
        )

    def get_entity_by_id(
        self,
        id: uuid.UUID,
        request,
        parsed_query: Query = None,
    ):
        try:
            obj = EntityManager().get(pk=id)
            serializer = self.read_serializer_v1
            if parsed_query:
                return serializer(
                    instance=obj,
                    context={"request": request},
                    parsed_query=parsed_query,
                ).data

            return serializer(instance=obj, context={"request": request}).data
        except Entity.DoesNotExist as e:
            return None

    def get_entity_by_ids(
        self, ids: str, request, parsed_query: str, limit=None, **kwargs
    ) -> list[dict[str, Any]]:
        queryset = EntityManager().filter(id__in=ids).all()

        if limit:
            queryset = queryset[:limit]

        return self.serializer(
            instance=queryset,
            many=True,
            context={"request": request},
            parsed_query=parsed_query,
        ).data

    def get_entity_by_url(self, url, request) -> Entity | None:
        entity: Entity | None = ObjectResolverByUrl(
            view_name="entity-detail",
            request=request,
            queryset=EntityManager().all(),
        ).get(url)

        if entity:
            return entity

        return None

    def get_entity_by_ids_url(self, ids, request):
        return reverse_querystring(
            view_name="entity-list",
            request=request,
            query_kwargs={"id__in": list_to_comma_separated_str(ids)},
        )

    def get_entity_url_by_id(self, id: int, request, *args, **kwargs) -> str:
        return reverse(
            viewname="entities-detail",
            kwargs={"pk": id},
            request=request,
        )

    def get_entities_url_by_ids(self, ids, request, *args, **kwargs) -> str:
        return reverse_querystring(
            view_name="entity-list",
            query_kwargs={"id__in": list_to_comma_separated_str(ids)},
            request=request,
        )

    def get_entity_ids_by_management_member_ids(self, ids):
        return (
            EntityManager()
            .filter(management_members__id__in=ids)
            .values_list("id", flat=True)
        )

    def get_entity_id_by_management_member_id(self, id):
        try:
            entity = EntityManager().get(management_members__id=id)
            return entity.id
        except Entity.DoesNotExist:
            return None

    def get_entity_object_by_id(self, id: int) -> Entity | None:
        return EntityManager().filter(id=id).first()
