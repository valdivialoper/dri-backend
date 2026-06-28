import uuid
from typing import Any
from django.db.models import Q
from django.contrib.contenttypes.models import ContentType
from rest_framework.reverse import reverse

from rest_framework.exceptions import ValidationError
from apps.business.account.dependencies.person import get_person_service

from django_rest_passwordreset.models import ResetPasswordToken
from django_rest_passwordreset.signals import reset_password_token_created

from apps.business.account.managers.user import UserManager
from apps.business.account.managers.user_role import UserRoleManager
from apps.business.account.models import User, UserRole, UserPerson
from apps.business.account.serializers.user import UserSerializer

from shared.utils import DjangoRestqlUtils


class UserService:
    def __init__(self):
        self._user_manager = UserManager
        self._user_role_manager = UserRoleManager
        self._restql_utils = DjangoRestqlUtils()

    def get_user_by_username_or_email(self, query: str) -> User | None:

        return self._user_manager.filter(Q(username=query) | Q(email=query)).first()

    def get_user_by_id(self, id: uuid.UUID) -> User | None:
        try:
            return self._user_manager.get(id=id)
        except User.DoesNotExist:
            return None

    def get_user_url_or_object_by_id(
        self, id: uuid.UUID, request, parsed_query=None
    ) -> str | dict[str, Any]:

        if parsed_query and self._restql_utils.has_fields(parsed_query):
            return UserSerializer(
                instance=self._user_manager.get(id=id),
                parsed_query=parsed_query,
                context={"request": request},
            ).data

        return reverse(
            viewname="user-detail",
            kwargs={"pk": id},
            request=request,
        )

    def get_user_by_person(self, person: uuid.UUID) -> User | None:
        try:
            user_person = UserPerson().objects.filter(person_id=person).first()
            if user_person:
                return self._user_manager.get(id=user_person.user.id)
        except User.DoesNotExist:
            return None

    def get_user_by_id_url(self, id, request):
        return reverse(
            viewname="user-detail",
            kwargs={"pk": id},
            request=request,
        )

    def get_user_url_by_person_id(
        self, person_id: uuid.UUID, request
    ) -> uuid.UUID | None:
        user = UserManager.get_by_person_id(person_id=person_id)
        if not user:
            return None
        return self.get_user_by_id_url(id=user.id, request=request)

    def get_person_by_user(self, user: uuid.UUID):
        try:
            user_person = UserPerson.objects.filter(user=user).first()
            if user_person:
                return get_person_service().get_person_object_by_id(
                    id=user_person.person_id
                )
        except User.DoesNotExist:
            return None

    def get_rol_by_user(self, user: uuid.UUID):
        return (
            UserRoleManager.filter(user=user).values_list("role", flat=True).distinct()
        )

    def create_user_role(self, person, email, role, innovation_ecosystem) -> User:

        if person:
            self.validate_person(person)

        instance = self._user_manager.create(
            email=email,
        )
        instance.save()
        user_person = UserPerson(user=instance, person_id=person)
        user_person.save()
        user_role = UserRole(user=instance, role=role)
        user_role.save()
        token = ResetPasswordToken.objects.create(user=instance)
        reset_password_token_created.send(
            sender=self.__class__,
            reset_password_token=token,
            registration=True,
            role=role,
        )
        return instance

    def validate_person(self, person):
        if not get_person_service().exists_person(person):
            raise ValidationError({"person": "No se encontró la persona"})
