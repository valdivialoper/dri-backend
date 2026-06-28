from apps.business.account.managers import UserRoleManager
from apps.business.account.models import User
from apps.business.account.models.role import RoleChoices


class PermissionsService:
    """
    Servicio de permisos y roles de usuario

    """

    def __init__(self, user: User):
        self.user = user

    def has_roles(self, roles: list[RoleChoices], any: bool = False) -> bool:
        """
        Verifica si el usuario contiene una lista de roles dada.

        :param roles: listado de roles
        :param any: verifica si cumple con alguno de los especificos (por defecto False)
        :return: bool que indica si cumple o no
        """
        queryset = UserRoleManager.get_roles_for(user=self.user).filter(
            code_name__in=roles
        )

        if any:
            return queryset.exists()

        return queryset.count() == len(roles)

    def has_object_permission(self, obj: any) -> bool:
        """
        Verifica si el usuario tiene acceso a un objeto específico.

        :param obj: pk del obj a comprobar
        :return: bool que indica si cumple o no
        """
        return UserRoleManager.filter(user=self.user, entity=obj).exists()
