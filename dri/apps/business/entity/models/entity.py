from uuid import uuid4

from django.contrib import admin
from django.db import models
from django_elasticsearch_dsl import Document, fields
from django_elasticsearch_dsl.registries import registry

from apps.business.entity.models.province import Province, Municipality
from  apps.business.entity.models.country import Country




class Entity(models.Model):
    """
    Entidad o institución involucrada en proyectos de PCT.
    """

    class EntityTypesChoice(models.TextChoices):
        NATIONAL_COMPANY = ("NATIONAL_COMPANY","Entidad Nacional")
        FOREIGN_COMPANY = ("FOREIGN_COMPANY","Entidad Estrangera")

    email = models.EmailField(null=True, db_column="correo_electronico")
    contact_phone = models.TextField(null=True, db_column="telefono_contacto")
    web_site = models.URLField(blank=True, null=True, db_column="sitio_web")
    general_manager_name = models.TextField(
        null=True, db_column="nombre_director_general"
    )
    country = models.ForeignKey(
        Country, null=True, db_column="id_pais", on_delete=models.SET_NULL
    )   
    type = models.TextField(
        choices=EntityTypesChoice.choices,
                db_column="tipo",
    )     
    code = models.TextField(db_column="code_duine")
    name = models.TextField(db_column="name")
    short_name = models.TextField(null=True, db_column="short_name")
    abbreviated_name = models.TextField(null=True, db_column="abbreviated_name")
    legal_domicile = models.TextField(null=True, db_column="legal_domicile")
    dpa = models.CharField(db_column="dpa")
    province = models.ForeignKey(
        Province, null=True, db_column="province", on_delete=models.SET_NULL
    )
    municipality = models.ForeignKey(
        Municipality, null=True, db_column="municipality", on_delete=models.SET_NULL
    )
    nae = models.CharField(db_column="nae", null=True)
    nae_description = models.CharField(db_column="nae_description", null=True)
    cnae = models.CharField(db_column="cnae", null=True)
    cnae_description = models.CharField(db_column="cnae_description", null=True)
    forg = models.TextField(null=True, editable=False, db_column="forg")
    forg_description = models.TextField(
        null=True, editable=False, db_column="forg_description"
    )

    def __str__(self):
        return self.name

    class Meta:
        db_table = "entidades"
        verbose_name = "Entidad"
        verbose_name_plural = "Entidades"


    class Admin(admin.ModelAdmin):
        search_fields = ["name", "abbreviated_name"]

