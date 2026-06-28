from django.conf import settings
from django.contrib import admin
from django.db import models

from django.utils.translation import gettext_lazy as _

class UserRole(models.Model):
    """
    Relación entre un usuario y un rol.
    """
        
    class RoleChoices(models.TextChoices):
        """
        Lista de roles del sistema.
        """
        #pct
        PCT_HEAD = "PCT_HEAD", _("Presidente del Parque")
        PCT_VICE_HEAD = "PCT_VICE_HEAD", _("Vicepresidente del Parque")
        PCT_HEAD_OF_BUSINESS = "PCT_HEAD_OF_BUSINESS", _("Director de Negocios")
        PCT_BUSINESS_MANAGER = "PCT_BUSINESS_MANAGER", _("Gestor de Negocios")
        PCT_HEAD_OF_HR = "PCT_HEAD_OF_HR", _("Director de RRHH")
        PCT_HR_MANAGER = "PCT_HR_MANAGER", _("Gestor de RRHH")
        PCT_HEAD_OF_ECONOMIC = "PCT_HEAD_OF_ECONOMIC", _("Director de Economía")
        PCT_ECONOMIC_MANAGER = "PCT_ECONOMIC_MANAGER", _("Gestor de Economía")
        PCT_HEAD_OF_PROJECT = "PCT_HEAD_OF_PROJECT", _("Director de Proyectos")
        PCT_PROJECT_MANAGER = "PCT_PROJECT_MANAGER", _("Gestor de Proyectos")
        #cta
        CTA_HEAD = "CTA_HEAD", _("Presidente del CTA")
        CTA_SECRETARY = "CTA_SECRETARY", _("Secretario del CTA")
        CTA_EXPERT = "CTA_EXPERT", _("Experto del CTA")
        #project
        PROJECT_CHIEF = "PROJECT_CHIEF", _("Jefe de Proyecto")
        PROJECT_MANAGER = "PROJECT_MANAGER", _("Gestor de Proyecto")


    class RoleGroup(models.TextChoices):
        """
        Lista los grupos de roles del sistema.
        """

        PCT = "PCT", _("PCT")
        CTA = "CTA", _("CTA")
        PCT_PROJECT = "PCT_PROJECT", _("PCT_PROJECT")


    ROLES_GROUPS_DICT = {
        RoleGroup.PCT: [
            RoleChoices.PCT_HEAD,
            RoleChoices.PCT_VICE_HEAD,
            RoleChoices.PCT_HEAD_OF_BUSINESS,
            RoleChoices.PCT_BUSINESS_MANAGER,
            RoleChoices.PCT_HEAD_OF_HR,
            RoleChoices.PCT_HR_MANAGER,
            RoleChoices.PCT_HEAD_OF_ECONOMIC,
            RoleChoices.PCT_ECONOMIC_MANAGER,
            RoleChoices.PCT_HEAD_OF_PROJECT,
            RoleChoices.PCT_PROJECT_MANAGER
        ],
        RoleGroup.CTA: [
            RoleChoices.CTA_HEAD,
            RoleChoices.CTA_SECRETARY,
            RoleChoices.CTA_EXPERT
        ],
        RoleGroup.PCT_PROJECT: [
            RoleChoices.PROJECT_CHIEF,
            RoleChoices.PROJECT_MANAGER
        ],
    }



    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="roles_user",
        db_column="id_usuario",
    )
    role = models.TextField(
        choices=RoleChoices.choices,
        db_column="codigo",
    )

    def __str__(self):
        return f"{self.user} es {self.role}"

    class Meta:
        db_table = "auth_usuarios_roles"
        verbose_name = "Usuario - Rol"
        verbose_name_plural = "Usuarios - Roles"


    class Admin(admin.ModelAdmin):
        pass
