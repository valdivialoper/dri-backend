from dauto.drf.viewsets.mixin import (
    ByOperationSerializerMixin,
    ByVersionSerializerMixin,
)
from django_restql.mixins import QueryArgumentsMixin
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import viewsets, mixins
from shared.docs import CustomOpenApiParameters
from shared.mixins import PUTMethodRemoverMixin

from apps.business.missions.models.mission_request import MissionRequest
from apps.business.missions.serializers.mission_request import (
    MissionRequestListSerializer,
    MissionRequestCreateSerializer,
    MissionRequestUpdateSerializer,
)
from apps.business.missions.managers.mission_request import MissionRequestManager
from apps.business.missions.mixins.mission_request.list import (
    MissionRequestListMixin,
)
from apps.business.missions.mixins.mission_request.create import (
    MissionRequestCreateMixin,
)
from apps.business.missions.mixins.mission_request.update import (
    MissionRequestUpdateMixin,
)
from rest_framework.response import Response
from rest_framework import status
from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins
import logging

logger = logging.getLogger(__name__)


@extend_schema_view(
    list=extend_schema(
        tags=["Misiones"],
        summary="Lista las solicitudes de misión",
        description="Devuelve un listado de solicitudes de misión con opciones de filtrado, búsqueda y ordenamiento. Incluye todos los datos del Exhibit I.",
        parameters=CustomOpenApiParameters.LIST,
    ),
    create=extend_schema(
        tags=["Misiones"],
        summary="Crea una nueva solicitud de misión",
        description="Registra una solicitud de misión en el sistema. Se crea automáticamente el MissionRequest (UUID) y el ExhibitI con todos los datos.",
    ),
    retrieve=extend_schema(
        tags=["Misiones"],
        summary="Obtiene los detalles de una solicitud",
        description="Devuelve la información completa de una solicitud específica incluyendo todos los datos del Exhibit I.",
        parameters=[CustomOpenApiParameters.QUERY],
    ),
    update=extend_schema(
        tags=["Misiones"],
        summary="Actualiza completamente una solicitud",
        description="Reemplaza todos los campos de una solicitud existente (actualiza el ExhibitI relacionado).",
    ),
    partial_update=extend_schema(
        tags=["Misiones"],
        summary="Actualiza parcialmente una solicitud",
        description="Modifica solo los campos enviados en la petición (actualiza el ExhibitI relacionado).",
    ),
    destroy=extend_schema(
        tags=["Misiones"],
        summary="Elimina una solicitud",
        description="Elimina una solicitud de misión del sistema. Elimina tanto el MissionRequest como su ExhibitI relacionado (por el CASCADE).",
    ),
)
class MissionRequestViewSet(
    MissionRequestListMixin,          
    MissionRequestCreateMixin, 
    MissionRequestUpdateMixin,              
    mixins.RetrieveModelMixin,              
    mixins.UpdateModelMixin,              
    mixins.DestroyModelMixin,                
    ByOperationSerializerMixin,               
    PUTMethodRemoverMixin,                    
    QueryArgumentsMixin,                       
    viewsets.GenericViewSet,                    
):

    manager = MissionRequestManager
    queryset = manager.all().select_related('exhibit_i', 'exhibit_i__person', 'exhibit_i__country')
    serializer_class = {
        "list": MissionRequestListSerializer,
        "create": MissionRequestCreateSerializer,
        "retrieve": MissionRequestListSerializer,
        "update": MissionRequestUpdateSerializer,
        "partial_update": MissionRequestUpdateSerializer,
        "destroy": MissionRequestListSerializer,
    }
    
    def perform_destroy(self, instance):
        """
        Elimina la instancia. Por el CASCADE en OneToOneField, 
        se elimina también el ExhibitI automáticamente.
        """
        instance.delete()

    def create(self, request, *args, **kwargs):
        logger.debug(f"Request data: {request.data}")
        
        try:
            serializer = self.get_serializer(data=request.data)
            logger.debug("Serializer obtenido")
            
            serializer.is_valid(raise_exception=True)
            logger.debug(f"Datos validados: {serializer.validated_data}")
            
            instance = serializer.save()
            logger.debug(f"Instancia creada: {instance.solicitud_mision_id}")
            
            return Response(
                {"id": str(instance.solicitud_mision_id), "message": "Creado exitosamente"},
                status=status.HTTP_201_CREATED
            )
            
        except Exception as e:
            logger.error(f"Error en create view: {str(e)}", exc_info=True)
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

            