from django.contrib.auth import authenticate
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.business.account.serializers.user import UserSerializer
from shared.exceptions import BadRequest


class AuthenticationSerializer(TokenObtainPairSerializer):

    def validate(self, attrs):
        password = attrs.get("password")
        email = attrs.get("email")
        request = self.context.get("request")

        user = authenticate(email=email, password=password, request=request)

        if user is None:
            raise BadRequest(
                {
                    "code": "invalid_credentials",
                    "detail": "Credenciales inválidas.",
                }
            )

        if not user.is_enabled:
            raise BadRequest(
                {
                    "code": "disabled_user",
                    "detail": f"El usuario @{user.username} está deshabilitado.",
                }
            )

        refresh = self.get_token(user)

        data = {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": UserSerializer(instance=user, context=self.context).data,
        }

        return data
