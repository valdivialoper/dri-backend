import django_filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, filters
from shared.filters import UrlFilter, ElasticSearchFilter
from elasticsearch_dsl import Q
from apps.business.entity.models.entity import Entity
from apps.business.entity.managers.entity import EntityManager


class EntityFilterSet(django_filters.FilterSet):

    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains")
    general_manager_name = django_filters.CharFilter(
        field_name="general_manager_name", lookup_expr="exact"
    )
    email = django_filters.CharFilter(field_name="email", lookup_expr="exact")
    contact_phone = django_filters.CharFilter(
        field_name="contact_phone", lookup_expr="exact"
    )
    general_manager_name = django_filters.CharFilter("general_manager_name")
    country = django_filters.NumberFilter(field_name="country__id", lookup_expr="exact")
    code = django_filters.CharFilter(field_name="code", lookup_expr="icontains")
    short_name = django_filters.CharFilter(
        field_name="short_name", lookup_expr="icontains"
    )
    abbreviated_name = django_filters.CharFilter(
        field_name="abbreviated_name", lookup_expr="icontains"
    )
    legal_domicile = django_filters.CharFilter(
        field_name="legal_domicile", lookup_expr="exact"
    )
    dpa = django_filters.CharFilter(field_name="dpa", lookup_expr="exact")
    province = django_filters.NumberFilter(
        field_name="province__id", lookup_expr="exact"
    )
    municipality = django_filters.NumberFilter(
        field_name="municipality__id", lookup_expr="exact"
    )
    nae = django_filters.CharFilter(field_name="nae", lookup_expr="exact")
    nae_description = django_filters.CharFilter(
        field_name="nae_description", lookup_expr="exact"
    )
    cnae = django_filters.CharFilter(field_name="cnae", lookup_expr="exact")
    cnae_description = django_filters.CharFilter(
        field_name="cnae_description", lookup_expr="exact"
    )
    forg = django_filters.CharFilter(field_name="forg", lookup_expr="exact")
    forg_description = django_filters.CharFilter(
        field_name="forg_description", lookup_expr="exact"
    )

    class Meta:
        model = Entity
        fields = [
            "id",
            "email",
            "contact_phone",
            "general_manager_name",
            "country",
            "type",
            "code",
            "name",
            "short_name",
            "abbreviated_name",
            "legal_domicile",
            "dpa",
            "province",
            "municipality",
            "nae",
            "nae_description",
            "cnae",
            "cnae_description",
            "forg",
            "forg_description",
        ]



class ListEntityMixin(mixins.ListModelMixin):
    filter_backends = [
        DjangoFilterBackend,
        filters.OrderingFilter,
        filters.SearchFilter,
        UrlFilter,
    ]
    filterset_class = EntityFilterSet
    ordering_fields = "__all__"
    queryset = EntityManager().all()
    search_fields = ["name", "short_name"]
