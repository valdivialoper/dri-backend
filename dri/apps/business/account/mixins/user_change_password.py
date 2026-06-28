from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.system.authentication.services.token import TokenService


class UserChangePasswordMixin(object):

    @action(
        detail=True,
        methods=["POST"],
        url_path="change-password",
        url_name="change-password",
    )
    def change_password(self: viewsets.GenericViewSet, request, *args, **kwargs):
        user = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        password = serializer.validated_data.get("password")

        user.set_password(password)
        user.save()

        # Coloca todos los tokens vigentes en lista negra
        TokenService.blacklist_tokens_for(user)

        return Response(
            {
                "message": f"Cambio de contraseña exitoso para el usuario @{user.username}."
            },
            status=status.HTTP_200_OK,
        )
