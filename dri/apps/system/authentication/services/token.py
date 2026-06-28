from dataclasses import dataclass
from datetime import datetime, timedelta

import jwt
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db.models import Model
from jwt import InvalidTokenError
from rest_framework.reverse import reverse
from rest_framework_simplejwt.token_blacklist.models import (
    OutstandingToken,
    BlacklistedToken,
)
from rest_framework_simplejwt.tokens import RefreshToken, Token

from shared.exceptions import BadRequest


class TokenService:

    @staticmethod
    def blacklist_tokens_for(user: settings.AUTH_USER_MODEL) -> None:
        """
        Coloca en lista negra todos los refresh tokens para el usuario dado.

        :param user: Usuario
        :return: None
        """
        outstanding_token = OutstandingToken.objects.filter(user=user).all()
        for token in outstanding_token:
            if not BlacklistedToken.objects.filter(token=token).exists():
                refresh = RefreshToken(token=token.token)
                refresh.blacklist()

    @staticmethod
    def get_registration_token(lifetime_sec: int):
        user = get_user_model().objects.filter(username="driregister").first()
        return TokenService.get_tokens_for_user(user, lifetime_sec)

    @staticmethod
    def get_tokens_for_user(user: settings.AUTH_USER_MODEL, lifetime_sec: int) -> Token:
        token = RefreshToken.for_user(user)
        token.lifetime = timedelta(days=7)
        token.set_exp(lifetime=timedelta(days=7))

        return token

    @staticmethod
    def encode(payload: dict[str, any], expiration_time_seconds: int = None) -> str:
        """
        Encodes a payload and a secret_key and expiration_time_seconds
        :param payload:
        :param secret_key:
        :param expiration_time_seconds:
        :return:
        """
        # Calculate token expiration time
        if expiration_time_seconds is None:
            expiration_time_seconds = settings.TOKEN_EXP_TIME_SECONDS

        expiration_time = datetime.utcnow() + timedelta(seconds=expiration_time_seconds)

        # Add expiration time to the payload
        payload["exp"] = expiration_time

        # Encode the token
        encoded_token = jwt.encode(
            payload, settings.SECRET_KEY, algorithm=settings.SIMPLE_JWT["ALGORITHM"]
        )

        return encoded_token

    @staticmethod
    def decode(token: str):
        try:
            # Decode the token
            decoded_token = jwt.decode(
                jwt=token,
                key=settings.SECRET_KEY,
                algorithms=[settings.SIMPLE_JWT["ALGORITHM"]],
            )
            return decoded_token
        except jwt.exceptions.ExpiredSignatureError as e:
            return {"error": "token-expired", "message": str(e)}
        except jwt.exceptions.InvalidTokenError as e:
            return {"error": "token-invalid", "message": str(e)}


@dataclass(frozen=True)
class ObjectTokenPayload:
    exp: int
    sub: str
    app_model: str
    model_name: str


class ObjectTokenService:
    token_service = TokenService()

    def decode(self, token: str) -> ObjectTokenPayload:
        """
        Decode an JWT containing a model instance metadata and ID.
        :return: ObjectTokenPayload
        """

        payload = self.token_service.decode(token)
        return ObjectTokenPayload(**payload)

    def encode(self, instance: Model) -> str:
        """
        Encode a JWT based on a model instances. Include in claim:
            *sub: instance id
            *app_model: app model name
            *model_name: model name

        Has an expiration time of a YEAR

        :param instance: model instance
        :return: JWT
        """

        exp = 60 * 60 * 24 * 365  # a whole year

        payload = ObjectTokenPayload(
            exp=exp,
            sub=str(instance.id),
            app_model=instance._meta.app_label,
            model_name=instance._meta.model_name,
        )
        token = self.token_service.encode(payload.__dict__, expiration_time_seconds=exp)
        return token

    def resolve_url(self, payload, request) -> str:
        try:
            return reverse(
                viewname=f"{payload.model_name}-detail",
                kwargs={"pk": payload.sub},
                request=request,
            )
        except InvalidTokenError as e:
            raise BadRequest("Invalid token")
