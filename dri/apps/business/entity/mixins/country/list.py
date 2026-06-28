import django_filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, filters

from apps.business.entity.managers.country import CountryManager
from apps.business.entity.models.country import Country
from shared.filters import UrlFilter


class CountryFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(
        field_name="country_or_area", lookup_expr="icontains"
    )

    class Meta:
        model = Country
        fields = ["name"]


class CountryListMixin(mixins.ListModelMixin):
    queryset = CountryManager().all()
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
        UrlFilter,
    ]
    filterset_class = CountryFilter
