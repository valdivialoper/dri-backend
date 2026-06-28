from drf_spectacular.utils import (
    extend_schema_view,
    extend_schema,
    OpenApiParameter,
)
from rest_framework import viewsets
from django_restql.mixins import QueryArgumentsMixin

from dauto.drf.viewsets.mixin import ByOperationSerializerMixin
from shared.mixins import PUTMethodRemoverMixin
from shared.docs import CustomOpenApiParameters

from apps.business.passports.models.visa import Visa
from apps.business.passports.managers import VisaManager
from apps.business.passports.serializers.v1.visa import (
    VisaSerializerV1,
    VisaCreateSerializerV1,
    VisaRetrieveSerializerV1,
    VisaUpdateSerializerV1,
)
from apps.business.passports.mixins.visa import (
    VisaListMixin,
    VisaCreateMixin,
    VisaRetrieveMixin,
    VisaUpdateMixin,
    VisaDestroyMixin,
)


@extend_schema_view(
    list=extend_schema(
        tags=["Pasaportes"],
        summary="Lista visas",
        description="Devuelve un listado de visas con opciones de filtrado, búsqueda y ordenamiento.",
        parameters=[
            *CustomOpenApiParameters.LIST,
            OpenApiParameter(
                name="holder",
                description="UUID del titular",
                required=False,
            ),
            OpenApiParameter(
                name="passport",
                description="UUID del pasaporte",
                required=False,
            ),
            OpenApiParameter(
                name="country",
                description="ID del país",
                required=False,
            ),
            OpenApiParameter(
                name="status",
                description="Estado de la visa",
                required=False,
                enum=Visa.StatusChoice,
            ),
        ],
    ),
    create=extend_schema(
        tags=["Pasaportes"],
        summary="Crea una nueva visa",
        description="Registra una visa en el sistema.",
    ),
    retrieve=extend_schema(
        tags=["Pasaportes"],
        summary="Obtiene los detalles de una visa",
        description="Devuelve la información completa de una visa específica.",
        parameters=[CustomOpenApiParameters.QUERY],
    ),
    update=extend_schema(
        tags=["Pasaportes"],
        summary="Actualiza completamente una visa",
        description="Reemplaza todos los campos de una visa existente.",
    ),
    partial_update=extend_schema(
        tags=["Pasaportes"],
        summary="Actualiza parcialmente una visa",
        description="Modifica solo los campos enviados en la petición.",
    ),
    destroy=extend_schema(
        tags=["Pasaportes"],
        summary="Elimina una visa",
        description="Elimina una visa del sistema.",
    ),
)

class VisaViewSet(
    ByOperationSerializerMixin,
    PUTMethodRemoverMixin,
    QueryArgumentsMixin,
    VisaListMixin,
    VisaCreateMixin,
    VisaRetrieveMixin,
    VisaUpdateMixin,
    VisaDestroyMixin,
    viewsets.GenericViewSet,
):
    """
    ViewSet para visas.
    """

    manager = VisaManager
    queryset = manager.all()

    serializer_class = {
        "list": VisaSerializerV1,
        "create": VisaCreateSerializerV1,
        "retrieve": VisaRetrieveSerializerV1,
        "update": VisaUpdateSerializerV1,
        "partial_update": VisaUpdateSerializerV1,
        "destroy": VisaSerializerV1,
    }

    lookup_field = "pk"
    lookup_url_kwarg = "pk"