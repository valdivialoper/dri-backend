import django_filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, filters
from shared.filters import UrlFilter

from apps.business.missions.models.mission_request import MissionRequest
from apps.business.missions.managers.mission_request import MissionRequestManager


class MissionRequestFilter(django_filters.FilterSet):
    # Campos que vienen desde ExhibitI a través de la relación
    mission_type = django_filters.CharFilter(field_name='exhibit_i__mission_type', lookup_expr='exact')
    status = django_filters.CharFilter(field_name='exhibit_i__status', lookup_expr='exact')
    activity_name = django_filters.CharFilter(field_name='exhibit_i__activity_name', lookup_expr='icontains')
    person__name_and_lastname = django_filters.CharFilter(field_name='exhibit_i__person__name_and_lastname', lookup_expr='icontains')
    person__occupation = django_filters.CharFilter(field_name='exhibit_i__person__occupation', lookup_expr='icontains')
    person__contact_email = django_filters.CharFilter(field_name='exhibit_i__person__contact_email', lookup_expr='icontains')
    person__identity_number = django_filters.CharFilter(field_name='exhibit_i__person__identity_number', lookup_expr='exact')
    country = django_filters.CharFilter(field_name='exhibit_i__country__name', lookup_expr='icontains')
    city = django_filters.CharFilter(field_name='exhibit_i__city', lookup_expr='icontains')
    activity_date = django_filters.DateFilter(field_name='exhibit_i__activity_date', lookup_expr='date')
    activity_date_range = django_filters.DateFromToRangeFilter(field_name='exhibit_i__activity_date')
    
    class Meta:
        model = MissionRequest
        fields = {
            'solicitud_mision_id': ['exact'],
        }


class MissionRequestListMixin(mixins.ListModelMixin):
    
    queryset = MissionRequestManager.all().select_related('exhibit_i', 'exhibit_i__person', 'exhibit_i__country')
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
        UrlFilter,
    ]
    filterset_class = MissionRequestFilter
    search_fields = [
        'exhibit_i__activity_name',
        'exhibit_i__person__name_and_lastname',
        'exhibit_i__person__occupation',
        'exhibit_i__person__contact_email',
        'exhibit_i__person__identity_number',
        'exhibit_i__city',
        'exhibit_i__country__name',
    ]
    ordering_fields = [
        'exhibit_i__mission_type',
        'exhibit_i__status',
        'exhibit_i__activity_name',
        'exhibit_i__activity_date',
        'exhibit_i__person__name_and_lastname',
        'exhibit_i__created_at',
    ]