from django.db import models
from django.utils.translation import gettext_lazy as _
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_view, extend_schema, OpenApiParameter
from easyaudit import models as easyaudit_models
from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAdminUser, AllowAny

from apps.system.observability.managers import CRUDEventManager
from apps.system.observability.serializers import (
    LogsRequestEventSerializer,
    LogsCRUDEventSerializer,
    LogsLoginEventSerializer,
)
from shared.serializers import DateTimeRangeQuerySerializer


class CRUDEventTypes(models.TextChoices):
    CREATE = (
        "CREATE",
        _("Create"),
    )
    UPDATE = (
        "UPDATE",
        _("Update"),
    )
    DELETE = (
        "DELETE",
        _("Delete"),
    )
    M2M_CHANGE = (
        "M2M_CHANGE",
        _("Many-to-Many Change"),
    )
    M2M_CHANGE_REV = (
        "M2M_CHANGE_REV",
        _("Reverse Many-to-Many Change"),
    )
    M2M_ADD = (
        "M2M_ADD",
        _("Many-to-Many Add"),
    )
    M2M_ADD_REV = (
        "M2M_ADD_REV",
        _("Reverse Many-to-Many Add"),
    )
    M2M_REMOVE = (
        "M2M_REMOVE",
        _("Many-to-Many Remove"),
    )
    M2M_REMOVE_REV = (
        "M2M_REMOVE_REV",
        _("Reverse Many-to-Many Remove"),
    )
    M2M_CLEAR = (
        "M2M_CLEAR",
        _("Many-to-Many Clear"),
    )
    M2M_CLEAR_REV = (
        "M2M_CLEAR_REV",
        _("Reverse Many-to-Many Clear"),
    )


class LogsFilterQueryMixin:

    def filter_queryset(self: viewsets.GenericViewSet, queryset):
        date_range_query_serializer = DateTimeRangeQuerySerializer(
            data={
                "min_date": self.request.query_params.get("min_date"),
                "max_date": self.request.query_params.get("max_date"),
            },
        )
        date_range_query_serializer.is_valid(raise_exception=True)
        qp_min_date = date_range_query_serializer.validated_data.get("min_date")
        qp_max_date = date_range_query_serializer.validated_data.get("max_date")

        qp_user = self.request.query_params.get("user")

        if qp_user:
            queryset = queryset.filter(user__id=qp_user)

        if qp_min_date:
            queryset = queryset.filter(datetime__gte=qp_min_date)

        if qp_max_date:
            queryset = queryset.filter(datetime__lte=qp_max_date)

        return queryset


@extend_schema_view(
    list=extend_schema(
        tags=["Logs"],
        description="Lista los logs asociados a eventos de escritura.",
        summary="Lista los logs asociados a eventos de escritura.",
        parameters=[
            OpenApiParameter(
                name="min_date",
                description="Fecha mínima en el rango",
                type=OpenApiTypes.DATETIME,
            ),
            OpenApiParameter(
                name="max_date",
                description="Fecha tope en el rango",
                type=OpenApiTypes.DATETIME,
            ),
            OpenApiParameter(
                name="user",
                description="Usuario",
                type=OpenApiTypes.UUID,
            ),
            OpenApiParameter(
                name="event",
                description="Evento",
                enum=CRUDEventTypes,
                many=True,
            ),
        ],
    )
)
class LogsCRUDEventViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = CRUDEventManager.get_user_events()
    model = easyaudit_models.CRUDEvent
    serializer_class = LogsCRUDEventSerializer
    permission_classes = [AllowAny]

    def filter_queryset(self, queryset):
        date_range_query_serializer = DateTimeRangeQuerySerializer(
            data={
                "min_date": self.request.query_params.get("min_date"),
                "max_date": self.request.query_params.get("max_date"),
            },
        )
        date_range_query_serializer.is_valid(raise_exception=True)
        qp_min_date = date_range_query_serializer.validated_data.get("min_date")
        qp_max_date = date_range_query_serializer.validated_data.get("max_date")

        qp_user = self.request.query_params.get("user")
        qp_event = self.request.query_params.getlist("event")

        if qp_user:
            queryset = queryset.filter(user__id=qp_user)

        if qp_min_date:
            queryset = queryset.filter(datetime__gte=qp_min_date)

        if qp_max_date:
            queryset = queryset.filter(datetime__lte=qp_max_date)

        if qp_event:
            queryset = queryset.filter(event=qp_event)

        return queryset


@extend_schema_view(
    list=extend_schema(
        tags=["Logs"],
        description="Lista los logs asociados a eventos de consulta.",
        summary="Lista los logs asociados a eventos de consulta.",
        parameters=[
            OpenApiParameter(
                name="min_date",
                description="Fecha mínima en el rango",
                type=OpenApiTypes.DATETIME,
            ),
            OpenApiParameter(
                name="max_date",
                description="Fecha tope en el rango",
                type=OpenApiTypes.DATETIME,
            ),
            OpenApiParameter(
                name="user",
                description="Usuario",
                type=OpenApiTypes.UUID,
            ),
        ],
    )
)
class LogsRequestEventViewSet(
    mixins.ListModelMixin,
    LogsFilterQueryMixin,
    viewsets.GenericViewSet,
):
    queryset = easyaudit_models.RequestEvent.objects.all()
    model = easyaudit_models.RequestEvent
    serializer_class = LogsRequestEventSerializer
    permission_classes = [IsAdminUser]


@extend_schema_view(
    list=extend_schema(
        tags=["Logs"],
        description="Lista los logs asociados a eventos de inicio de sesión.",
        summary="Lista los logs asociados a eventos de inicio de sesión.",
        parameters=[
            OpenApiParameter(
                name="min_date",
                description="Fecha mínima en el rango",
                type=OpenApiTypes.DATETIME,
            ),
            OpenApiParameter(
                name="max_date",
                description="Fecha tope en el rango",
                type=OpenApiTypes.DATETIME,
            ),
            OpenApiParameter(
                name="user",
                description="Usuario",
                type=OpenApiTypes.UUID,
            ),
        ],
    )
)
class LogsLoginEventViewSet(
    mixins.ListModelMixin, LogsFilterQueryMixin, viewsets.GenericViewSet
):
    queryset = easyaudit_models.LoginEvent.objects.all()
    model = easyaudit_models.LoginEvent
    serializer_class = LogsLoginEventSerializer
    permission_classes = [IsAdminUser]
