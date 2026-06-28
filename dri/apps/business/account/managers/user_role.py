from dataclasses import dataclass

from django.conf import settings
from django.db.models import QuerySet


from apps.business.account.models import UserRole, User
from shared.managers import ModelManager


class _UserRoleManager(ModelManager, model=UserRole):

    def has_role(self, user: User, role) -> bool:
        return self.filter(user=user, role=role).exists()

    def get_roles_for(self, user: settings.AUTH_USER_MODEL) -> QuerySet[UserRole]:
        return self.filter(user=user).values_list("role", flat=True).distinct()


UserRoleManager = _UserRoleManager()
