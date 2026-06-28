from rest_framework import serializers
from django_restql.mixins import DynamicFieldsMixin
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from apps.business.passports.models import Passport, PassportType
from apps.business.persons.serializers.v1.person import PersonSerializerV1, PersonSimpleSerializer

class PassportTypeListSerializer(
    DynamicFieldsMixin, serializers.ModelSerializer
):

    class Meta:
        model = PassportType
        fields = ["id", "name", "description"]


class PassportTypeSerializer(DynamicFieldsMixin, serializers.ModelSerializer):

    class Meta:
        model = PassportType
        fields = ["id", "name", "description"]

class PassportSerializerV1(DynamicFieldsMixin, serializers.ModelSerializer):
    
    
    url = serializers.HyperlinkedIdentityField(view_name="passport-detail")
    id = serializers.PrimaryKeyRelatedField(read_only=True)
    passport_number = serializers.CharField(read_only=True)
    passport_type = PassportTypeSerializer(read_only=True)
    issue_date = serializers.DateField(read_only=True)
    expiration_date = serializers.DateField(read_only=True)
    status = serializers.CharField(read_only=True)
    observations = serializers.CharField(read_only=True)

    
    # Relaciones anidadas
    person = PersonSimpleSerializer(read_only=True)
    
    class Meta:
        model = Passport
        fields = [
            "url",
            "id",
            "passport_number",
            "passport_type",
            "issue_date",
            "expiration_date",
            "status",
            "observations",
            "person"
        ]
        extra_kwargs = {"url": {"view_name": "passport-detail"}}


class PassportCreateSerializerV1(DynamicFieldsMixin, serializers.ModelSerializer):
    """
    Serializer para crear pasaportes.
    Requiere: person, passport_number, tipo, fecha_emisión, fecha_vencimiento
    """
    
    class Meta:
        model = Passport
        fields = [
            "person",
            "passport_number",
            "passport_type",
            "issue_date",
            "expiration_date",
            "observations",
            "status",
        ]
        extra_kwargs = {
            "passport_number": {"required": True},
            "passport_type": {"required": True},
            "issue_date": {"required": True},
            "expiration_date": {"required": True},
            "person": {"required": True},
            "observations": {"required": False},
            "status": {"required": True},
        }
    
    def validate(self, data):
        """Validación a nivel de serializer."""
        if data.get("issue_date") and data.get("expiration_date"):
            if data["issue_date"] > data["expiration_date"]:
                raise serializers.ValidationError(
                    "La fecha de emisión no puede ser mayor que la fecha de vencimiento."
                )
        return data


class PassportUpdateSerializerV1(DynamicFieldsMixin, serializers.ModelSerializer):
    """
    Serializer para actualizar pasaportes.
    Campos modificables: passport_type, expiration_date, observations
    NO se puede cambiar: person, passport_number, issue_date
    """
    passport_type = PassportTypeSerializer()
    
    class Meta:
        model = Passport
        fields = [
            "passport_type",
            "expiration_date",
            "observations",
        ]
        read_only_fields = ["passport_number", "issue_date", "status"]
    
    def validate(self, data):
        """Validación a nivel de serializer."""
        instance = self.instance
        expiration_date = data.get("expiration_date", instance.expiration_date)
        
        if instance.issue_date > expiration_date:
            raise serializers.ValidationError(
                "La fecha de emisión no puede ser mayor que la fecha de vencimiento."
            )
        return data


class PassportRetrieveSerializerV1(DynamicFieldsMixin, serializers.ModelSerializer):
    """
    Serializer para obtener detalles de un pasaporte.
    Incluye información completa incluyendo person.
    """
    
    # Relaciones anidadas
    person = PersonSimpleSerializer(read_only=True)
    passport_type = PassportTypeSerializer()
    
    class Meta:
        model = Passport
        fields = "__all__"
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]
