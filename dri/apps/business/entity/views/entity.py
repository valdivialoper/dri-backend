from dauto.drf.viewsets.mixin import ByOperationSerializerMixin
from django_restql.mixins import QueryArgumentsMixin
from drf_spectacular.utils import extend_schema_view, extend_schema, OpenApiParameter
from rest_framework import viewsets, mixins

from apps.business.entity.managers.entity import EntityManager
from apps.business.entity.mixins.entity.create import CreateEntityMixin
from apps.business.entity.mixins.entity.list import ListEntityMixin
from apps.business.entity.serializers.v1.entity import (
    EntitySerializerV1,
    EntityWriteSerializerV1,
)
from apps.business.entity.mixins.entity.update import UpdateEntityMixin
from shared.docs import CustomOpenApiParameters
from shared.mixins import PUTMethodRemoverMixin


@extend_schema_view(
    list=extend_schema(
        tags=["Entidades"],
        summary="Lista las entidades",
        description="Lista las entidades con opciones de filtrado y búsqueda opcionales.",
        parameters=CustomOpenApiParameters.LIST,
    ),
    create=extend_schema(
        tags=["Entidades"],
        summary="Registra una entidad",
        description="Registra una entidad.",
    ),
    retrieve=extend_schema(
        tags=["Entidades"],
        summary="Devuelve los datos de una entidad",
        description="Devuelve los datos de una entidad.",
        parameters=[CustomOpenApiParameters.QUERY],
    ),
    update=extend_schema(
        tags=["Entidades"],
        summary="Modifica los datos de una entidad",
        description="Modifica los datos de una entidad",
    ),
    partial_update=extend_schema(
        tags=["Entidades"],
        summary="Modifica parcialmente los datos de una entidad",
        description="Modifica parcialmente los datos de una entidad",
    ),
)
class EntityViewSet(
    ListEntityMixin,
    CreateEntityMixin,
    UpdateEntityMixin,
    mixins.RetrieveModelMixin,
    ByOperationSerializerMixin,
    PUTMethodRemoverMixin,
    QueryArgumentsMixin,
    viewsets.GenericViewSet,
):
    manager = EntityManager()
    queryset = manager.all()
    serializer_class = {
        "list": EntitySerializerV1,
        "retrieve": EntitySerializerV1,
        "create": EntityWriteSerializerV1,
        "partial_update": EntityWriteSerializerV1,
    }
