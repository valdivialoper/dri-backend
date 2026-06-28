from uuid import uuid4

from django.contrib import admin
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models

from apps.business.persons.models import Person
from apps.business.entity.models.country import Country
from apps.business.passports.models.passport import Passport

from shared.models import Historical


class VisaRequest(Historical, models.Model):
    """
    Modelo que representa una solicitud de visa.
    """

    class StatusChoice(models.TextChoices):
        PENDING = ("PENDING", "Pendiente")
        APPROVED = ("APPROVED", "Aprobada")
        REJECTED = ("REJECTED", "Rechazada")
        IN_REVIEW = ("IN_REVIEW", "En revisión")
        CANCELLED = ("CANCELLED", "Cancelada")
        EXPIRED = ("EXPIRED", "Vencida")

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        unique=True,
        default=uuid4,
        db_column="id_solicitud_visa",
    )

    person = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        related_name="visa_requests",
        db_column="id_persona",
    )

    passport = models.ForeignKey(
        Passport,
        on_delete=models.PROTECT,
        related_name="visa_requests",
        db_column="id_pasaporte",
    )

    destination_country = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,
        related_name="visa_requests",
        db_column="id_pais_destino",
    )

    start_date = models.DateField(
        db_column="fecha_inicio_viaje",
    )

    end_date = models.DateField(
        db_column="fecha_fin_viaje",
    )

    travel_motives = models.TextField(
        db_column="motivos_viaje",
    )

    status = models.CharField(
        max_length=20,
        choices=StatusChoice.choices,
        default=StatusChoice.PENDING,
        db_column="estado",
    )

    request_date = models.DateField(
        auto_now_add=True,
        db_column="fecha_solicitud",
    )

    def __str__(self):
        return f"{self.person} - {self.destination_country}"

    def clean(self):

        if (
            self.start_date
            and self.end_date
            and self.start_date > self.end_date
        ):
            raise ValidationError(
                "La fecha de inicio no puede ser mayor que la fecha de fin."
            )

        if (
            self.passport
            and self.start_date
            and self.passport.expiration_date < self.start_date
        ):
            raise ValidationError(
                "El pasaporte está vencido para la fecha del viaje."
            )

    class Meta:
        db_table = "solicitudes_visa"

        verbose_name = "Solicitud de Visa"

        verbose_name_plural = "Solicitudes de Visa"

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "person",
                    "passport",
                    "destination_country",
                    "start_date",
                ],
                name="uq_visa_request",
            )
        ]

    class Admin(admin.ModelAdmin):

        search_fields = (
            "person__full_name",
            "passport__passport_number",
            "destination_country__name",
            "travel_motives",
        )


class VisaAttachment(models.Model):
    """
    Documentos adjuntos opcionales.
    """

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        unique=True,
        default=uuid4,
        db_column="id_adjunto_visa",
    )

    visa_request = models.ForeignKey(
        VisaRequest,
        on_delete=models.CASCADE,
        related_name="attachments",
        db_column="id_solicitud_visa",
    )

    file = models.FileField(
        upload_to="visa_attachments/%Y/%m/%d/",
        validators=[
            FileExtensionValidator(
                allowed_extensions=[
                    "pdf",
                    "doc",
                    "docx",
                ]
            )
        ],
        db_column="archivo",
    )

    description = models.TextField(
        null=True,
        blank=True,
        db_column="descripcion",
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        db_column="fecha_subida",
    )

    def __str__(self):
        return f"{self.file.name}"

    class Meta:

        db_table = "adjuntos_visa"

        verbose_name = "Adjunto Visa"

        verbose_name_plural = "Adjuntos Visa"

    class Admin(admin.ModelAdmin):

        search_fields = (
            "description",
            "visa_request__person__full_name",
        )