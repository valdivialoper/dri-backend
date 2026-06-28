from dauto.drf.viewsets.mixin import ByOperationSerializerMixin
from shared.mixins import PUTMethodRemoverMixin
from shared.docs import CustomOpenApiParameters
from drf_spectacular.utils import extend_schema_view, extend_schema, OpenApiParameter
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.decorators import action
from rest_framework.response import Response
from django_restql.mixins import QueryArgumentsMixin

from apps.business.passports.managers import PassportManager, PassportTypeManager
from apps.business.passports.models import Passport
from apps.business.passports.mixins import (
    PassportListMixin,
    PassportTypeListMixin,
    PassportCreateMixin,
    PassportTypeCreateMixin,
    PassportRetrieveMixin,
    PassportUpdateMixin,
    PassportTypeUpdateMixin,
    PassportDestroyMixin,
)
from apps.business.passports.serializers.v1.passport import (
    PassportSerializerV1,
    PassportTypeListSerializer,
    PassportCreateSerializerV1,
    PassportUpdateSerializerV1,
    PassportRetrieveSerializerV1,
)


@extend_schema_view(
    list=extend_schema(
        tags=["Nomencladores"],
        summary="Lista de Tipos de Pasaporte",
        description="Lista de Tipos de Pasaporte",
        parameters=[
            OpenApiParameter(
                name="name",
                description="Término de búsqueda.",
            ),
            OpenApiParameter(
                name="person",
                description="UUID de la persona para filtrar tipos según el trámite.",
                required=False,
            ),
            OpenApiParameter(
                name="transact_type",
                description="Tipo de trámite para filtrar nomenclador por persona.",
                required=False,
                enum=["CONFECCION", "PRORROGA"],
            ),
        ],
    ),
)
class PassportTypeViewSet(
    PassportTypeListMixin,
    ByOperationSerializerMixin,
    PUTMethodRemoverMixin,
    QueryArgumentsMixin,
    viewsets.GenericViewSet,
):
    manager = PassportTypeManager
    queryset = manager.all()
    serializer_class = {
        "list": PassportTypeListSerializer,
    }


@extend_schema_view(
    list=extend_schema(
        tags=["Pasaportes"],
        summary="Lista todos los pasaportes",
        description="Lista todos los pasaportes con opciones de filtrado, búsqueda y ordenamiento.",
        parameters=[
            *CustomOpenApiParameters.LIST,
            OpenApiParameter(
                name="passport_type",
                description="ID del tipo de pasaporte (Corriente, Oficial, Diplomatico, Servicio, Matrimonio)",
            ),
            OpenApiParameter(
                name="person",
                description="ID de la persona",
                required=False,
            ),
            OpenApiParameter(
                name="status",
                description="Estado del pasaporte (VIGENTE, POR_VENCER, VENCIDO, CUSTODIADO, EN_TRAMITE, ANULADO)",
                enum=Passport.StatusChoice,
            ),
        ],
    ),
    create=extend_schema(
        tags=["Pasaportes"],
        summary="Crear un nuevo pasaporte",
        description="Registra un nuevo pasaporte para una persona.",
    ),
    retrieve=extend_schema(
        tags=["Pasaportes"],
        summary="Obtener detalles de un pasaporte",
        description="Devuelve los detalles completos de un pasaporte específico.",
    ),
    partial_update=extend_schema(
        tags=["Pasaportes"],
        summary="Actualizar un pasaporte",
        description="Modifica los datos de un pasaporte (solo centro, tipo, fecha vencimiento).",
    ),
    destroy=extend_schema(
        tags=["Pasaportes"],
        summary="Eliminar un pasaporte",
        description="Elimina un pasaporte (solo Admin).",
    ),
)
class PassportViewSet(
    PassportListMixin,
    PassportCreateMixin,
    PassportRetrieveMixin,
    PassportUpdateMixin,
    PassportDestroyMixin,
    ByOperationSerializerMixin,
    PUTMethodRemoverMixin,
    QueryArgumentsMixin,
    viewsets.GenericViewSet,
):
    """
    ViewSet para gestionar pasaportes.

    Operaciones disponibles:
    - GET /passports/ - Listar todos
    - POST /passports/ - Crear
    - GET /passports/{id}/ - Detalles
    - PATCH /passports/{id}/ - Actualizar
    - DELETE /passports/{id}/ - Eliminar (Admin)
    """

    manager = PassportManager()
    queryset = manager.all()

    serializer_class = {
        "list": PassportSerializerV1,
        "create": PassportCreateSerializerV1,
        "retrieve": PassportRetrieveSerializerV1,
        "partial_update": PassportUpdateSerializerV1,
    }
    lookup_fields = ["pk"]
