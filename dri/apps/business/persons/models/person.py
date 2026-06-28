from datetime import datetime
from uuid import uuid4

from django.db import models
from simple_history.admin import SimpleHistoryAdmin

from django_elasticsearch_dsl import Document
from django_elasticsearch_dsl.registries import registry

from apps.business.entity.models import Entity, Province, Municipality, Country
from shared.models import Historical


class Person(Historical, models.Model):

    # =========================
    # ENUMS
    # =========================
    class IdentityDocumentChoice(models.TextChoices):
        PASSPORT = ("PASSPORT", "Pasaporte")
        IDENTITY_CARD = ("IDENTITY_CARD", "Carnet de identidad")

    class SexChoice(models.TextChoices):
        MALE = ("MALE", "Masculino")
        FEMALE = ("FEMALE", "Femenino")

    class SkinColorChoice(models.TextChoices):
        WHITE = ("WHITE", "Blanco")
        BLACK = ("BLACK", "Negro")
        ALVINA = ("ALVINA", "Alvina")
        MULATTO = ("MULATTO", "Mulata")
        YELLOW = ("YELLOW", "Amarilla")

    class HairColorChoice(models.TextChoices):
        BLACK = ("BLACK", "Negro")
        BROWN = ("BROWN", "Castaño")
        BLONDE = ("BLONDE", "Rubio")
        RED = ("RED", "Pelirrojo")
        GRAY = ("GRAY", "Canoso")
        OTHER = ("OTHER", "Otro")

    class EyesColorChoice(models.TextChoices):
        LIGHT = ("LIGHT", "Claros")
        BLACK = ("BLACK", "Negros")
        BROWN = ("BROWN", "Pardos")

    # =========================
    # IDENTIFICACIÓN
    # =========================
    id = models.UUIDField(
        primary_key=True,
        editable=False,
        unique=True,
        default=uuid4,
        db_column="id_persona",
    )

    name = models.TextField(max_length=100, db_column="nombre")
    last_name = models.TextField(max_length=100, db_column="apellidos")

    identity_card_number = models.CharField(
        max_length=20,
        unique=True,
        db_column="numero_carnet_identidad",
        default=""
    )

    identity_card_serial = models.CharField(
        max_length=20,
        null=True,
        db_column="serie_carnet_identidad",
    )

    # Padres
    mother_full_name = models.TextField(null=True, db_column="nombre_madre")
    father_full_name = models.TextField(null=True, db_column="nombre_padre")

    # =========================
    # DOCUMENTOS CIVILES
    # =========================
    birth_volume = models.CharField(max_length=20, null=True, db_column="tomo_nacimiento")
    birth_folio = models.CharField(max_length=20, null=True, db_column="folio_nacimiento")
    civil_registry = models.TextField(null=True, db_column="registro_civil")

    consular_registration_number = models.CharField(
        max_length=50,
        null=True,
        db_column="numero_inscripcion_consular",
    )

    consular_registration_date = models.DateField(
        null=True,
        db_column="fecha_inscripcion_consular",
    )

    # =========================
    # CONTACTO
    # =========================
    email = models.EmailField(
        null=True,
        unique=True,
        db_column="correo_electronico",
    )

    phone = models.TextField(null=True, db_column="telefono")

    # =========================
    # LABORAL
    # =========================
    entity = models.ForeignKey(
        Entity,
        null=True,
        on_delete=models.SET_NULL,
        db_column="id_entidad",
        related_name="persons",
    )

    position = models.CharField(
        max_length=150,
        null=True,
        db_column="cargo",
    )

    # =========================
    # FOTOGRAFÍA
    # =========================
    photo = models.ImageField(
        upload_to="persons/photos/",
        null=True,
        blank=True,
        db_column="foto",
    )

    # =========================
    # DATOS FÍSICOS
    # =========================
    sex = models.TextField(
        choices=SexChoice.choices,
        null=True,
        db_column="sexo",
    )

    skin_color = models.TextField(
        choices=SkinColorChoice.choices,
        null=True,
        db_column="color_piel",
    )

    eyes_color = models.TextField(
        choices=EyesColorChoice.choices,
        null=True,
        default=EyesColorChoice.LIGHT,
        db_column="color_ojos",
    )

    hair_color = models.TextField(
        choices=HairColorChoice.choices,
        null=True,
        db_column="color_cabello",
    )
    height = models.FloatField(
        null=True,
        db_column="estatura",
    )

    special_characteristics = models.TextField(
        null=True,
        db_column="caracteristicas_especiales",
    )

    date_of_birth = models.DateField(
        null=True,
        db_column="fecha_nacimiento",
    )

    # =========================
    # DIRECCIÓN ACTUAL
    # =========================
    current_province = models.ForeignKey(
        Province,
        null=True,
        on_delete=models.SET_NULL,
        related_name="current_persons",
        db_column="provincia_actual",
    )

    current_municipality = models.ForeignKey(
        Municipality,
        null=True,
        on_delete=models.SET_NULL,
        related_name="current_persons",
        db_column="municipio_actual",
    )

    current_street = models.TextField(null=True, db_column="calle_actual")
    current_house_number = models.CharField(max_length=10, null=True, db_column="numero_vivienda_actual")
    current_between_streets = models.TextField(null=True, db_column="entre_calles_actual")
    current_neighborhood = models.TextField(null=True, db_column="reparto_actual")

    # =========================
    # DIRECCIÓN ORIGEN
    # =========================
    origin_province = models.ForeignKey(
        Province,
        null=True,
        on_delete=models.SET_NULL,
        related_name="origin_persons",
        db_column="provincia_origen",
    )

    origin_municipality = models.ForeignKey(
        Municipality,
        null=True,
        on_delete=models.SET_NULL,
        related_name="origin_persons",
        db_column="municipio_origen",
    )

    origin_street = models.TextField(null=True, db_column="calle_origen")
    origin_house_number = models.CharField(max_length=10, null=True, db_column="numero_vivienda_origen")
    origin_between_streets = models.TextField(null=True, db_column="entre_calles_origen")
    origin_neighborhood = models.TextField(null=True, db_column="reparto_origen")

    # =========================
    # MÉTODOS
    # =========================
    @property
    def age(self):
        if not self.date_of_birth:
            return None

        today = datetime.today()
        age = today.year - self.date_of_birth.year

        if (
            today.month < self.date_of_birth.month
            or (
                today.month == self.date_of_birth.month
                and today.day < self.date_of_birth.day
            )
        ):
            age -= 1

        return age

    def __str__(self):
        return f"{self.name} ({self.email})"

    class Meta:
        db_table = "personas"
        verbose_name = "persona"
        verbose_name_plural = "personas"

    class Admin(SimpleHistoryAdmin):
        search_fields = ("name", "identity_card_number")


# =========================================================
# ELASTICSEARCH
# =========================================================
@registry.register_document
class PersonDocument(Document):

    class Index:
        name = "persons"
        settings = {
            "number_of_shards": 1,
            "number_of_replicas": 0,
        }

    class Django:
        model = Person
        fields = [
            "identity_card_number",
            "email",
            "phone",
            "sex",
            "skin_color",
            "hair_color",
        ]