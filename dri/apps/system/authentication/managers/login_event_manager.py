from django.db.models import QuerySet
from easyaudit.models import LoginEvent

from apps.business.account.models import User
from shared.managers import ModelManager


class _LoginEventManager(ModelManager, model=LoginEvent):
    """
    Manager para los eventos de inicio de sesión de easyaudit.
    """

    def get_last_two_login_ips(self, user: User) -> tuple[str, str] | str | None:
        """
        Devuelve las dos últimas direcciones ips asociadas a inicios de sesión exitosos del usuario.
            * None : usuario no se ha autenticado , si existe solo un inicio de sesión registrado.
            * str : único inicio se sesión registrado.
            * tuple[str, str] : dos últimas direcciones.

        :param user: usuario
        """
        ip_addresses: QuerySet[LoginEvent] = self.filter(
            user=user, login_type=0
        ).order_by("-datetime")[:2]

        if ip_addresses.count() == 0:
            return None

        if ip_addresses.count() == 1:
            single_log: LoginEvent = ip_addresses[0]
            return single_log.remote_ip

        values = ip_addresses.values_list("remote_ip", flat=True)
        return values[0], values[1]

    def verify_last_remote_ip(self, user: User) -> bool:
        """
        Comprueba que las dos últimas direcciones ips asociadas a inicios de sesión del usuario coincidan.

        :param user: usuario a verificar
        :return:
        """

        ip_addresses = self.get_last_two_login_ips(user)

        if ip_addresses is None:
            return True

        if isinstance(ip_addresses, str):
            return True

        last, second_to_last = ip_addresses
        return last == second_to_last

    def get_last_login_event(self, user: User) -> LoginEvent | None:
        """
        Devuelve el último registro de inicio de sesión exitoso del usuario
        :param user: usuario a filtrar
        :return: LoginEvent si existe, ecc None.
        """
        return self.filter(user=user, login_type=0).order_by("-datetime").first()


LoginEventManager = _LoginEventManager()
