import django_filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, mixins
from shared.filters import UrlFilter

from apps.business.passports.models.visa import Visa
from apps.business.passports.managers import VisaManager


class VisaFilter(django_filters.FilterSet):

    view_name = "visas-detail"  # ← el nombre de tu detail route
    lookup_field = "id"  # o "pk"

    class Meta:
        model = Visa
        fields = {
            'holder',
            'passport',
            'country',
            'status',
            'issue_date',
            'validity_start_date',
            'expiration_date',
        }


class VisaListMixin(mixins.ListModelMixin):
    """
    Mixin para listar visas.
    """

    queryset = VisaManager.all()
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
        UrlFilter,
    ]
    filterset_class = VisaFilter
    search_fields = [
        'holder__name',
        'holder__last_name',
        'passport__passport_number',
        'country__name',
        'country__code',
    ]
    ordering_fields = [
        'issue_date',
        'validity_start_date',
        'expiration_date',
        'status',
    ]