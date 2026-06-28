from django.db import transaction
from django.db.models import Q
from rest_framework.exceptions import ValidationError
from apps.business.account.dependencies.person import get_person_service
from apps.business.account.managers.user_role import UserRoleManager
from apps.business.account.models.user import User, UserPerson
from shared.managers import ModelManager

import random
import re
import string
import typing
import uuid

import unicodedata
from django.contrib.auth.hashers import make_password
from django.db import transaction


class _UserManager(ModelManager, model=User):

    @transaction.atomic
    def create(self, email: str) -> User:
        instance = User.objects.filter(email=email).first()
        if instance is None:
            password = str(email)
            username = self.generate_unique_username(email)
            instance: User = User(
                email=email, password=make_password(password), username=username
            )
            instance.save()
        return instance

    @transaction.atomic
    def update(self, instance: User, data: typing.Dict[str, typing.Any]) -> User:
        password = data.get("password")
        instance.set_password(password)
        return super().update(instance, data)

    def create_superuser(self, email: str, username: str, password=None):
        """
        Crea un superusuario con email, nombre de usuario y contraseña
        """

        user = self.model(email=self.normalize_email(email), username=username)
        user.set_password(password)
        user.is_superuser = True
        user.save(using=self._db)
        return user

    def get_by_username_or_email(self, query: str) -> User | None:
        """
        Devuelve un usuario por el nombre de usuario o el correo electrónico.

        :param query: nombre de usuario o correo electrónico
        :return: instancia de modelo User o None en caso de que no se encuentre.
        """

        return self.filter(Q(username=query) | Q(email=query)).first()

    # noinspection PyMethodMayBeStatic
    def get_by_person_id(self, person_id) -> User | None:
        """
        Devuelve un usuario a partir de un ID de persona

        :param person_id: ID de persona
        :return: usuario o None en caso de que la persona no tenga usuario o no exista
        """

        return self.filter(person__person_id=person_id).first()

    # noinspection PyMethodMayBeStatic
    def get_person_id_of_user(self, user: User) -> str | None:
        """
        Devuelve el ID de persona del usuario

        :param user: usuario
        :return: ID de persona del usuario o None en caso de que el usuario no esté asociado a una persona
        """

        if hasattr(user, "person"):
            return user.person.person_id

        return None

    def get_by_natural_key(self, username):
        return self.get(**{self.model.USERNAME_FIELD: username})

    def generate_username(self, email) -> str:
        local_part = email.split("@")[0]
        normalized = "".join(
            c
            for c in unicodedata.normalize("NFD", local_part)
            if unicodedata.category(c) != "Mn" or c == "ñ" or c == "Ñ"
        )
        cleaned = re.sub(r"[^a-zA-Z0-9ñÑ]", "", normalized)
        return cleaned.lower()

    def generate_unique_username(self, email) -> str:

        base_username = self.generate_username(email)
        chars = string.ascii_letters + string.digits
        username = f"{base_username}-{''.join(random.choices(chars, k=4))}"

        return username


UserManager = _UserManager()
