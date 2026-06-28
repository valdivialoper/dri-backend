import typing
from datetime import date
from django.db import models, transaction
from rest_framework.exceptions import ValidationError
from apps.business.passports.models import Passport, PassportType

from apps.business.passports.dependencies.person import get_person_service

from shared.managers import (
    ModelManager,
    CreateModelUseCaseMixin,
    UpdateModelUseCaseMixin,
    DeleteModelUseCaseMixin,
)
 
class _PassportTypeManager(
    CreateModelUseCaseMixin,
    UpdateModelUseCaseMixin,
    ModelManager,
    model=PassportType,
):
    pass

PassportTypeManager = _PassportTypeManager()

class PassportManager(
    CreateModelUseCaseMixin,
    UpdateModelUseCaseMixin,
    DeleteModelUseCaseMixin,
    ModelManager,
    model=Passport,
):
    """
    Manager personalizado para Passport con validaciones de negocio.

    Encapsula:
    - Validación de número único
    - Validación de fechas
    - Validación de relaciones
    - Operaciones transaccionales
    """

    default_error_messages = {
        "passport_number_exists": "El número de pasaporte ya existe.",
        "passport_number_required": "El número de pasaporte es obligatorio.",
        "invalid_dates": "La fecha de emisión no puede ser mayor que la fecha de vencimiento.",
        "person_required": "La persona es obligatoria.",
        "person_not_found": "La persona no existe.",
        "status_required": "El campo 'status' es obligatorio.",
        "status_invalid": "El valor de 'status' no es válido.",
        "status_immutable": "El campo 'status' no es modificable.",
    }

    @transaction.atomic
    def create(self, data: typing.Dict[str, typing.Any]) -> models.Model:
        """
        Crea un nuevo pasaporte con validaciones.

        Args:
            data: Dict con los campos del pasaporte

        Returns:
            Instancia del Passport creado

        Raises:
            ValidationError: Si hay errores de validación
        """
        # Extraer datos
        passport_number = data.get("passport_number", "").strip()
        person = data.get("person")
        issue_date = data.get("issue_date")
        expiration_date = data.get("expiration_date")
        passport_type = data.get("passport_type")
        observations = data.get("observations", "")
        status = data.get("status")

        # Obtener IDs si son instancias de modelo
        person_id = person.id if hasattr(person, "id") else person

        # Acumular errores
        errors = {}

        # Validar número de pasaporte
        if passport_number is not None:
            error = self.validate_passport_number(passport_number)
            if error:
                errors["passport_number"] = error
        else:
            errors["passport_number"] = self.default_error_messages[
                "passport_number_required"
            ]

        # Validar persona
        if person_id is not None:
            error = self.validate_person(person_id)
            if error:
                errors["person"] = error
        else:
            errors["person"] = self.default_error_messages["person_required"]

        # Validar fechas
        if issue_date and expiration_date:
            error = self.validate_dates(issue_date, expiration_date)
            if error:
                errors["dates"] = error
                
        # Validar status
        if not status:
            errors["status"] = self.default_error_messages["status_required"]
        else:
            error = self.validate_status(status)
            if error:
                errors["status"] = error

        # Lanzar errores acumulados
        if errors:
            raise ValidationError(errors)

        # Crear el pasaporte
        passport = self.model(
            person_id=person_id,
            passport_number=passport_number,
            passport_type=passport_type,
            issue_date=issue_date,
            expiration_date=expiration_date,
            observations=observations,
            status=status
        )
        passport.full_clean()  # Ejecuta clean() del modelo
        passport.save()

        return passport

    def validate_passport_number(self, passport_number: str) -> bool:
        """Valida que el número de pasaporte sea único."""
        if self.filter(passport_number=passport_number).exists():
            return self.default_error_messages["passport_number_exists"]

    def validate_dates(self, issue_date: date, expiration_date: date) -> bool:
        """Valida que la fecha de emisión no sea mayor que la fecha de vencimiento."""
        if not issue_date <= expiration_date:
            return self.default_error_messages["invalid_dates"]

    def validate_person(self, person_id) -> bool:
        """Valida que la persona exista."""
        if not get_person_service().exists_person(person_id):
            return self.default_error_messages["person_not_found"]
    
    def validate_status(self, status) -> bool:
        """Valida que el status sea válido."""
        if status not in dict(Passport.StatusChoice.choices):
            return self.default_error_messages["status_invalid"]

    @transaction.atomic
    def update(
        self, instance: models.Model, data: typing.Dict[str, typing.Any]
    ) -> models.Model:
        """
        Actualiza un pasaporte.

        Nota: No permite cambiar person (es la FK crítica)
        """
        # Evitar que se cambie la person
        if "person" in data:
            data.pop("person")
            
        # Evitar que se cambie el status
        if "status" in data and data["status"] != instance.status:
            raise ValidationError({
                "status": self.default_error_messages["status_immutable"]
            })

        # Validar fechas si se están actualizando
        issue_date = data.get("issue_date", instance.issue_date)
        expiration_date = data.get("expiration_date", instance.expiration_date)

        error = self.validate_dates(issue_date, expiration_date)
        if error:
            raise ValidationError({"dates": error})

        # Validar unicidad de número si cambia
        new_passport_number = data.get("passport_number")
        if new_passport_number and new_passport_number != instance.passport_number:
            error = self.validate_passport_number(new_passport_number)
            if error:
                raise ValidationError({"passport_number": error})

        # Actualizar campos
        for attr, value in data.items():
            setattr(instance, attr, value)

        instance.full_clean()
        instance.save()

        return instance

    def get_by_person(self, person_id) -> models.QuerySet:
        """Obtiene todos los pasaportes de una persona."""
        return self.filter(person_id=person_id)

    def get_by_passport_number(self, passport_number: str):
        """Obtiene un pasaporte por número."""
        return self.get(passport_number=passport_number)

    def get_expired(self) -> models.QuerySet:
        """Obtiene todos los pasaportes vencidos."""
        return self.filter(expiration_date__lt=date.today())

    def get_active(self) -> models.QuerySet:
        """Obtiene todos los pasaportes vigentes."""
        return self.filter(expiration_date__gte=date.today())
    
    def get_by_status(self, status: str) -> models.QuerySet:
        """Obtiene pasaportes por estado específico."""
        return self.filter(status=status)
