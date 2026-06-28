from django_filters import FilterSet
from django_filters.rest_framework import DjangoFilterBackend
from shared.filters import UrlFilter, LookUpBasedSearchFilter, CustomSearchFilter
from rest_framework import mixins, filters
from apps.business.persons.models.person import Person, PersonDocument
from apps.business.persons.managers.person import PersonManager


class PersonFilterSet(FilterSet):
    class Meta:
        model = Person
        fields = {
            "id": ["exact", "in"],

            # identidad
            "identity_card_number": ["exact"],
            "identity_card_serial": ["exact"],

            # relaciones
            "entity": ["exact", "in"],
            "current_province": ["exact", "in"],
            "current_municipality": ["exact", "in"],

            "origin_province": ["exact", "in"],
            "origin_municipality": ["exact", "in"],

            # datos personales
            "sex": ["exact"],
            "skin_color": ["exact"],
            "hair_color": ["exact"],

            # contacto
            "email": ["exact", "icontains"],
            "phone": ["exact", "startswith"],

            # laborales
            "position": ["exact", "icontains"],
        }

        
class PersonUrlFilter(UrlFilter):
    view_name = "person-detail"
    lookup_field = "id"


class PersonSearchFilter(CustomSearchFilter):
    document_class = PersonDocument
    look_ups = {
    LookUpBasedSearchFilter.LookUps.MATCH_PHRASE: [
        "name",
        "last_name",
        "identity_card_number",
        "email",
        "phone",
    ],
    LookUpBasedSearchFilter.LookUps.PREFIX: [
        "name",
        "last_name",
        "identity_card_number",
    ],
}


class PersonListMixin(mixins.ListModelMixin):
    queryset = PersonManager().all()
    filter_backends = [
        # PersonFilterSet,
        PersonSearchFilter,
        # PersonUrlFilter,
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
        UrlFilter,
    ]
    filterset_class = PersonFilterSet
    ordering_fields = "__all__"
