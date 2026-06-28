from django.conf import settings
from django.http import HttpRequest
from django.template.loader import render_to_string
from django.utils import timezone
from django_rest_passwordreset.views import (
    generate_token_for_email,
    HTTP_USER_AGENT_HEADER,
    HTTP_IP_ADDRESS_HEADER,
)

from apps.business.account.managers import UserManager
from apps.business.account.models import User
from apps.system.authentication.managers import LoginEventManager
from apps.system.authentication.managers.access_attemtp_manager import (
    AccessAttemptManager,
)
from apps.system.notifications import email


class LoginEventNotifier:

    @staticmethod
    def notify_different_ips_login(user: User, request: HttpRequest) -> None:
        """
        Notifica al usuario sobre inicio de sesión desde un ip distinto al ultimo registrado.

        :param user: usuario a notificar
        :param request: petición
        :return:
        """
        same_remote_ip = LoginEventManager.verify_last_remote_ip(user=user)

        if same_remote_ip:
            return

        event = LoginEventManager.get_last_login_event(user=user)

        context = {
            "person_name": user.username,
            "remote_ip": event.remote_ip,
            "user_agent": request.META["HTTP_USER_AGENT"],
            "datetime": event.datetime,
        }

        email.send(
            email.Email(
                subject="DRI | Alerta de Inicio de Sesión",
                message=render_to_string(
                    "login_from_different_remote_ip_email/login_from_different_remote_ip_email.txt",
                    context,
                ),
                recipient_list=[user.email],
            )
        )

    @staticmethod
    def notify_user_lockout(request, username, ip_address) -> None:
        """
        Notifica al usuario sobre bloqueo de acceso debido a número de intentos fallidos excedido.

        :param request: petición HTTP
        :param username: nombre de usuario
        :param ip_address: dirección ip
        :return:
        """
        user = UserManager.get_by_username_or_email(query=username)

        if not user:
            return

        access_entry = AccessAttemptManager.filter(username=username).first()

        if access_entry.failures_since_start > settings.AXES_FAILURE_LIMIT:
            return

        password_reset_token = generate_token_for_email(
            email=user.email,
            user_agent=request.META.get(HTTP_USER_AGENT_HEADER, ""),
            ip_address=request.META.get(HTTP_IP_ADDRESS_HEADER, ""),
        )

        context = {
            "username": user.username,
            "remote_ip": ip_address,
            "user_agent": request.META["HTTP_USER_AGENT"],
            "datetime": timezone.now(),
            "password_reset_url": f"{settings.WEB_APP_PASSWORD_RESET_URL}?token={password_reset_token.key}",
            "cool_off_minutes": int(settings.AXES_COOLOFF_TIME * 60).__str__(),
        }

        email.send(
            email.Email(
                subject="DRI | Bloqueo por accesos fallidos",
                message=render_to_string(
                    "block_access_failures_attempts_email/block_access_failures_attempts_email.txt",
                    context,
                ),
                recipient_list=[user.email],
            )
        )
