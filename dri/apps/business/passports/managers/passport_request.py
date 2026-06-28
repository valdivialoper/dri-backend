import typing
from django.db import models, transaction
from rest_framework.exceptions import ValidationError
from apps.business.passports.models import PassportRequest, PassportType
from apps.business.passports.dependencies.person import get_person_service  # Ajusta si la ruta es diferente
from shared.managers import (
    ModelManager,
    CreateModelUseCaseMixin,
    UpdateModelUseCaseMixin,
    DeleteModelUseCaseMixin,
)


class _PassportRequestManager(
    CreateModelUseCaseMixin,
    UpdateModelUseCaseMixin,
    DeleteModelUseCaseMixin,
    ModelManager,
    model=PassportRequest,
):
    """
    Manager personalizado para PassportRequest con validaciones de negocio.

    Encapsula:
    - Validación de existencia de persona y tipo de pasaporte
    - Validación de tipos de trámite y solicitud
    - Operaciones transaccionales
    """

    default_error_messages = {
        "person_required": "La persona es obligatoria.",
        "person_not_found": "La persona no existe.",
        "passport_type_required": "El tipo de pasaporte es obligatorio.",
        "passport_type_not_found": "El tipo de pasaporte no existe.",
        "transact_type_required": "El tipo de trámite es obligatorio.",
        "transact_type_invalid": "El valor del tipo de trámite no es válido.",
        "request_type_required": "El tipo de solicitud es obligatorio.",
        "request_type_invalid": "El valor del tipo de solicitud no es válido.",
        "person_immutable": "La persona no puede modificarse después de crear la solicitud.",
    }

    @transaction.atomic
    def create(self, data: typing.Dict[str, typing.Any]) -> models.Model:
        """
        Crea una nueva solicitud de pasaporte con validaciones.

        Args:
            data: Dict con los campos de la solicitud

        Returns:
            Instancia del PassportRequest creado

        Raises:
            ValidationError: Si hay errores de validación
        """
        # Extraer datos
        person = data.get("person")
        passport_type = data.get("passport_type")
        transact_type = data.get("transact_type")
        request_type = data.get("request_type")
        journey_motivations = data.get("journey_motivations", "")

        # Obtener IDs si son instancias de modelo
        person_id = person.id if hasattr(person, "id") else person
        passport_type_id = passport_type.id if hasattr(passport_type, "id") else passport_type

        errors = {}

        # Validar persona
        if person_id:
            error = self.validate_person(person_id)
            if error:
                errors["person"] = error
        else:
            errors["person"] = self.default_error_messages["person_required"]

        # Validar tipo de pasaporte
        if passport_type_id:
            error = self.validate_passport_type(passport_type_id)
            if error:
                errors["passport_type"] = error
        else:
            errors["passport_type"] = self.default_error_messages["passport_type_required"]

        # Validar tipo de trámite
        if transact_type:
            error = self.validate_transact_type(transact_type)
            if error:
                errors["transact_type"] = error
        else:
            errors["transact_type"] = self.default_error_messages["transact_type_required"]

        # Validar tipo de solicitud
        if request_type:
            error = self.validate_request_type(request_type)
            if error:
                errors["request_type"] = error
        else:
            errors["request_type"] = self.default_error_messages["request_type_required"]

        if errors:
            raise ValidationError(errors)

        # Crear la solicitud
        passport_request = self.model(
            person_id=person_id,
            passport_type_id=passport_type_id,
            transact_type=transact_type,
            request_type=request_type,
            journey_motivations=journey_motivations,
        )
        passport_request.full_clean()
        passport_request.save()

        return passport_request

    def validate_person(self, person_id) -> typing.Optional[str]:
        """Valida que la persona exista."""
        if not get_person_service().exists_person(person_id):
            return self.default_error_messages["person_not_found"]
        return None

    def validate_passport_type(self, passport_type_id) -> typing.Optional[str]:
        """Valida que el tipo de pasaporte exista."""
        if not PassportType.objects.filter(id=passport_type_id).exists():
            return self.default_error_messages["passport_type_not_found"]
        return None

    def validate_transact_type(self, transact_type: str) -> typing.Optional[str]:
        """Valida que el tipo de trámite sea una opción válida."""
        if transact_type not in dict(PassportRequest.TransactTypesChoice.choices):
            return self.default_error_messages["transact_type_invalid"]
        return None

    def validate_request_type(self, request_type: str) -> typing.Optional[str]:
        """Valida que el tipo de solicitud sea una opción válida."""
        if request_type not in dict(PassportRequest.RequestTypesChoice.choices):
            return self.default_error_messages["request_type_invalid"]
        return None

    @transaction.atomic
    def update(
        self, instance: models.Model, data: typing.Dict[str, typing.Any]
    ) -> models.Model:
        """
        Actualiza una solicitud de pasaporte.

        Nota: No permite cambiar la persona asociada (es la FK crítica).
        """
        # Evitar que se cambie la persona
        if "person" in data:
            raise ValidationError({"person": self.default_error_messages["person_immutable"]})

        # Validar tipo de trámite si se envía
        if "transact_type" in data:
            error = self.validate_transact_type(data["transact_type"])
            if error:
                raise ValidationError({"transact_type": error})

        # Validar tipo de solicitud si se envía
        if "request_type" in data:
            error = self.validate_request_type(data["request_type"])
            if error:
                raise ValidationError({"request_type": error})

        # Validar tipo de pasaporte si se envía
        if "passport_type" in data:
            passport_type = data["passport_type"]
            passport_type_id = passport_type.id if hasattr(passport_type, "id") else passport_type
            error = self.validate_passport_type(passport_type_id)
            if error:
                raise ValidationError({"passport_type": error})

        # Actualizar campos
        for attr, value in data.items():
            setattr(instance, attr, value)

        instance.full_clean()
        instance.save()

        return instance

    # Métodos de consulta adicionales
    def get_by_person(self, person_id) -> models.QuerySet:
        """Obtiene todas las solicitudes de una persona."""
        return self.filter(person_id=person_id)

    def get_by_transact_type(self, transact_type: str) -> models.QuerySet:
        """Obtiene solicitudes por tipo de trámite."""
        return self.filter(transact_type=transact_type)

    def get_by_request_type(self, request_type: str) -> models.QuerySet:
        """Obtiene solicitudes por tipo de solicitud."""
        return self.filter(request_type=request_type)

    def get_by_passport_type(self, passport_type_id) -> models.QuerySet:
        """Obtiene solicitudes por tipo de pasaporte."""
        return self.filter(passport_type_id=passport_type_id)


# Instancia lista para usar
PassportRequestManager = _PassportRequestManager()