from django.conf import settings
from django.dispatch import receiver
from django.template.loader import render_to_string
from django_rest_passwordreset.signals import reset_password_token_created
from apps.business.account.dependencies.person import get_person_service
from apps.business.account.managers.user import UserManager
from apps.business.account.models import User
from apps.system.notifications.email import send, Email


def build_register_link(user_id, token):
    base_url = settings.WEB_APP_PASSWORD_RESET_URL.format(id=user_id)
    return f"{base_url}?token={token}"

@receiver(reset_password_token_created)
def password_reset_token_created(reset_password_token, **kwargs):
    registration: bool | None = kwargs.get("registration", None)
    # sender: User | None = kwargs.get("user_sender", None)
    user_person = UserManager.get_person_id_of_user(user=reset_password_token.user)
    person = get_person_service().get_person_object_by_id(id=user_person)
    if registration:
        context = {
            "current_user": reset_password_token.user,
            "name": person.full_name,
            "email": reset_password_token.user.email,
            "register_link": build_register_link(
                reset_password_token.user.id,
                reset_password_token.key
            )
        }
        send(
            Email(
                subject="Plan de la Ciencia | Registro de usuario",
                message=render_to_string(
                    template_name="user_register_email/user_register_email.txt",
                    context=context,
                ),
                recipients=[reset_password_token.user.email],
                html=render_to_string(
                    template_name="user_register_email/user_register_email.html",
                    context=context,
                ),
            )
        )
    else:
        context = {
            "reset_password_url": "{}?token={}".format(
                settings.WEB_APP_PASSWORD_RESET_URL, reset_password_token.key
            ),
        }
        send(
            Email(
                subject="DRI | Cambio de Contraseña",
                message=render_to_string(
                    template_name="password_reset_email/../templates/password_reset_email/password_reset_email.txt",
                    context=context,
                ),
                recipients=[reset_password_token.user.email],
            )
        )
