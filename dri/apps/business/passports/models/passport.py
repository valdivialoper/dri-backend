from uuid import uuid4
from django.db import models
from django.contrib import admin
from django.core.exceptions import ValidationError
from apps.business.entity.models import Entity
from apps.business.persons.models import Person
from shared.models import Historical


from uuid import uuid4

from django.contrib import admin
from django.db import models
from django_elasticsearch_dsl import Document, fields
from django_elasticsearch_dsl.registries import registry

from apps.business.entity.models.province import Province, Municipality
from  apps.business.entity.models.country import Country
import uuid




class PassportType(models.Model):
    """
    Tipo de pasaporte en la organización DRI-CITMA.
    """
    id = models.UUIDField(
        primary_key=True,
        editable=False,
        unique=True,
        default=uuid4,
        db_column="id_tipo_pasaporte",
    )

    name = models.TextField(db_column="nombre")
    description = models.TextField(
        null=True,
        blank=True,
        db_column="descripcion",
    )
    
    def __str__(self):
        return self.name

    class Meta:
        db_table = "tipos_pasaporte"
        verbose_name = "Tipo de Pasaporte"
        verbose_name_plural = "Tipos de Pasaporte"


    class Admin(admin.ModelAdmin):
        search_fields = ["name", "abbreviated_name"]


class Passport(Historical, models.Model):
    """
    Modelo que representa un pasaporte asociado a una persona.
    
    Atributos:
        - id: UUID único (clave primaria)
        - person: FK a Person (obligatorio)
        - entity: FK a Entity (obligatorio - Centro)
        - passport_number: Número de pasaporte (único)
        - passport_type: Tipo (CORRIENTE, OFICIAL, DIPLOMATICO, SERVICIO, MATRIMONIO)
        - status: Estado (VIGENTE, POR_VENCER, VENCIDO, CUSTODIADO, EN_TRAMITE, ANULADO)
        - issue_date: Fecha de emisión
        - expiration_date: Fecha de vencimiento
        - observations: Observaciones (opcional)
        - created_at, updated_at: Auditoría automática
    """
    
    class PassportTypeChoice(models.TextChoices):
        CORRIENTE = ("CORRIENTE", "Corriente")
        OFICIAL = ("OFICIAL", "Oficial")
        DIPLOMATICO = ("DIPLOMATICO", "Diplomatico")
        SERVICIO = ("SERVICIO", "Servicio")
        MATRIMONIO = ("MATRIMONIO", "Matrimonio")
        
    class StatusChoice(models.TextChoices):
        VIGENTE = ("VIGENTE", "Vigente")
        POR_VENCER = ("POR_VENCER", "Por vencer")
        VENCIDO = ("VENCIDO", "Vencido")
        CUSTODIADO = ("CUSTODIADO", "Custodiado")
        EN_TRAMITE = ("EN_TRAMITE", "En trámite")
        ANULADO = ("ANULADO", "Anulado")
    
    id = models.UUIDField(
        primary_key=True,
        editable=False,
        unique=True,
        default=uuid4,
        db_column="id_pasaporte",
    )
    
    person = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        db_column="id_persona",
        related_name="passports",
    )
    
    passport_number = models.CharField(
        max_length=50,
        unique=True,
        db_column="numero_pasaporte",
    )
    
    passport_type = models.ForeignKey(
        PassportType,
        on_delete=models.CASCADE,
        related_name="passport_type",
        db_column="id_tipo_pasaporte",
        default=uuid.UUID,
    )
    
    status = models.CharField(
        max_length=20,
        choices=StatusChoice.choices,
        null=True,
        blank=True,
        db_column="estado",
    )
    
    issue_date = models.DateField(
        db_column="fecha_emision",
    )
    
    expiration_date = models.DateField(
        db_column="fecha_vencimiento",
    )
    
    observations = models.TextField(
        null=True,
        blank=True,
        db_column="observaciones",
    )
    
    def __str__(self):
        return f"{self.passport_number}"
    
    def clean(self):
        """Validaciones a nivel de modelo."""
        if self.issue_date > self.expiration_date:
            raise ValidationError(
                "La fecha de emisión no puede ser mayor que la fecha de vencimiento."
            )
    
    class Meta:
        db_table = "pasaportes"
        verbose_name = "Pasaporte"
        verbose_name_plural = "Pasaportes"
        constraints = [
            models.UniqueConstraint(
                fields=["passport_number"],
                name="uq_passport_number"
            )
        ]
        
    class Admin(admin.ModelAdmin):
        search_fields = (
        "passport_number",
        "person__full_name",
        "person__identity_number",
        "person__email",
    )