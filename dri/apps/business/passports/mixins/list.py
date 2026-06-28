from django_filters import FilterSet
from django_filters.rest_framework import DjangoFilterBackend
from shared.filters import UrlFilter
from rest_framework import mixins, filters
from rest_framework.exceptions import ValidationError
from apps.business.passports.models import Passport, PassportType
from apps.business.passports.managers import PassportManager, PassportTypeManager
from apps.business.passports.dependencies.person import get_person_service
import django_filters


class PassportTypeFilter(django_filters.FilterSet):
    class TransactTypeChoices:
        CONFECCION = "CONFECCION"
        PRORROGA = "PRORROGA"

        CHOICES = (
            (CONFECCION, "Confección"),
            (PRORROGA, "Prórroga"),
        )

    name = django_filters.CharFilter(lookup_expr="icontains")
    description = django_filters.CharFilter(lookup_expr="icontains")

    
    person = django_filters.UUIDFilter(method="filter_by_person")
    transact_type = django_filters.ChoiceFilter(
        choices=TransactTypeChoices.CHOICES,
        method="filter_by_transact_type",
    )

    class Meta:
        model = PassportType
        fields = ["name", "description", "person", "transact_type"]

    def filter_by_person(self, queryset, name, value):
        transact_type = self.data.get("transact_type")

        # Si viene person, debe venir transact_type
        if not transact_type:
            raise ValidationError(
                {"transact_type": "Este parámetro es obligatorio cuando se envía 'person'."}
            )

        # Verificar existencia real de persona
        if not get_person_service().exists_person(value):
            raise ValidationError({"person": "La persona no existe."})

        # No aplica filtro directo aquí; la lógica se aplica en filter_by_transact_type
        return queryset

    def filter_by_transact_type(self, queryset, name, value):
        person_id = self.data.get("person")

        # Si viene transact_type, debe venir person
        if not person_id:
            raise ValidationError(
                {"person": "Este parámetro es obligatorio cuando se envía 'transact_type'."}
            )

        person_passport_type_ids = (
            Passport.objects.filter(person_id=person_id)
            .values_list("passport_type_id", flat=True)
            .distinct()
        )

        if value == self.TransactTypeChoices.CONFECCION:
            # Tipos que aún NO tiene la persona
            return queryset.exclude(id__in=person_passport_type_ids)

        if value == self.TransactTypeChoices.PRORROGA:
            # Tipos que YA tiene la persona
            return queryset.filter(id__in=person_passport_type_ids)

        return queryset


class PassportTypeListMixin(mixins.ListModelMixin):
    queryset = PassportTypeManager.all()
    filter_backends = [
        DjangoFilterBackend,
        UrlFilter,
    ]
    filterset_class = PassportTypeFilter
    search_fields = ["name"]
    ordering_fields = ["name"]

class PassportFilterSet(FilterSet):
    """Filtros disponibles para listar pasaportes."""
    
    class Meta:
        model = Passport
        fields = {
            "id": ["exact", "in"],
            "passport_number": ["exact", "startswith"],
            "passport_type": ["exact"],
            "person": ["exact", "in"],
            "issue_date": ["exact", "gte", "lte"],
            "expiration_date": ["exact", "gte", "lte"],
            "status": ["exact"],
        }


class PassportUrlFilter(UrlFilter):
    """Filtro por URL para detalles."""
    
    view_name = "passport-detail"
    lookup_field = "id"


class PassportListMixin(mixins.ListModelMixin):
    """
    Mixin para listar pasaportes.
    Soporta:
    - Filtrado por campos
    - Búsqueda
    - Ordenamiento
    - Paginación
    """
    
    queryset = PassportManager().all()
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
        UrlFilter,
    ]
    filterset_class = PassportFilterSet
    search_fields = ["passport_number", "person__identity_card_number"]
    ordering_fields = ["passport_number", "issue_date", "expiration_date"]
    ordering = ["passport_number"]  # Orden por defecto