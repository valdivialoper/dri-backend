from django.core.exceptions import ValidationError
from django.db import transaction
from shared.managers import (
    ModelManager,
    UpdateModelUseCaseMixin,
    CreateModelUseCaseMixin,
)
from apps.business.missions.models.mission_request import MissionRequest
from apps.business.missions.models.exhibit_I import ExhibitI


class _MissionRequestManager(
    CreateModelUseCaseMixin,
    UpdateModelUseCaseMixin,
    ModelManager,
    model=MissionRequest
):
    
    def get_exhibit(self, mission_request_id):
        """Obtener el ExhibitI relacionado"""
        try:
            mission_request = self.model.objects.get(solicitud_mision_id=mission_request_id)
            return mission_request.exhibit_i if hasattr(mission_request, 'exhibit_i') else None
        except self.model.DoesNotExist:
            return None
    
    def exists_with_exhibit(self, mission_request_id):
        """Verificar si existe y tiene ExhibitI"""
        return self.model.objects.filter(
            solicitud_mision_id=mission_request_id,
            exhibit_i__isnull=False
        ).exists()


MissionRequestManager = _MissionRequestManager()

# Manejador de las solicitudes de misión