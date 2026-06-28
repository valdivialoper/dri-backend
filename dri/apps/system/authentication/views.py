from django.contrib.auth import user_logged_in
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenBlacklistView,
)
from dauto.drf.viewsets.mixin import ByOperationSerializerMixin
from django_restql.mixins import QueryArgumentsMixin
from apps.system.authentication.serializers.token import TokenSerializer
from apps.business.account.mixins import (
    UserLogoutMixin,
)
from apps.business.account.managers import UserManager
from apps.system.authentication.managers.access_attemtp_manager import (
    AccessAttemptManager,
)
from apps.system.authentication.serializers.access_attempt import (
    AccessAttemptSerializer,
)
from apps.system.authentication.serializers.authentication import (
    AuthenticationSerializer,
)
from apps.system.authentication.serializers.token import TokenRequestSerializer
from shared.exceptions import BadRequest


@extend_schema_view(
    post=extend_schema(
        tags=["Autenticación"],
        description="Devuelve un token de acceso a partir de credenciales válidas",
    ),
)
class TokenObtainPairWithUserView(TokenObtainPairView):
    serializer_class = AuthenticationSerializer

    def post(self, request, *args, **kwargs):
        serializer = TokenRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data.get("email")
        password = serializer.validated_data.get("password")

        user = UserManager.get_by_username_or_email(query=username)

        invalid_credentials = BadRequest(
            {
                "code": "invalid_credentials",
                "detail": "Credenciales inválidas.",
            }
        )

        if not user:
            raise invalid_credentials

        login_to_serializer = self.serializer_class(
            data={
                "email": user.email,
                "password": password,
            },
            context={"request": self.request},
        )

        login_to_serializer.is_valid(raise_exception=True)
        data = login_to_serializer.validated_data

        # Autenticación exitosa, se dispara el signal.
        user_logged_in.send(sender=self.__class__, user=user, request=request)

        return Response(data)


@extend_schema_view(
    post=extend_schema(
        tags=["Autenticación"],
        summary="Devuelve un token de acceso a partir de un refresh token.",
        description="Toma un token web JSON de tipo de actualización y devuelve un token web JSON de tipo de acceso si el token de actualización es válido.",
    )
)
class CustomTokenRefreshView(TokenRefreshView):
    pass


@extend_schema_view(
    post=extend_schema(
        tags=["Autenticación"],
        summary="Coloca un token de acceso en lista negra",
        description="Coloca un token de acceso en lista negra",
    )
)
class CustomTokenBlacklistView(TokenBlacklistView):
    pass

@extend_schema_view(
    logout=extend_schema(
        tags=["Autenticación"],
        summary="Cierra la sesión del usuario.",
        description="Cierra la sesión del usuario.",
    )
)
class CustomLogoutView(UserLogoutMixin, ByOperationSerializerMixin,
    QueryArgumentsMixin, viewsets.GenericViewSet):

    serializer_class = {
        "logout": TokenSerializer,
    }
    

@extend_schema_view(
    list=extend_schema(
        tags=["Autenticación"],
        summary="Lista los accesos bloqueados en el sistema.",
        description="Lista los accesos bloqueados en el sistema.",
    ),
    destroy=extend_schema(
        tags=["Autenticación"],
        summary="Desbloquea el acceso al sistema de un usuario.",
        description="Desbloquea el acceso al sistema de un usuario.",
    ),
)
class AccessAttemptViewSet(
    mixins.ListModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet
):
    serializer_class = AccessAttemptSerializer
    queryset = AccessAttemptManager.all().order_by("-attempt_time")
    permission_classes = [IsAdminUser]
