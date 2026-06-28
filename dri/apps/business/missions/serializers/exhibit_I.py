from django_restql.mixins import DynamicFieldsMixin
from drf_spectacular.utils import extend_schema_field
from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers
from shared.fields import (
    HyperlinkedNestedSerializerMethodField,
    URLConfig,
    HyperlinkedNestedMethodConfig,
)
from apps.business.missions.models.mission_request import MissionRequest
from apps.business.missions.models.exhibit_I import ExhibitI
from apps.business.persons.serializers.v1.person import PersonMissionRequestSerializer
from apps.business.entity.serializers.v1.country import CountrySerializer


class ExhibitIListSerializer(DynamicFieldsMixin, serializers.HyperlinkedModelSerializer):
    person = PersonMissionRequestSerializer(read_only=True)
    country = CountrySerializer(read_only=True)
    mission_request_id = serializers.UUIDField(source='mission_request.id', read_only=True)
    financing_types = serializers.ListField(child=serializers.CharField(), read_only=True)
    financing_sources = serializers.ListField(child=serializers.CharField(), read_only=True)
    
    class Meta:
        model = ExhibitI
        fields = [
            "id",
            "mission_request_id",
            "person",
            "mission_type",
            "status",
            "activity_name",
            "agreement",
            "argumentation",
            "country",
            "city",
            "control_entity",
            "vaccination_scheme",
            "activity_date",
            "out_date",
            "return_date",
            "total_journey_days",
            "total_outs_days",
            "total_journey_days_in_year",
            "financing_types",
            "financing_sources",
        ]


class ExhibitICreateSerializer(DynamicFieldsMixin, serializers.ModelSerializer):
    mission_request_id = serializers.UUIDField(read_only=True)
    financing_types = serializers.ListField(
        child=serializers.ChoiceField(choices=ExhibitI.FinancingType.choices),
        required=False,
        allow_empty=True,
        help_text="Tipos de financiamiento: TICKET, MEAL, HOTEL, TAX, VISA, INSURANCE, TRANSPORT, REGISTRATION, OTHER"
    )
    financing_sources = serializers.ListField(
        child=serializers.CharField(max_length=255),
        required=False,
        allow_empty=True,
        help_text="Fuentes de financiamiento"
    )
    
    class Meta:
        model = ExhibitI
        fields = [
            "person",
            "mission_type",
            "activity_name",
            "agreement",
            "argumentation",
            "country",
            "city",
            "control_entity",
            "vaccination_scheme",
            "activity_date",
            "out_date",
            "return_date",
            "total_journey_days",
            "total_outs_days",
            "total_journey_days_in_year",
            "financing_types",
            "financing_sources",
        ]
    
    def validate_person(self, value):
        if value and not value.id:
            raise serializers.ValidationError("La persona debe existir en la base de datos")
        return value
    
    def validate_country(self, value):
        if value and not value.id:
            raise serializers.ValidationError("El país debe existir en la base de datos")
        return value
    
    def validate_dates(self, data):
        """Validar que las fechas sean coherentes"""
        activity_date = data.get('activity_date')
        out_date = data.get('out_date')
        return_date = data.get('return_date')
        
        if out_date and return_date and out_date > return_date:
            raise serializers.ValidationError({
                'return_date': 'La fecha de regreso debe ser posterior a la fecha de salida'
            })
        
        if activity_date and out_date and activity_date < out_date:
            raise serializers.ValidationError({
                'activity_date': 'La fecha de actividad no puede ser anterior a la fecha de salida'
            })
        
        return data
    
    def validate_total_days(self, data):
        """Validar que los días sean positivos"""
        total_journey_days = data.get('total_journey_days')
        total_outs_days = data.get('total_outs_days')
        total_journey_days_in_year = data.get('total_journey_days_in_year')
        
        if total_journey_days and total_journey_days <= 0:
            raise serializers.ValidationError({
                'total_journey_days': 'Los días totales en el exterior deben ser mayores a 0'
            })
        
        if total_outs_days and total_outs_days <= 0:
            raise serializers.ValidationError({
                'total_outs_days': 'El total de salidas debe ser mayor a 0'
            })
        
        if total_journey_days_in_year and total_journey_days_in_year < 0:
            raise serializers.ValidationError({
                'total_journey_days_in_year': 'Los días acumulados no pueden ser negativos'
            })
        
        return data
    
    def validate(self, data):
        data = self.validate_dates(data)
        data = self.validate_total_days(data)
        return data
    
    def create(self, validated_data):
        # Crear MissionRequest vacío (solo UUID)
        mission_request = MissionRequest.objects.create()
        
        # Asegurar que financing_types y financing_sources tengan valores por defecto
        if 'financing_types' not in validated_data:
            validated_data['financing_types'] = []
        if 'financing_sources' not in validated_data:
            validated_data['financing_sources'] = []
        
        # Crear ExhibitI con la misión request y los datos validados
        exhibit = ExhibitI.objects.create(
            mission_request=mission_request,
            **validated_data
        )
        
        return exhibit


class ExhibitIUpdateSerializer(DynamicFieldsMixin, serializers.ModelSerializer):
    financing_types = serializers.ListField(
        child=serializers.ChoiceField(choices=ExhibitI.FinancingType.choices),
        required=False,
        help_text="Tipos de financiamiento"
    )
    financing_sources = serializers.ListField(
        child=serializers.CharField(max_length=255),
        required=False,
        help_text="Fuentes de financiamiento"
    )
    
    class Meta:
        model = ExhibitI
        fields = [
            "person",
            "mission_type",
            "status",
            "activity_name",
            "agreement",
            "argumentation",
            "country",
            "city",
            "control_entity",
            "vaccination_scheme",
            "activity_date",
            "out_date",
            "return_date",
            "total_journey_days",
            "total_outs_days",
            "total_journey_days_in_year",
            "financing_types",
            "financing_sources",
        ]
    
    def validate_person(self, value):
        if value and not value.id:
            raise serializers.ValidationError("La persona debe existir en la base de datos")
        return value
    
    def validate_country(self, value):
        if value and not value.id:
            raise serializers.ValidationError("El país debe existir en la base de datos")
        return value
    
    def validate_dates(self, data):
        """Validar que las fechas sean coherentes"""
        activity_date = data.get('activity_date')
        out_date = data.get('out_date')
        return_date = data.get('return_date')
        
        if out_date and return_date and out_date > return_date:
            raise serializers.ValidationError({
                'return_date': 'La fecha de regreso debe ser posterior a la fecha de salida'
            })
        
        if activity_date and out_date and activity_date < out_date:
            raise serializers.ValidationError({
                'activity_date': 'La fecha de actividad no puede ser anterior a la fecha de salida'
            })
        
        return data
    
    def validate(self, data):
        return self.validate_dates(data)