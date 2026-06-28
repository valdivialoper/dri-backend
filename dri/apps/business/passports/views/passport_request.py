from dauto.drf.viewsets.mixin import ByOperationSerializerMixin
from shared.mixins import PUTMethodRemoverMixin
from shared.docs import CustomOpenApiParameters
from drf_spectacular.utils import extend_schema_view, extend_schema, OpenApiParameter
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.decorators import action
from rest_framework.response import Response
from django_restql.mixins import QueryArgumentsMixin

from apps.business.passports.managers import PassportRequestManager
from apps.business.passports.models import PassportRequest
from apps.business.passports.mixins.passport_request import (
    PassportRequestListMixin,
    PassportRequestCreateMixin,
    PassportRequestRetrieveMixin,
    PassportRequestUpdateMixin,
    PassportRequestDestroyMixin,
)
from apps.business.passports.serializers.v1.passport_request import (
    PassportRequestSerializerV1,
    PassportRequestCreateSerializerV1,
    PassportRequestUpdateSerializerV1,
    PassportRequestRetrieveSerializerV1,  # si lo creaste
)


@extend_schema_view(
    list=extend_schema(
        tags=["Pasaportes"],
        summary="Lista todas las solicitudes de pasaporte",
        description="Lista todas las solicitudes con opciones de filtrado, búsqueda y ordenamiento.",
        parameters=[
            *CustomOpenApiParameters.LIST,
            OpenApiParameter(
                name="person",
                description="ID de la persona asociada a la solicitud",
                required=False,
            ),
            OpenApiParameter(
                name="transact_type",
                description="Tipo de trámite (CONFECCION, PRORROGA)",
                enum=PassportRequest.TransactTypesChoice.choices,
                required=False,
            ),
            OpenApiParameter(
                name="request_type",
                description="Tipo de solicitud (REGULAR, IMMEDIATE)",
                enum=PassportRequest.RequestTypesChoice.choices,
                required=False,
            ),
            OpenApiParameter(
                name="passport_type",
                description="ID del tipo de pasaporte",
                required=False,
            ),
        ],
    ),
    create=extend_schema(
        tags=["Pasaportes"],
        summary="Crear una nueva solicitud de pasaporte",
        description="Registra una solicitud de pasaporte para una persona.",
    ),
    retrieve=extend_schema(
        tags=["Pasaportes"],
        summary="Obtener detalles de una solicitud",
        description="Devuelve los detalles completos de una solicitud de pasaporte específica.",
    ),
    partial_update=extend_schema(
        tags=["Pasaportes"],
        summary="Actualizar una solicitud",
        description="Modifica los datos de una solicitud (tipo de trámite, tipo de solicitud, tipo de pasaporte, motivos de viaje). No se puede cambiar la persona.",
    ),
    destroy=extend_schema(
        tags=["Pasaportes"],
        summary="Eliminar una solicitud",
        description="Elimina una solicitud de pasaporte (solo Admin).",
    ),
)
class PassportRequestViewSet(
    PassportRequestListMixin,
    PassportRequestCreateMixin,
    PassportRequestRetrieveMixin,
    PassportRequestUpdateMixin,
    PassportRequestDestroyMixin,
    ByOperationSerializerMixin,
    PUTMethodRemoverMixin,
    QueryArgumentsMixin,
    viewsets.GenericViewSet,
):
    """
    ViewSet para gestionar solicitudes de pasaporte.

    Operaciones disponibles:
    - GET /passport-requests/ - Listar todas
    - POST /passport-requests/ - Crear
    - GET /passport-requests/{id}/ - Detalles
    - PATCH /passport-requests/{id}/ - Actualizar
    - DELETE /passport-requests/{id}/ - Eliminar (Admin)
    """

    manager = PassportRequestManager
    queryset = manager.all()

    # Mapeo de serializadores por acción
    serializer_class = {
        "list": PassportRequestSerializerV1,
        "create": PassportRequestCreateSerializerV1,
        "retrieve": PassportRequestRetrieveSerializerV1,  # si no lo creaste, usa PassportRequestSerializerV1
        "partial_update": PassportRequestUpdateSerializerV1,
    }
    lookup_fields = ["pk"]