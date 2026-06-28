from uuid import uuid4
from django.contrib import admin
from django.db import models
from djrichtextfield.models import RichTextField
from apps.business.persons.models.person import Person
from apps.business.missions.models.mission_request import MissionRequest
from apps.business.entity.models.country import Country

class ExhibitI(models.Model):
    # Choices para tipos de financiamiento
    class FinancingType(models.TextChoices):
        TICKET = ("TICKET", "Pasaje")
        MEAL = ("MEAL", "Dieta")
        HOTEL = ("HOTEL", "Hotel")
        TAX = ("TAX", "Impuesto")
        VISA = ("VISA", "Visa")
        INSURANCE = ("INSURANCE", "Seguro")
        TRANSPORT = ("TRANSPORT", "Transporte")
        REGISTRATION = ("REGISTRATION", "Inscripción")
        OTHER = ("OTHER", "Otro")

    class MissionType(models.TextChoices):
        GOVERNMENT = ("GOVERNMENT", "Gubernamental")
        COOPERATION = ("COOPERATION", "Cooperaciòn")
        COMERCIAL = ("COMERCIAL", "Comercial")
        DEGREE = ("DEGREE", "Superaciòn")
        PROFESSIONAL_EXPERT = ("PROFESSIONAL_EXPERT", "Profesional o experto")

    class MissionRequestStatus(models.TextChoices):
        IN_PROCESS = ("IN_PROCESS", "En proceso")
        APPROVED = ("APPROVED", "Aprobada")
    
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    mission_request = models.OneToOneField(
        MissionRequest,
        on_delete=models.CASCADE,
        db_column="id_solicitud_mision",
        related_name="exhibit_i",
        verbose_name="Solicitud de Misión"
    )
    
    # Tipo de mision
    mission_type = models.TextField(
        choices=MissionType.choices,
        null=True,
        blank=True,
        db_column="tipo_mision",
    )

    # Informacion del solicitante
    person = models.ForeignKey(
        Person,
        on_delete=models.SET_NULL,
        db_column="id_persona",
        related_name="exhibits_i",
        null=True,
        blank=True,
    )

    status = models.TextField(
        choices=MissionRequestStatus.choices,
        default=MissionRequestStatus.IN_PROCESS,
        db_column="estado",
    )
    
    # Actividad y justificacion
    activity_name = models.TextField(db_column="nombre_actividad")
    
    agreement = RichTextField(db_column="acuerdo_o_convenio")
    
    argumentation = RichTextField(db_column="argumentacion")
    
    # Informacion de destino
    country = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,
        related_name="anexos_I",
        db_column="id_pais",
        help_text="País de destino",
    )

    city = models.TextField(db_column="ciudad")

    control_entity = models.TextField(db_column="organo_control")

    vaccination_scheme = models.TextField(db_column="esquema_vacunacion")

    # Fechas de la actividad
    activity_date = models.DateTimeField(db_column="fecha_actividad")

    out_date = models.DateTimeField(db_column="fecha_salida")

    return_date = models.DateTimeField(db_column="fecha_regreso")

    total_journey_days = models.IntegerField(db_column="total_dias_exterior")

    total_outs_days = models.IntegerField(db_column="total_salidas_exterior")

    total_journey_days_in_year = models.IntegerField(db_column="total_dias_exterior_anno")
    
    # Financiamiento
    financing_types = models.JSONField(
        default=list,
        db_column="tipos_financiamiento",
        help_text="Array de tipos de financiamiento: pasaje, dieta, hotel, impuesto, visa, seguro, transporte, inscripcion u otro"
    )
    
    financing_sources = models.JSONField(
        default=list,
        db_column="fuentes_financiamiento",
        help_text="Array de fuentes de financiamiento"
    )
    
    def save(self, *args, **kwargs):
        # Asignar automáticamente el UUID del MissionRequest al campo mission_request_id
        if self.mission_request:
            self.mission_request_id = self.mission_request.solicitud_mision_id
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"ExhibitI - {self.mission_request_id}"

    class Meta:
        db_table = "exhibit_i"
        verbose_name = "Exhibit I"
        verbose_name_plural = "Exhibit I"

    class Admin(admin.ModelAdmin):
        search_fields = ["mission_request_id"]
        list_display = ["id", "mission_request_id", "activity_name", "status"]