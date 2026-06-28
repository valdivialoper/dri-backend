from django.contrib.auth import logout as django_logout
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken


class UserLogoutMixin(object):
    """
    Mixin para manejar el cierre de sesión.
    """

    @action(detail=False, methods=["POST"], url_path="logout", url_name="logout")
    def logout(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            refresh_token = RefreshToken(serializer.validated_data["token"])
            refresh_token.blacklist()
            django_logout(request)
            return Response({"message": "Cierre de sesión exitoso"})
        except TokenError:
            django_logout(request)
            return Response({"message": "Cierre de sesión exitoso"})
