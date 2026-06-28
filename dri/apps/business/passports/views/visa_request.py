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

from apps.business.passports.models.visa_request import VisaRequest
from apps.business.passports.managers import VisaRequestManager
from apps.business.passports.serializers.v1.visa_request import (
    VisaRequestSerializerV1,
    VisaRequestCreateSerializerV1,
    VisaRequestRetrieveSerializerV1,
    VisaRequestUpdateSerializerV1,
)
from apps.business.passports.mixins.visa_request import (
    VisaRequestListMixin,
    VisaRequestCreateMixin,
    VisaRequestRetrieveMixin,
    VisaRequestUpdateMixin,
    VisaRequestDestroyMixin,
)


@extend_schema_view(
    list=extend_schema(
        tags=["Pasaportes"],
        summary="Lista solicitudes de visa",
        description="Devuelve un listado de solicitudes de visa con opciones de filtrado, búsqueda y ordenamiento.",
        parameters=[
            *CustomOpenApiParameters.LIST,
            OpenApiParameter(
                name="person",
                description="UUID de persona",
                required=False,
            ),
            OpenApiParameter(
                name="passport",
                description="UUID del pasaporte",
                required=False,
            ),
            OpenApiParameter(
                name="destination_country",
                description="ID del país",
                required=False,
            ),
            OpenApiParameter(
                name="status",
                description="Estado de solicitud",
                required=False,
                enum=VisaRequest.StatusChoice,
            ),
        ],
    ),
    create=extend_schema(
        tags=["Pasaportes"],
        summary="Crea una nueva solicitud de visa",
        description="Registra una solicitud de visa en el sistema.",
    ),
    retrieve=extend_schema(
        tags=["Pasaportes"],
        summary="Obtiene los detalles de una solicitud",
        description="Devuelve la información completa de una solicitud específica.",
        parameters=[CustomOpenApiParameters.QUERY],
    ),
    update=extend_schema(
        tags=["Pasaportes"],
        summary="Actualiza completamente una solicitud",
        description="Reemplaza todos los campos de una solicitud existente.",
    ),
    partial_update=extend_schema(
        tags=["Pasaportes"],
        summary="Actualiza parcialmente una solicitud",
        description="Modifica solo los campos enviados en la petición.",
    ),
    destroy=extend_schema(
        tags=["Pasaportes"],
        summary="Elimina una solicitud",
        description="Elimina una solicitud de visa del sistema.",
    ),
)

class VisaRequestViewSet(
    ByOperationSerializerMixin,
    PUTMethodRemoverMixin,
    QueryArgumentsMixin,
    VisaRequestListMixin,
    VisaRequestCreateMixin,
    VisaRequestRetrieveMixin,
    VisaRequestUpdateMixin,
    VisaRequestDestroyMixin,
    viewsets.GenericViewSet,
):
    """
    ViewSet para solicitudes de visa.
    """

    manager = VisaRequestManager
    queryset = manager.all()

    serializer_class = {
        "list": VisaRequestSerializerV1,
        "create": VisaRequestCreateSerializerV1,
        "retrieve": VisaRequestRetrieveSerializerV1,
        "update": VisaRequestUpdateSerializerV1,
        "partial_update": VisaRequestUpdateSerializerV1,
        "destroy": VisaRequestSerializerV1,
    }

    lookup_field = "pk"
    lookup_url_kwarg = "pk"
