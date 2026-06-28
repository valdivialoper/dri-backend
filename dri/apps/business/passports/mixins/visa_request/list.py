import django_filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, mixins
from shared.filters import UrlFilter

from apps.business.passports.models.visa_request import VisaRequest
from apps.business.passports.managers import VisaRequestManager


class VisaRequestFilter(django_filters.FilterSet):

    view_name = "visa_requests-detail"  # ← el nombre de tu detail route
    lookup_field = "id"  # o "pk"

    class Meta:
        model = VisaRequest
        fields = {
            'person',
            'passport',
            'destination_country',
            'status',
            'start_date',
            'end_date',
        }


class VisaRequestListMixin(mixins.ListModelMixin):
    """
    Mixin para listar solicitudes de visa.
    """

    queryset = VisaRequestManager.all()
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
        UrlFilter,
    ]
    filterset_class = VisaRequestFilter
    search_fields = [
        'person__name',
        'person__last_name',
        'passport__passport_number',
        'travel_motives',
        'destination_country__name',
    ]
    ordering_fields = [
        'start_date',
        'end_date',
        'request_date',
        'status',
    ]