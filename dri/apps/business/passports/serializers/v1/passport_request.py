from rest_framework import serializers
from django_restql.mixins import DynamicFieldsMixin
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from apps.business.passports.models import Passport, PassportRequest
from apps.business.persons.serializers.v1.person import PersonSimpleSerializer
from apps.business.passports.serializers.v1.passport import PassportTypeSerializer

class PassportRequestSerializerV1(DynamicFieldsMixin, serializers.ModelSerializer):
    
    
    id = serializers.CharField(read_only=True)
    transact_type = serializers.CharField(read_only=True)
    request_type = serializers.CharField(read_only=True)
    journey_motivations = serializers.CharField(read_only=True)

    
    # Relaciones anidadas
    person = PersonSimpleSerializer(read_only=True)
    passport_type = PassportTypeSerializer()
    
    
    class Meta:
        model = PassportRequest
        fields = [
            "id",
            "transact_type",
            "request_type",
            "journey_motivations",
            "person",
            "passport_type",
        ]


class PassportRequestCreateSerializerV1(DynamicFieldsMixin, serializers.ModelSerializer):
    """
    Serializer para crear solicitudes de pasaportes.
    """
    
    class Meta:
        model = PassportRequest
        fields = [
            "transact_type",
            "request_type",
            "journey_motivations",
            "person",
            "passport_type"
        ]
        extra_kwargs = {
            "transact_type": {"required": True},
            "request_type": {"required": True},
            "person": {"required": True},
            "passport_type": {"required": True},
            "journey_motivations": {"required": False}
        }
    

class PassportRequestUpdateSerializerV1(DynamicFieldsMixin, serializers.ModelSerializer):
    """
    Serializer para actualizar solicitud de pasaportes.
    """
    
    class Meta:
        model = PassportRequest
        fields = [
            "transact_type",
            "request_type",
            "journey_motivations",
            "passport_type"
        ]
        read_only_fields = ["person"]
    

class PassportRequestRetrieveSerializerV1(DynamicFieldsMixin, serializers.ModelSerializer):
    """
    Serializer para obtener detalles de una solicitud de pasaporte.
    """
    
    # Relaciones anidadas
    person = PersonSimpleSerializer(read_only=True)
    passport_type = PassportTypeSerializer(read_only=True)

    
    class Meta:
        model = PassportRequest
        fields = "__all__"
        

    