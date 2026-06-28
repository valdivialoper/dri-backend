from django_rest_passwordreset.views import (
    ResetPasswordValidateTokenViewSet,
    ResetPasswordConfirmViewSet,
    ResetPasswordRequestTokenViewSet,
)
from drf_spectacular.utils import extend_schema_view, extend_schema


@extend_schema_view(
    create=extend_schema(
        tags=["Contraseñas"],
        summary="Verifica la validez del token para restablecer la contraseña",
        description="Verifica la validez del token para restablecer la contraseña.",
    ),
)
class CustomResetPasswordValidateTokenViewSet(ResetPasswordValidateTokenViewSet):
    pass


@extend_schema_view(
    create=extend_schema(
        tags=["Contraseñas"],
        summary="Restablece la contraseña del usuario",
        description="Restablece la contraseña del usuario.",
    ),
)
class CustomResetPasswordConfirmViewSet(ResetPasswordConfirmViewSet):
    pass


@extend_schema_view(
    create=extend_schema(
        tags=["Contraseñas"],
        summary="Solicita un token para restablecer la contraseña",
        description="Solicita un token para restablecer la contraseña vía correo.",
    ),
)
class CustomResetPasswordRequestTokenViewSet(ResetPasswordRequestTokenViewSet):
    pass
