from django_restql.mixins import QueryArgumentsMixin
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import viewsets, mixins

from apps.business.entity.serializers.v1.country import CountrySerializer
from apps.business.entity.mixins.country.list import CountryListMixin
from shared.docs import CustomOpenApiParameters

from apps.business.entity.managers.country import CountryManager
from apps.business.entity.models.country import Country

@extend_schema_view(
    list=extend_schema(
        tags=["Nomencladores"],
        summary="Paises",
        description="Lista de pais",
        parameters=CustomOpenApiParameters.LIST,
    ),
    retrieve=extend_schema(exclude=True),
)
class CountryViewSet(
    CountryListMixin,
    mixins.RetrieveModelMixin,
    QueryArgumentsMixin,
    viewsets.GenericViewSet,
):
    manager = CountryManager()
    queryset = manager.all()
    serializer_class = CountrySerializer
    model = Country