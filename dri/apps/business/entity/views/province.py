from django_restql.mixins import QueryArgumentsMixin
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import viewsets, mixins

from apps.business.entity.managers.province import ProvinceManager, MunicipalityManager
from apps.business.entity.mixins.province.list import (
    MunicipalityListMixin,
    ProvinceListMixin,
)
from apps.business.entity.serializers.v1.province import (
    MunicipalitySerializer,
    ProvinceSerializer,
)
from shared.docs import CustomOpenApiParameters


@extend_schema_view(
    list=extend_schema(
        tags=["Nomencladores"],
        summary="Provincias",
        description="Lista las provincias del pais",
        parameters=CustomOpenApiParameters.LIST,
    ),
    retrieve=extend_schema(exclude=True),
)
class ProvinceViewSet(
    ProvinceListMixin,
    mixins.RetrieveModelMixin,
    QueryArgumentsMixin,
    viewsets.GenericViewSet,
):
    manager = ProvinceManager()
    queryset = manager.all()
    serializer_class = ProvinceSerializer


@extend_schema_view(
    list=extend_schema(
        tags=["Nomencladores"],
        summary="Municipios",
        description="Lista los municipios del pais",
        parameters=CustomOpenApiParameters.LIST,
    ),
    retrieve=extend_schema(exclude=True),
)
class MunicipalityViewSet(
    MunicipalityListMixin,
    mixins.RetrieveModelMixin,
    QueryArgumentsMixin,
    viewsets.GenericViewSet,
):
    manager = MunicipalityManager()
    queryset = manager.all()
    serializer_class = MunicipalitySerializer
