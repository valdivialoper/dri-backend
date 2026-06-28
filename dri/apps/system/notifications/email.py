from dataclasses import dataclass

from dauto import utils
from django.conf import settings
from django.core.mail import send_mail

from apps.system.notifications.bus import dispatch, CustomEventBus

eb = CustomEventBus()


@dataclass
class Email:
    subject: str
    message: str
    recipients: list[str]
    html: str


send = dispatch


def handle(email: Email):
    send_mail(
        subject=email.subject,
        message=email.message,
        recipient_list=email.recipients,
        html_message=email.html,
        from_email=settings.DEFAULT_FROM_EMAIL,
    )


__all__ = ["Email", "send"]


class EmailService:
    @staticmethod
    def send_email(
        subject,
        message,
        recipient_list,
        html_message=None,
    ) -> None:

        payload = {
            "subject": subject,
            "message": message,
            "recipient_list": recipient_list,
            "html_message": html_message,
        }
        email_created = utils.Event(
            topic="email_created",
            version="v1",
            payload=payload,
        )
        eb.dispatch(email_created)


@eb.subscribe("email_created", version="v1")
def email_created_handler(event):
    print("Evento recibido:", event.payload)
    send_mail(
        subject=event.payload.get("subject"),
        message=event.payload.get("message"),
        recipient_list=event.payload.get("recipient_list"),
        html_message=event.payload.get("html_message"),
        from_email=settings.DEFAULT_FROM_EMAIL,
    )
