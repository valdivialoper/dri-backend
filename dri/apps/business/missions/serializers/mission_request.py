from django_restql.mixins import DynamicFieldsMixin
from rest_framework import serializers
from apps.business.missions.models.mission_request import MissionRequest
from apps.business.missions.models.exhibit_I import ExhibitI
from apps.business.persons.models.person import Person
from apps.business.entity.models.country import Country
from apps.business.missions.serializers.exhibit_I import ExhibitICreateSerializer, ExhibitIListSerializer


class MissionRequestListSerializer(DynamicFieldsMixin, serializers.HyperlinkedModelSerializer):
    # Incluir todos los datos del ExhibitI relacionado
    exhibit_i = ExhibitIListSerializer(read_only=True)
    
    class Meta:
        model = MissionRequest
        fields = [
            "solicitud_mision_id",
            "exhibit_i",  # Aquí viene todo ExhibitI
        ]


class MissionRequestCreateSerializer(DynamicFieldsMixin, serializers.ModelSerializer):
    # Tomar todos los campos del ExhibitI
    person = serializers.PrimaryKeyRelatedField(queryset=Person.objects.all(), required=True)
    mission_type = serializers.ChoiceField(choices=ExhibitI.MissionType.choices, required=True)
    activity_name = serializers.CharField(required=True)
    agreement = serializers.CharField(required=True)
    argumentation = serializers.CharField(required=True)
    country = serializers.PrimaryKeyRelatedField(queryset=Country.objects.all(), required=True)
    city = serializers.CharField(required=True)
    control_entity = serializers.CharField(required=True)
    vaccination_scheme = serializers.CharField(required=True)
    activity_date = serializers.DateTimeField(required=True)
    out_date = serializers.DateTimeField(required=True)
    return_date = serializers.DateTimeField(required=True)
    total_journey_days = serializers.IntegerField(required=True)
    total_outs_days = serializers.IntegerField(required=True)
    total_journey_days_in_year = serializers.IntegerField(required=True)
    financing_types = serializers.ListField(
        child=serializers.ChoiceField(choices=ExhibitI.FinancingType.choices),
        required=False,
        default=list
    )
    financing_sources = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list
    )
    
    class Meta:
        model = MissionRequest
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
        if not value or not value.id:
            raise serializers.ValidationError("La persona debe existir")
        return value
    
    def validate_country(self, value):
        if not value or not value.id:
            raise serializers.ValidationError("El país debe existir")
        return value
    
    def validate(self, data):
        # Validar fechas
        if data['out_date'] > data['return_date']:
            raise serializers.ValidationError({
                'return_date': 'La fecha de regreso debe ser posterior a la fecha de salida'
            })
        
        if data['activity_date'] < data['out_date']:
            raise serializers.ValidationError({
                'activity_date': 'La fecha de actividad no puede ser anterior a la fecha de salida'
            })
        
        # Validar días
        if data['total_journey_days'] <= 0:
            raise serializers.ValidationError({
                'total_journey_days': 'Los días totales deben ser mayores a 0'
            })
        
        if data['total_outs_days'] <= 0:
            raise serializers.ValidationError({
                'total_outs_days': 'El total de salidas debe ser mayor a 0'
            })
        
        return data
    
    def create(self, validated_data):
        # Crear MissionRequest (solo UUID)
        mission_request = MissionRequest.objects.create()
        
        # Crear ExhibitI con todos los datos
        exhibit = ExhibitI.objects.create(
            mission_request=mission_request,
            **validated_data
        )
        
        return mission_request


class MissionRequestUpdateSerializer(DynamicFieldsMixin, serializers.ModelSerializer):
    # Mismos campos que el create
    person = serializers.PrimaryKeyRelatedField(queryset=Person.objects.all(), required=False)
    mission_type = serializers.ChoiceField(choices=ExhibitI.MissionType.choices, required=False)
    status = serializers.ChoiceField(choices=ExhibitI.MissionRequestStatus.choices, required=False)
    activity_name = serializers.CharField(required=False)
    agreement = serializers.CharField(required=False)
    argumentation = serializers.CharField(required=False)
    country = serializers.PrimaryKeyRelatedField(queryset=Country.objects.all(), required=False)
    city = serializers.CharField(required=False)
    control_entity = serializers.CharField(required=False)
    vaccination_scheme = serializers.CharField(required=False)
    activity_date = serializers.DateTimeField(required=False)
    out_date = serializers.DateTimeField(required=False)
    return_date = serializers.DateTimeField(required=False)
    total_journey_days = serializers.IntegerField(required=False)
    total_outs_days = serializers.IntegerField(required=False)
    total_journey_days_in_year = serializers.IntegerField(required=False)
    financing_types = serializers.ListField(
        child=serializers.ChoiceField(choices=ExhibitI.FinancingType.choices),
        required=False
    )
    financing_sources = serializers.ListField(
        child=serializers.CharField(),
        required=False
    )
    
    class Meta:
        model = MissionRequest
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
    
    def update(self, instance, validated_data):
        # Actualizar o crear el ExhibitI relacionado
        exhibit, created = ExhibitI.objects.get_or_create(
            mission_request=instance,
            defaults=validated_data
        )
        
        if not created:
            for attr, value in validated_data.items():
                setattr(exhibit, attr, value)
            exhibit.save()
        
        return instance