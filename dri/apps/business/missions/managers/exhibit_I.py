from django.core.exceptions import ValidationError
from django.db import transaction
from shared.managers import (
    ModelManager,
    UpdateModelUseCaseMixin,
    CreateModelUseCaseMixin,
)
from apps.business.missions.models.exhibit_i import ExhibitI
from apps.business.missions.models.mission_request import MissionRequest
from apps.business.persons.models.person import Person
from apps.business.entity.models.country import Country


class _ExhibitIManager(
    CreateModelUseCaseMixin,
    UpdateModelUseCaseMixin,
    ModelManager,
    model=ExhibitI
):
    
    def create(self, validated_data):
        # Simplificado sin validaciones
        with transaction.atomic():
            mission_request = MissionRequest.objects.create()
            exhibit = self.model.objects.create(
                mission_request=mission_request,
                **validated_data
            )
            return exhibit
    
    def update(self, instance, validated_data):
        # Versión básica sin validaciones
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


ExhibitIManager = _ExhibitIManager()

# Manejador de los Exhibit I de las solicitudes de misión