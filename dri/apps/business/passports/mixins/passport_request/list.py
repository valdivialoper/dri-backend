from django_filters import FilterSet, filters as django_filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, filters
from shared.filters import UrlFilter
from apps.business.passports.models import PassportRequest
from apps.business.passports.managers import PassportRequestManager


class PassportRequestFilterSet(FilterSet):
    """Filtros disponibles para listar solicitudes de pasaporte."""

    # Filtros personalizados con lookup expressions
    person = django_filters.UUIDFilter(field_name="person__id", lookup_expr="exact")
    person_identity = django_filters.CharFilter(field_name="person__identity_card_number", lookup_expr="icontains")
    passport_type = django_filters.UUIDFilter(field_name="passport_type__id", lookup_expr="exact")
    transact_type = django_filters.ChoiceFilter(choices=PassportRequest.TransactTypesChoice.choices)
    request_type = django_filters.ChoiceFilter(choices=PassportRequest.RequestTypesChoice.choices)
    journey_motivations = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = PassportRequest
        fields = {
            "id": ["exact", "in"],
            "person": ["exact", "in"],
            "passport_type": ["exact"],
            "transact_type": ["exact"],
            "request_type": ["exact"],
        }


class PassportRequestUrlFilter(UrlFilter):
    """Filtro por URL para detalles de solicitud de pasaporte."""
    view_name = "passportrequest-detail"  # Ajusta al nombre real de tu URL
    lookup_field = "id"


class PassportRequestListMixin(mixins.ListModelMixin):
    """
    Mixin para listar solicitudes de pasaporte.
    Soporta:
    - Filtrado por campos (incluyendo persona, tipo de pasaporte, tipos de trámite/solicitud)
    - Búsqueda por motivos de viaje y número de identidad de la persona
    - Ordenamiento
    - Paginación
    """

    queryset = PassportRequestManager
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
        UrlFilter,  # Para el filtro por URL si lo usas en el listado
    ]
    filterset_class = PassportRequestFilterSet
    search_fields = [
        "passport_type__name",
        "person__identity_card_number",
        "person__name",
        "person__last_name",
        "transact_type",
        "request_type",
    ]
    ordering_fields = [
        "person__identity_card_number",
        "transact_type",
        "request_type",
        "passport_type__name",
    ]
    ordering = ["transact_type"]  