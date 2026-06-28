import uuid

from django.contrib import admin
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models

from guardian.mixins import GuardianUserMixin


class UserManager(BaseUserManager):
    def create_superuser(self, email: str, username: str, password=None):
        """
        Crea un superusuario con email, nombre de usuario y contraseña
        """

        user = self.model(email=self.normalize_email(email), username=username)
        user.set_password(password)
        user.is_superuser = True
        user.save(using=self._db)
        return user


class User(GuardianUserMixin, PermissionsMixin, AbstractBaseUser):
    id = models.UUIDField(
        db_index=True,
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        db_column="id_usuario",
    )
    username = models.CharField(db_column="nombre_usuario", unique=True)
    email = models.EmailField(db_column="correo_electronico", unique=True)

    is_active = models.BooleanField(default=True, db_column="activo")
    is_enabled = models.BooleanField(default=True, db_column="habilitado")

    created_at = models.DateTimeField(auto_now_add=True, db_column="fecha_creacion")
    updated_at = models.DateTimeField(auto_now=True, db_column="fecha_actualizacion")

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return self.email

    @property
    def is_admin(self):
        return self.is_superuser

    @property
    def is_staff(self):
        "Is the user a member of staff?"
        # Simplest possible answer: All admins are staff
        return self.is_superuser

    class Meta:
        db_table = "auth_usuarios"
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

    class Admin(admin.ModelAdmin):
        search_fields = ["username", "email"]


class UserPerson(models.Model):

    user = models.OneToOneField(
        User,
        primary_key=True,
        on_delete=models.CASCADE,
        editable=False,
        related_name="person",
        db_column="id_usuario",
    )

    person_id = models.UUIDField(db_column="id_persona")

    def __str__(self):
        return f"{self.person_id} - {self.user}"

    class Meta:
        db_table_comment = "Almacena las personas que son usuarios del sistema"
        db_table = "auth_usuarios_persona"
        managed = True
        verbose_name = "Usuario Persona"
        verbose_name_plural = "Usuario Persona"
