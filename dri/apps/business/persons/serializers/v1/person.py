from django.core.validators import EmailValidator
from django_restql.mixins import DynamicFieldsMixin
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.business.persons.dependencies.entity import get_entity_service
from apps.business.persons.dependencies.program import get_program_service
from apps.business.persons.dependencies.project import get_project_service
from apps.business.persons.dependencies.user import get_user_service
from apps.business.persons.models.person import Person
from apps.business.persons.serializers.fields import PersonNameField
from apps.business.entity.models.province import Province, Municipality
from apps.business.entity.serializers.v1.province import (
    SimpleMunicipalitySerializer,
    SimpleProvinceSerializer,
)
from apps.business.entity.serializers.v1.entity import SimpleEntitySerializerV1
from shared.serializers import KeyLabelSerializer
from apps.business.persons.utils import CubanIdentityCardParser 


# =========================================================
# MAIN SERIALIZER (READ)
# =========================================================
class PersonSerializerV1(DynamicFieldsMixin, serializers.ModelSerializer):

    url = serializers.HyperlinkedIdentityField(view_name="person-detail")

    name = PersonNameField()
    last_name = PersonNameField()

    # =========================
    # CAMPOS EXISTENTES
    # =========================
    date_of_birth = serializers.DateField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    sex = serializers.CharField(read_only=True)
    prefix_name = serializers.CharField(read_only=True)

    # =========================
    # NUEVOS CAMPOS
    # =========================
    mother_full_name = serializers.CharField(read_only=True)
    father_full_name = serializers.CharField(read_only=True)

    birth_volume = serializers.CharField(read_only=True)
    birth_folio = serializers.CharField(read_only=True)
    civil_registry = serializers.CharField(read_only=True)

    consular_registration_number = serializers.CharField(read_only=True)
    consular_registration_date = serializers.DateField(read_only=True)

    identity_card_number = serializers.CharField(read_only=True)
    identity_card_serial = serializers.CharField(read_only=True)

    position = serializers.CharField(read_only=True)

    photo = serializers.ImageField(read_only=True)

    skin_color = serializers.CharField(read_only=True)
    hair_color = serializers.CharField(read_only=True)
    height = serializers.FloatField(read_only=True)
    special_characteristics = serializers.CharField(read_only=True)

    # =========================
    # USER RELATION
    # =========================
    user = serializers.SerializerMethodField()

    # =========================
    # RELACIONES
    # =========================
    entity = SimpleEntitySerializerV1(read_only=True, allow_null=True)

    # Dirección actual
    current_province = SimpleProvinceSerializer(read_only=True)
    current_municipality = SimpleMunicipalitySerializer(read_only=True)
    
    # Dirección origen
    origin_province = SimpleProvinceSerializer(read_only=True, allow_null=True)
    origin_municipality = SimpleMunicipalitySerializer(read_only=True, allow_null=True)

    class Meta:
        model = Person
        fields = "__all__"
        extra_kwargs = {"url": {"view_name": "person-detail"}}

    # =========================
    # METHODS
    # =========================
    @extend_schema_field(OpenApiTypes.URI)
    def get_user(self, obj: Person):
        return get_user_service().get_user_url_by_person_id(
            person_id=obj.id,
            request=self.context.get("request"),
        )


# =========================================================
# CREATE
# =========================================================
class PersonCreateSerializerV1(DynamicFieldsMixin, serializers.ModelSerializer):

    name = PersonNameField(required=True)          
    last_name = PersonNameField(required=True)     

    email = serializers.EmailField(required=True)

    current_province = serializers.PrimaryKeyRelatedField(
        queryset=Province.objects.all(),
        required=True
    )
    current_municipality = serializers.PrimaryKeyRelatedField(
        queryset=Municipality.objects.all(),
        required=True
    )

    identity_card_number = serializers.CharField(required=True)
    phone = serializers.CharField(required=True)
    photo = serializers.ImageField(required=False)

    class Meta:
        model = Person
        fields = "__all__"
        extra_kwargs = {
            "mother_full_name": {"required": False},
            "father_full_name": {"required": False},
            "identity_card_serial": {"required": False},
            "birth_volume": {"required": False},
            "birth_folio": {"required": False},
            "civil_registry": {"required": False},
            "consular_registration_number": {"required": False},
            "consular_registration_date": {"required": False},
            "entity": {"required": False},
            "position": {"required": False},
            "sex": {"required": False},
            "skin_color": {"required": False},
            "hair_color": {"required": False},
            "height": {"required": False},
            "special_characteristics": {"required": False},
            "date_of_birth": {"required": False},
            "current_street": {"required": False},
            "current_house_number": {"required": False},
            "current_between_streets": {"required": False},
            "current_neighborhood": {"required": False},
            "origin_province": {"required": False},
            "origin_municipality": {"required": False},
            "origin_street": {"required": False},
            "origin_house_number": {"required": False},
            "origin_between_streets": {"required": False},
            "origin_neighborhood": {"required": False},
        }

    def validate_height(self, value):
        if value and (value < 0.5 or value > 2.5):
            raise serializers.ValidationError("Estatura fuera de rango lógico")
        return value

    def validate(self, data):
        identity = data.get('identity_card_number')
        if identity:
            try:
                parser = CubanIdentityCardParser(identity)
                birth_date = parser.parse_date_of_birth()
                sex_value = parser.parse_sex()  # Retorna "MALE" o "FEMALE"
                data['date_of_birth'] = birth_date
                data['sex'] = sex_value
            except (AssertionError, ValueError) as e:
                raise serializers.ValidationError(
                    {'identity_card_number': f'Número de carnet inválido: {str(e)}'}
                )
        return data
