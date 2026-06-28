from dauto.drf.viewsets.mixin import ByOperationSerializerMixin
from django_restql.mixins import QueryArgumentsMixin
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_view, extend_schema, OpenApiParameter
from rest_framework import mixins
from rest_framework import viewsets

from apps.business.account.managers import UserManager
from apps.business.account.mixins import (
    UserValidationMixin,
    UserLogoutMixin,
    UserListMixin,
    UserChangePasswordMixin,
    UserCreateMixin,
    UserMeMixin,
)
from apps.business.account.serializers.user import (
    UserSerializer,
    UserPostSerializer,
    PasswordResetSerializer,
    UserChangePasswordSerializer,
)
from apps.system.authentication.serializers.token import TokenSerializer
from shared.docs import CustomOpenApiParameters


@extend_schema_view(
    list=extend_schema(
        tags=["Usuarios"],
        summary="Lista los usuarios.",
        description="Lista los usuarios.",
        parameters=CustomOpenApiParameters.LIST,
    ),
    retrieve=extend_schema(
        tags=["Usuarios"],
        summary="Devuelve los datos del usuario",
        description="Devuelve los datos del usuario.",
    ),
    create=extend_schema(
        tags=["Usuarios"],
        summary="Registra un usuario.",
        description="Registra un usuario.",
    ),
    partial_update=extend_schema(
        tags=["Usuarios"],
        summary="Actualiza parcialmente los datos del usuario.",
        description="Actualiza parcialmente los datos del usuario.",
    ),
    # update=extend_schema(
    #     tags=["Usuarios"],
    #     summary="Actualiza los datos del usuario.",
    #     description="Actualiza los datos del usuario.",
    # ),
    logout=extend_schema(
        tags=["Usuarios"],
        summary="Cierra la sesión del usuario",
        description="Cierra la sesión del usuario",
    ),
    change_password=extend_schema(
        tags=["Usuarios"],
        summary="Cambia la contraseña del usuario",
        description="Cambia la contraseña del usuario.",
    ),
    # me=extend_schema(
    #     tags=["Usuarios"],
    #     methods=["GET", "PATCH"],
    #     summary="Devuelve o modifica la información del usuario actual",
    #     description="Devuelve o modifica la información del usuario actual.",
    # ),
    # me_change_password=extend_schema(
    #     tags=["Usuarios"],
    #     summary="Cambia la contraseña del usuario actual",
    #     description="Cambia la contraseña del usuario actual.",
    # ),
)
class UserViewSet(
    UserListMixin,
    UserCreateMixin,
    UserLogoutMixin,
    UserChangePasswordMixin,
    UserMeMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    ByOperationSerializerMixin,
    QueryArgumentsMixin,
    viewsets.GenericViewSet,
):
    manager = UserManager
    queryset = manager.all()

    serializer_class = {
        "read": UserSerializer,
        "list": UserSerializer,
        "retrieve": UserSerializer,
        "create": UserPostSerializer,
        "change_password": PasswordResetSerializer,
        "logout": TokenSerializer,
        "partial_update": UserSerializer,
        "update": UserSerializer,
        # "me": UserSerializer,
        # "me_change_password": UserChangePasswordSerializer,
        "write": UserPostSerializer,
    }

    def get_queryset(self):
        return UserManager.all()
