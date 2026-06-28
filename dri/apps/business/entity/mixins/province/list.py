import django_filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, filters

from  apps.business.entity.managers.province import MunicipalityManager, ProvinceManager
from  apps.business.entity.models.province import Municipality, Province
from  shared.filters import UrlFilter


class ProvinceFilter(django_filters.FilterSet):
    class Meta:
        model = Province
        fields = {
            "name": ["exact", "icontains"],
            "dpa": ["exact"],
        }


class ProvinceListMixin(mixins.ListModelMixin):
    queryset = ProvinceManager().all()
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
        UrlFilter,
    ]
    filterset_class = ProvinceFilter
    search_fields = ["name", "dpa"]
    ordering_fields = ["name"]


class MunicipalityFilter(django_filters.FilterSet):
    province = django_filters.NumberFilter(field_name='province__id')

    class Meta:
        model = Municipality
        fields = {
            "name": ["exact", "icontains"],
            "province": ["exact"],
        }


class MunicipalityListMixin(mixins.ListModelMixin):
    queryset = MunicipalityManager().all()
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
        UrlFilter,
    ]
    filterset_class = MunicipalityFilter
    search_fields = ["name", "dpa"]
    ordering_fields = ["name"]
