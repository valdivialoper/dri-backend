import re
from datetime import date
import typing

from django.db import transaction, models
from django.db.models import QuerySet, Q
from rest_framework.request import Request
from rest_framework.exceptions import ValidationError

from apps.business.persons.dependencies.entity import get_entity_service
from apps.business.persons.dependencies.province import (
    get_province_service,
    get_municipality_service,
)
from apps.business.persons.models import Person
from apps.business.persons.utils import CubanIdentityCardParser
from shared.managers import (
    ModelManager,
    UpdateModelUseCaseMixin,
    CreateModelUseCaseMixin,
    DeleteModelUseCaseMixin,
)


class PersonManager(
    CreateModelUseCaseMixin,
    UpdateModelUseCaseMixin,
    DeleteModelUseCaseMixin,
    ModelManager,
    model=Person,
):

    default_error_messages = {
        "format": "Formato incorrecto",
        "entity": "No se encontró la entidad",
        "province": "No se encontró la provincia",
        "municipality": "No se encontró el municipio",
        "municipality_province_mismatch": "El municipio no pertenece a la provincia seleccionada",
        "phone": "Formato de teléfono incorrecto",
        "incorrect_date": "Fecha de nacimiento incorrecta",
        "email": "El correo ya está en uso",
        "identity_immutable": "El número de identidad no puede ser modificado",
        "person_not_found": "La persona no existe.",
        "tramite_type_invalid": "El tipo de trámite no es válido.",
    }
    
    TRAMITE_REQUIRED_FIELDS = {
    "SOLICITUD_PASAPORTE": (
        # Identificación básica
        "name",
        "last_name",
        "identity_card_number",
        "email",
        "phone",

        # Dirección actual
        "current_province",
        "current_municipality",
        "current_street",
        "current_house_number",
        "current_between_streets",
        "current_neighborhood",

        # Dirección de origen
        "origin_province",
        "origin_municipality",

        # Laboral
        "entity",
        "position",

        # Foto y rasgos físicos
        "photo",
        "skin_color",
        "hair_color",
        "eyes_color",
        "height",

        # Filiación
        "mother_full_name",
        "father_full_name",
    ),
}

    

    # =========================================================
    # CREATE
    # =========================================================
    @transaction.atomic
    def create(self, data: typing.Dict[str, typing.Any]) -> models.Model:

        # =========================================================
        # LIMPIEZA REQUEST
        # =========================================================
        if "request" in data and isinstance(data["request"], Request):
            data.pop("request")

        errors = {}

        self._validate_relations(data, errors)
        self._validate_basic_fields(data, errors)

        if errors:
            raise ValidationError(errors)

        # =========================================================
        # PROCESAMIENTO DE CI (SEGURO)
        # =========================================================
        identity_card_number = data.get("identity_card_number")

        if (
            identity_card_number
            and isinstance(identity_card_number, str)
            and identity_card_number.isdigit()
            and len(identity_card_number) == 11
        ):
            parser = CubanIdentityCardParser(identity_card_number)

            data["sex"] = parser.parse_sex()
            data["date_of_birth"] = parser.parse_date_of_birth()
            data["identity_card_number"] = identity_card_number

        # =========================================================
        # CREACIÓN
        # =========================================================
        instance = Person(**data)
        instance.save()

        return instance

    # =========================================================
    # UPDATE
    # =========================================================
    @transaction.atomic
    def update_person(self, instance: Person, **kwargs) -> Person:

        # ❗ NO permitir cambiar CI
        if "identity_card_number" in kwargs and kwargs["identity_card_number"] != instance.identity_card_number:
            raise ValidationError({"identity_card_number": self.default_error_messages["identity_immutable"]})

        errors = {}

        self._validate_basic_fields(kwargs, errors, instance=instance)

        if errors:
            raise ValidationError(errors)

        # =========================
        # PROCESAMIENTO CI (SIMPLIFICADO)
        # =========================
        identity_card_number = kwargs.get("identity_card_number", instance.identity_card_number)

        if identity_card_number and isinstance(identity_card_number, str) and identity_card_number.isdigit() and len(identity_card_number) == 11:
            parser = CubanIdentityCardParser(identity_card_number)
            kwargs["sex"] = parser.parse_sex()
            kwargs["date_of_birth"] = parser.parse_date_of_birth()
            kwargs["identity_card_number"] = identity_card_number

        # Aplicar cambios
        for key, value in kwargs.items():
            setattr(instance, key, value)

        instance.save()

        return instance

    # =========================================================
    # VALIDACIONES
    # =========================================================
    
    def validate_person_for_tramite(self, person_id, tramite_type: str) -> bool:
        person = self.filter(id=person_id).first()
        if person is None:
            raise ValidationError({"id": self.default_error_messages["person_not_found"]})

        required_fields = self._get_required_fields_for_tramite(tramite_type)
        return self._person_has_required_fields(person, required_fields)

    def _get_required_fields_for_tramite(self, tramite_type: str) -> tuple[str, ...]:
        required_fields = self.TRAMITE_REQUIRED_FIELDS.get(tramite_type)
        if required_fields is None:
            raise ValidationError({"tramite_type": self.default_error_messages["tramite_type_invalid"]})
        return required_fields

    def _person_has_required_fields(self, person: Person, required_fields: tuple[str, ...]) -> bool:
        for field_name in required_fields:
            value = getattr(person, field_name, None)
            if not self._has_value(value):
                return False
        return True

    @staticmethod
    def _has_value(value) -> bool:
        if value is None:
            return False

        # Strings: no vacíos y no solo espacios
        if isinstance(value, str):
            return bool(value.strip())

        # Números: aceptar 0 como valor presente (si luego quieres rango, se valida aparte)
        if isinstance(value, (int, float)):
            return True

        # Archivos/imágenes: para ImageField, basta que exista nombre/ruta
        if hasattr(value, "name"):
            return bool(value.name)

        # FKs/objetos/modelos: si no son None, se consideran presentes
        return True
    
    
    def _validate_relations(self, data, errors):

        entity = data.get("entity")
        province = data.get("current_province")
        municipality = data.get("current_municipality")

        if entity and not get_entity_service().exists_entity(getattr(entity, "id", entity)):
            errors["entity"] = self.default_error_messages["entity"]

        if province and not get_province_service().exists_province(getattr(province, "id", province)):
            errors["province"] = self.default_error_messages["province"]

        if municipality:
            municipality_id = getattr(municipality, "id", municipality)
            province_id = getattr(province, "id", province) if province else None

            municipality_service = get_municipality_service()

            if not municipality_service.exists_municipality(municipality_id):
                errors["municipality"] = self.default_error_messages["municipality"]

            elif province_id and not municipality_service.municipality_belongs_to_province(
                municipality_id, province_id
            ):
                errors["municipality"] = self.default_error_messages["municipality_province_mismatch"]

    def _validate_basic_fields(self, data, errors, instance: Person | None = None):
        phone = data.get("phone")
        date_of_birth = data.get("date_of_birth")
        email = data.get("email")
        height = data.get("height")

        if phone and self.validate_phone(phone):
            errors["phone"] = self.validate_phone(phone)

        if date_of_birth and self.validate_date_of_birth(date_of_birth):
            errors["date_of_birth"] = self.validate_date_of_birth(date_of_birth)

        if email and self.validate_email(email, instance=instance):
            errors["email"] = self.validate_email(email, instance=instance)

        if height and (height < 0.5 or height > 2.5):
            errors["height"] = "Estatura fuera de rango lógico"

    # =========================================================
    # VALIDADORES
    # =========================================================
    def validate_email(self, email, instance: Person | None = None):
        queryset = self.filter(email=email)

        if instance is not None:
            queryset = queryset.exclude(id=instance.id)

        if queryset.exists():
            return self.default_error_messages["email"]

    def validate_phone(self, phone_number):
        if not re.match(r"^\+?[0-9]{7,15}$", phone_number):
            return self.default_error_messages["phone"]

    def validate_date_of_birth(self, date_of_birth):
        if date_of_birth > date.today():
            return self.default_error_messages["incorrect_date"]

    # =========================================================
    # UTILIDADES
    # =========================================================
    def get_by_identity_card_number(self, identity_card_number: str):
        return self.filter(identity_card_number=identity_card_number).first()

    def get_or_create_person(self, data) -> Person:
        ci = data["identity_card_number"]
        person = self.get_by_identity_card_number(ci)
        return person if person else self.create(data)

    def search(self, query: str, queryset: QuerySet | None = None) -> QuerySet:

        search_queryset = self.filter(
            Q(name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(email__icontains=query)
            | Q(identity_card_number__startswith=query)
        )

        return search_queryset if queryset is None else queryset & search_queryset