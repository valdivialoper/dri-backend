import functools
import typing
import uuid

from dauto.utils import using
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


class UserService(typing.Protocol):

    def get_user_by_id_url(self, id, request):
        pass

    def get_user_url_by_person_id(
        self, person_id: uuid.UUID, request
    ) -> uuid.UUID | None:
        pass


@functools.cache
def get_user_service() -> UserService:
    try:
        return using(settings.SERVICES.get("USER"))()
    except Exception as e:
        raise ImproperlyConfigured(e)