# =========================================================
# UPDATE
# =========================================================
class PersonUpdateSerializerV1(DynamicFieldsMixin, serializers.ModelSerializer):
    name = PersonNameField(required=True)
    last_name = PersonNameField(required=True)
    email = serializers.EmailField(required=True)
    current_province = serializers.PrimaryKeyRelatedField(
        queryset=Province.objects.all(),
        required=True
    )
    current_municipality = serializers.PrimaryKeyRelatedField(
        queryset=Municipality.objects.all(),
        required=True
    )
    identity_card_number = serializers.CharField(required=True)
    phone = serializers.CharField(required=True)
    photo = serializers.ImageField(required=False)

    class Meta:
        model = Person
        fields = "__all__"
        extra_kwargs = {
            "mother_full_name": {"required": False},
            "father_full_name": {"required": False},
            "identity_card_serial": {"required": False},
            "birth_volume": {"required": False},
            "birth_folio": {"required": False},
            "civil_registry": {"required": False},
            "consular_registration_number": {"required": False},
            "consular_registration_date": {"required": False},
            "entity": {"required": False},
            "position": {"required": False},
            "sex": {"required": False},
            "skin_color": {"required": False},
            "hair_color": {"required": False},
            "height": {"required": False},
            "special_characteristics": {"required": False},
            "date_of_birth": {"required": False},
            "current_street": {"required": False},
            "current_house_number": {"required": False},
            "current_between_streets": {"required": False},
            "current_neighborhood": {"required": False},
            "origin_province": {"required": False},
            "origin_municipality": {"required": False},
            "origin_street": {"required": False},
            "origin_house_number": {"required": False},
            "origin_between_streets": {"required": False},
            "origin_neighborhood": {"required": False},
        }

    # NUEVO MÉTODO: misma lógica que en create
    def validate(self, data):
        identity = data.get('identity_card_number')
        if identity:
            try:
                parser = CubanIdentityCardParser(identity)
                birth_date = parser.parse_date_of_birth()
                sex_value = parser.parse_sex()  # Retorna "MALE" o "FEMALE"
                data['date_of_birth'] = birth_date
                data['sex'] = sex_value
            except (AssertionError, ValueError) as e:
                raise serializers.ValidationError(
                    {'identity_card_number': f'Número de carnet inválido: {str(e)}'}
                )
        return data
        
# =========================================================
# VARIANTES
# =========================================================
class PersonSerializerUniqueValuesIgnored(PersonSerializerV1):
    identity_card_number = serializers.CharField(validators=[])
    email = serializers.EmailField(
        validators=[EmailValidator()],
        required=False,
        allow_null=True,
    )
    bank_account = serializers.CharField(
        validators=[],
        required=False,
        allow_null=True,
    )


class PersonBasicPostSerializer(serializers.ModelSerializer):
    identity_card_number = serializers.CharField(validators=[])
    email = serializers.EmailField(validators=[EmailValidator()])

    class Meta:
        model = Person
        fields = [
            "name",
            "last_name",
            "identity_card_number",
            "email",
        ]


# =========================================================
# NOMENCLADORES
# =========================================================
class PersonNomenclatorsSerializer(serializers.Serializer):
    scientific_category = KeyLabelSerializer(many=True)
    educational_category = KeyLabelSerializer(many=True)
    scientific_degree = KeyLabelSerializer(many=True)
    academic_degree = KeyLabelSerializer(many=True)
    technology_category = KeyLabelSerializer(many=True)


# =========================================================
# VALIDADOR
# =========================================================
class PersonSerializerValidate(DynamicFieldsMixin, serializers.Serializer):
    TRAMITE_TYPES = (
        ("SOLICITUD_PASAPORTE", "Solicitud de pasaporte"),
    )

    id = serializers.UUIDField(required=True)
    tramite_type = serializers.ChoiceField(choices=TRAMITE_TYPES, required=True)


class PersonSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Person
        fields = ["id", "name", "last_name", "identity_card_number", "photo"]

class PersonMissionRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Person
        fields = ["id", "name", "last_name", "identity_card_number", "email", "phone", "entity", "position"]