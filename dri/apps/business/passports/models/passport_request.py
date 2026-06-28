from uuid import uuid4
import uuid
from django.contrib import admin
from django.db import models
from django_elasticsearch_dsl import Document, fields
from django_elasticsearch_dsl.registries import registry
from apps.business.persons.models import Person
from shared.models import Historical
from apps.business.passports.models.passport import PassportType

class PassportRequest(Historical, models.Model):
    """
    Solicitud de pasaporte asociada a las misiones en la DRI-CITMA.
    """

    class TransactTypesChoice(models.TextChoices):
        CONFECCION = ("CONFECCION", "Confección")
        PRORROGA = ("PRORROGA", "Prórroga")

    class RequestTypesChoice(models.TextChoices):
        REGULAR = ("REGULAR","Regular")
        IMMEDIATE = ("IMMEDIATE","Inmediata")


    id = models.UUIDField(
        primary_key=True,
        editable=False,
        unique=True,
        default=uuid4,
        db_column="id_solicitud_pasaporte",
    )

    person = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        db_column="id_persona",
        related_name="passport_requests",
    )

    transact_type = models.TextField(
        choices=TransactTypesChoice.choices,
                db_column="tipo_tramite",
    ) 

    request_type = models.TextField(
        choices=RequestTypesChoice.choices,
                db_column="tipo_solicitud",
    )  

    passport_type = models.ForeignKey(
        PassportType,
        on_delete=models.CASCADE,
        related_name="passport_type_id",
        db_column="id_tipo_pasaporte",
        default=uuid.UUID,
    )
    
    journey_motivations = models.TextField(null=True, db_column="motivos_viaje")
    
    def __str__(self):
        return self.transact_type

    class Meta:
        db_table = "solicitudes_pasaporte"
        verbose_name = "Solicitud de Pasaporte"
        verbose_name_plural = "Solicitudes de Pasaporte"


    class Admin(admin.ModelAdmin):
        search_fields = ["name", "abbreviated_name"]