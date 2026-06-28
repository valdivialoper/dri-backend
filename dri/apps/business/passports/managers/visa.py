import typing
from datetime import date

from django.db import models
from django.db import transaction
from rest_framework.exceptions import ValidationError

from apps.business.passports.models.visa import Visa
from apps.business.passports.models.passport import Passport
from apps.business.entity.models.country import Country
from apps.business.persons.models import Person

from shared.managers import (
    ModelManager,
    CreateModelUseCaseMixin,
    UpdateModelUseCaseMixin,
    DeleteModelUseCaseMixin,
)


class _VisaManager(
    CreateModelUseCaseMixin,
    UpdateModelUseCaseMixin,
    DeleteModelUseCaseMixin,
    ModelManager,
    model=Visa,
):

    default_error_messages = {
        "holder_required": "El titular es obligatorio.",
        "holder_not_found": "El titular no existe.",
        "passport_required": "El pasaporte es obligatorio.",
        "passport_not_found": "El pasaporte no existe.",
        "passport_expired": "El pasaporte está vencido para la fecha de emisión de la visa.",
        "country_required": "El país es obligatorio.",
        "country_not_found": "El país no existe.",
        "invalid_dates": "Las fechas no son válidas.",
        "invalid_validity_start": "La fecha de inicio de validez no puede ser mayor que la fecha de vencimiento.",
        "invalid_issue_date": "La fecha de emisión no puede ser posterior a la fecha de inicio de validez.",
        "invalid_expiration_date": "La fecha de vencimiento debe ser posterior a la fecha de emisión.",
        "duplicate_visa": "Ya existe una visa con los mismos datos.",
        "status_invalid": "El estado no es válido.",
    }

    @transaction.atomic
    def create(self, data: typing.Dict[str, typing.Any]) -> models.Model:
        holder = data.get("holder")
        passport = data.get("passport")
        country = data.get("country")
        issue_date = data.get("issue_date")
        validity_start_date = data.get("validity_start_date")
        expiration_date = data.get("expiration_date")
        status = data.get("status", Visa.StatusChoice.ACTIVE)

        holder_id = holder.id if hasattr(holder, "id") else holder
        passport_id = passport.id if hasattr(passport, "id") else passport
        country_id = country.id if hasattr(country, "id") else country

        errors = {}

        # HOLDER (TITULAR)
        if holder_id:
            error = self.validate_holder(holder_id)
            if error:
                errors["holder"] = error
        else:
            errors["holder"] = self.default_error_messages["holder_required"]

        # PASAPORTE
        if passport_id:
            error = self.validate_passport(passport_id, issue_date)
            if error:
                errors["passport"] = error
        else:
            errors["passport"] = self.default_error_messages["passport_required"]

        # PAÍS
        if country_id:
            error = self.validate_country(country_id)
            if error:
                errors["country"] = error
        else:
            errors["country"] = self.default_error_messages["country_required"]

        # FECHAS
        if issue_date and validity_start_date and expiration_date:
            errors.update(self.validate_dates(
                issue_date=issue_date,
                validity_start_date=validity_start_date,
                expiration_date=expiration_date
            ))

        # STATUS
        if status not in dict(Visa.StatusChoice.choices):
            errors["status"] = self.default_error_messages["status_invalid"]

        # DUPLICADOS
        exists = self.filter(
            holder_id=holder_id,
            passport_id=passport_id,
            country_id=country_id,
        ).exists()

        if exists:
            errors["duplicate"] = self.default_error_messages["duplicate_visa"]

        if errors:
            raise ValidationError(errors)

        visa = self.model(
            holder_id=holder_id,
            passport_id=passport_id,
            country_id=country_id,
            issue_date=issue_date,
            validity_start_date=validity_start_date,
            expiration_date=expiration_date,
            status=status,
        )

        visa.full_clean()
        visa.save()

        return visa

    def validate_holder(self, holder_id):
        if not Person.objects.filter(id=holder_id).exists():
            return self.default_error_messages["holder_not_found"]

    def validate_passport(self, passport_id, issue_date: date = None):
        try:
            passport = Passport.objects.get(pk=passport_id)
        except Passport.DoesNotExist:
            return self.default_error_messages["passport_not_found"]

        if issue_date and passport.expiration_date < issue_date:
            return self.default_error_messages["passport_expired"]

    def validate_country(self, country_id):
        if not Country.objects.filter(pk=country_id).exists():
            return self.default_error_messages["country_not_found"]

    def validate_dates(self, issue_date, validity_start_date, expiration_date):
        errors = {}

        if validity_start_date > expiration_date:
            errors["validity_start_date"] = self.default_error_messages["invalid_validity_start"]

        if issue_date > validity_start_date:
            errors["issue_date"] = self.default_error_messages["invalid_issue_date"]

        if expiration_date <= issue_date:
            errors["expiration_date"] = self.default_error_messages["invalid_expiration_date"]

        return errors

    @transaction.atomic
    def update(self, instance, data):
        # No permitir actualizar holder ni passport
        if "holder" in data:
            data.pop("holder")
        if "passport" in data:
            data.pop("passport")

        issue_date = data.get("issue_date", instance.issue_date)
        validity_start_date = data.get("validity_start_date", instance.validity_start_date)
        expiration_date = data.get("expiration_date", instance.expiration_date)

        errors = self.validate_dates(
            issue_date=issue_date,
            validity_start_date=validity_start_date,
            expiration_date=expiration_date
        )

        if errors:
            raise ValidationError(errors)

        for attr, value in data.items():
            setattr(instance, attr, value)

        instance.full_clean()
        instance.save()
        return instance

    def get_by_holder(self, holder_id):
        return self.filter(holder_id=holder_id)

    def get_by_passport(self, passport_id):
        return self.filter(passport_id=passport_id)

    def get_by_country(self, country_id):
        return self.filter(country_id=country_id)

    def get_by_status(self, status):
        return self.filter(status=status)

    def get_active(self):
        return self.filter(
            status=Visa.StatusChoice.ACTIVE,
            expiration_date__gte=date.today()
        )

    def get_expired(self):
        return self.filter(
            status=Visa.StatusChoice.EXPIRED,
            expiration_date__lt=date.today()
        )

    def get_valid_now(self):
        """Visa que son válidas en la fecha actual"""
        today = date.today()
        return self.filter(
            status=Visa.StatusChoice.ACTIVE,
            validity_start_date__lte=today,
            expiration_date__gte=today,
        )


VisaManager = _VisaManager()