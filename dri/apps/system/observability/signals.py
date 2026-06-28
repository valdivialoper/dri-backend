from axes.signals import user_locked_out
from django.contrib.auth import user_logged_in
from django.dispatch import receiver
from rest_framework.exceptions import PermissionDenied

from apps.system.observability.event_handler import LoginEventNotifier


@receiver(user_logged_in)
def handle_user_logged_in(sender, user, request, **kwargs):
    LoginEventNotifier.notify_different_ips_login(user=user, request=request)


@receiver(user_locked_out)
def handle_user_locked_out(sender, request, username, ip_address, **kwargs):
    LoginEventNotifier.notify_user_lockout(request, username, ip_address)

    raise PermissionDenied(
        {
            "code": "access_denied",
            "detail": "Usuario bloqueado por intentos fallidos de inicio de sesión. Verifique su correo electrónico para más detalles.",
        }
    )
