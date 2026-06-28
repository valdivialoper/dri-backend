import typing
from datetime import date

from django.db import models
from django.db import transaction
from rest_framework.exceptions import ValidationError

from apps.business.passports.models.visa_request import VisaRequest
from apps.business.passports.models.passport import Passport
from apps.business.entity.models.country import Country
from apps.business.persons.models import Person

from shared.managers import (
    ModelManager,
    CreateModelUseCaseMixin,
    UpdateModelUseCaseMixin,
    DeleteModelUseCaseMixin,
)


class _VisaRequestManager(
    CreateModelUseCaseMixin,
    UpdateModelUseCaseMixin,
    DeleteModelUseCaseMixin,
    ModelManager,
    model=VisaRequest,
):

    default_error_messages = {
        "person_required": "La persona es obligatoria.",
        "person_not_found": "La persona no existe.",
        "passport_required": "El pasaporte es obligatorio.",
        "passport_not_found": "El pasaporte no existe.",
        "passport_expired": "El pasaporte está vencido para la fecha del viaje.",
        "country_required": "El país destino es obligatorio.",
        "country_not_found": "El país destino no existe.",
        "invalid_dates": "La fecha de inicio no puede ser mayor que la fecha de fin.",
        "travel_motives_required": "Los motivos del viaje son obligatorios.",
        "duplicate_request": "Ya existe una solicitud con los mismos datos.",
        "status_invalid": "El estado no es válido.",
    }

    @transaction.atomic
    def create(self, data: typing.Dict[str, typing.Any]) -> models.Model:
        person = data.get("person")
        passport = data.get("passport")
        destination_country = data.get("destination_country")
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        travel_motives = data.get("travel_motives", "").strip()
        status = data.get("status", VisaRequest.StatusChoice.PENDING)

        person_id = person.id if hasattr(person, "id") else person
        passport_id = passport.id if hasattr(passport, "id") else passport
        country_id = destination_country.id if hasattr(destination_country, "id") else destination_country

        errors = {}

        # PERSONA
        if person_id:
            error = self.validate_person(person_id)
            if error:
                errors["person"] = error
        else:
            errors["person"] = self.default_error_messages["person_required"]

        # PASAPORTE
        if passport_id:
            error = self.validate_passport(passport_id, start_date)
            if error:
                errors["passport"] = error
        else:
            errors["passport"] = self.default_error_messages["passport_required"]

        # PAÍS
        if country_id:
            error = self.validate_country(country_id)
            if error:
                errors["destination_country"] = error
        else:
            errors["destination_country"] = self.default_error_messages["country_required"]

        # FECHAS
        if start_date and end_date:
            error = self.validate_dates(start_date, end_date)
            if error:
                errors["dates"] = error

        # MOTIVOS
        if not travel_motives:
            errors["travel_motives"] = self.default_error_messages["travel_motives_required"]

        # STATUS
        if status not in dict(VisaRequest.StatusChoice.choices):
            errors["status"] = self.default_error_messages["status_invalid"]

        # DUPLICADOS
        exists = self.filter(
            person_id=person_id,
            passport_id=passport_id,
            destination_country_id=country_id,
            start_date=start_date,
        ).exists()

        if exists:
            errors["duplicate"] = self.default_error_messages["duplicate_request"]

        if errors:
            raise ValidationError(errors)

        visa_request = self.model(
            person_id=person_id,
            passport_id=passport_id,
            destination_country_id=country_id,
            start_date=start_date,
            end_date=end_date,
            travel_motives=travel_motives,
            status=status,
        )

        visa_request.full_clean()
        visa_request.save()

        return visa_request

    def validate_person(self, person_id):
        if not Person.objects.filter(id=person_id).exists():
            return self.default_error_messages["person_not_found"]

    def validate_passport(self, passport_id, start_date: date = None):
        try:
            passport = Passport.objects.get(pk=passport_id)
        except Passport.DoesNotExist:
            return self.default_error_messages["passport_not_found"]

        if start_date and passport.expiration_date < start_date:
            return self.default_error_messages["passport_expired"]

    def validate_country(self, country_id):
        if not Country.objects.filter(pk=country_id).exists():
            return self.default_error_messages["country_not_found"]

    def validate_dates(self, start_date, end_date):
        if start_date > end_date:
            return self.default_error_messages["invalid_dates"]

    @transaction.atomic
    def update(self, instance, data):
        if "person" in data:
            data.pop("person")
        if "passport" in data:
            data.pop("passport")

        start_date = data.get("start_date", instance.start_date)
        end_date = data.get("end_date", instance.end_date)

        error = self.validate_dates(start_date, end_date)
        if error:
            raise ValidationError({"dates": error})

        for attr, value in data.items():
            setattr(instance, attr, value)

        instance.full_clean()
        instance.save()
        return instance

    def get_by_person(self, person_id):
        return self.filter(person_id=person_id)

    def get_by_status(self, status):
        return self.filter(status=status)

    def get_active(self):
        return self.filter(end_date__gte=date.today())


# 👇 Esto es lo que faltaba: la instancia pública con el nombre que usas en el código
VisaRequestManager = _VisaRequestManager()