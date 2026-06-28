from uuid import uuid4

from django.contrib import admin
from django.core.exceptions import ValidationError
from django.db import models

from apps.business.persons.models import Person
from apps.business.entity.models.country import Country
from apps.business.passports.models.passport import Passport

from shared.models import Historical


class Visa(Historical, models.Model):
    """
    Modelo que representa una visa emitida.
    """

    class StatusChoice(models.TextChoices):
        ACTIVE = ("ACTIVE", "Activa")
        EXPIRED = ("EXPIRED", "Vencida")
        CANCELLED = ("CANCELLED", "Cancelada")
        SUSPENDED = ("SUSPENDED", "Suspendida")

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        unique=True,
        default=uuid4,
        db_column="id_visa",
    )

    holder = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        related_name="visas",
        db_column="id_titular",
        help_text="Persona titular de la visa",
    )

    passport = models.ForeignKey(
        Passport,
        on_delete=models.PROTECT,
        related_name="visas",
        db_column="id_pasaporte",
        help_text="Pasaporte asociado a la visa",
    )

    country = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,
        related_name="visas",
        db_column="id_pais",
        help_text="País que emitió la visa",
    )

    issue_date = models.DateField(
        db_column="fecha_emision",
        help_text="Fecha en que fue emitida la visa",
    )

    validity_start_date = models.DateField(
        db_column="fecha_inicio_validez",
        help_text="Fecha desde la cual la visa es válida",
    )

    expiration_date = models.DateField(
        db_column="fecha_vencimiento",
        help_text="Fecha de expiración de la visa",
    )

    status = models.CharField(
        max_length=20,
        choices=StatusChoice.choices,
        default=StatusChoice.ACTIVE,
        db_column="estado",
        help_text="Estado actual de la visa",
    )

    def __str__(self):
        return f"{self.holder} - {self.country} - {self.issue_date}"

    def clean(self):
        """
        Validaciones del modelo:
        - La fecha de inicio de validez no puede ser mayor que la fecha de vencimiento
        - La fecha de emisión no puede ser posterior a la fecha de inicio de validez
        - La fecha de vencimiento debe ser posterior a la fecha de emisión
        - El pasaporte debe estar vigente en la fecha de emisión (opcional)
        """
        errors = {}

        # Validar fechas nulas
        if not self.issue_date:
            errors['issue_date'] = "La fecha de emisión es obligatoria."
        if not self.validity_start_date:
            errors['validity_start_date'] = "La fecha de inicio de validez es obligatoria."
        if not self.expiration_date:
            errors['expiration_date'] = "La fecha de vencimiento es obligatoria."

        if errors:
            raise ValidationError(errors)

        # Validar que validity_start_date no sea mayor que expiration_date
        if self.validity_start_date and self.expiration_date:
            if self.validity_start_date > self.expiration_date:
                raise ValidationError({
                    'validity_start_date': "La fecha de inicio de validez no puede ser mayor que la fecha de vencimiento."
                })

        # Validar que issue_date no sea posterior a validity_start_date
        if self.issue_date and self.validity_start_date:
            if self.issue_date > self.validity_start_date:
                raise ValidationError({
                    'issue_date': "La fecha de emisión no puede ser posterior a la fecha de inicio de validez."
                })

        # Validar que expiration_date sea posterior a issue_date
        if self.issue_date and self.expiration_date:
            if self.expiration_date <= self.issue_date:
                raise ValidationError({
                    'expiration_date': "La fecha de vencimiento debe ser posterior a la fecha de emisión."
                })

        # Validar que el pasaporte esté vigente en la fecha de emisión (opcional)
        if self.passport and self.issue_date:
            if self.passport.expiration_date < self.issue_date:
                raise ValidationError({
                    'issue_date': f"El pasaporte {self.passport.passport_number} ya estaba vencido en la fecha de emisión de la visa."
                })

    def save(self, *args, **kwargs):
        self.full_clean()  # Ejecuta validaciones antes de guardar
        super().save(*args, **kwargs)

    class Meta:
        db_table = "visas"
        verbose_name = "Visa"
        verbose_name_plural = "Visas"
        
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "holder",
                    "passport",
                    "country",
                ],
                name="uq_visa_holder_passport_country",
            ),
            models.CheckConstraint(
                check=models.Q(expiration_date__gt=models.F("issue_date")),
                name="ch_visa_expiration_date_after_issue_date",
            ),
            models.CheckConstraint(
                check=models.Q(validity_start_date__lte=models.F("expiration_date")),
                name="ch_visa_validity_start_before_expiration",
            ),
        ]

    class Admin(admin.ModelAdmin):
        list_display = (
            "id",
            "holder",
            "passport",
            "country",
            "issue_date",
            "validity_start_date",
            "expiration_date",
            "status",
        )
        list_filter = (
            "status",
            "country",
            "issue_date",
            "expiration_date",
        )
        search_fields = (
            "holder__full_name",
            "passport__passport_number",
            "country__name"
        )
        readonly_fields = ("id",)
        date_hierarchy = "expiration_date"
        ordering = ("-expiration_date",)