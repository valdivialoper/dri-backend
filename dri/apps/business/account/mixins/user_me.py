from shared.exceptions import BadRequest
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response
from shared.mixins import ReadSerializerMixin


class UserMeRetrieveMixin:

    @action(detail=False, methods=["GET"], url_path="me")
    def me(self: viewsets.GenericViewSet, request, *args, **kwargs):
        instance = request.user
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class UserMeUpdateMixin(ReadSerializerMixin):

    @action(detail=False, methods=["PATCH"], url_path="me_update")
    def me_update(self: viewsets.GenericViewSet, request, *args, **kwargs):
        instance = request.user
        serializer = self.get_serializer(
            data=request.data, instance=instance, partial=True
        )
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        if getattr(instance, "_prefetched_objects_cache", None):
            # If 'prefetch_related' has been applied to a queryset, we need to
            # forcibly invalidate the prefetch cache on the instance.
            instance._prefetched_objects_cache = {}
        read_serializer = self.get_read_serializer(
            self.get_read_object(serializer.instance)
        )
        return Response(read_serializer.data)


class UserMeChangePasswordMixin:

    @action(
        detail=False,
        methods=["POST"],
        url_path="me/change-password",
        url_name="user_me_change_password",
    )
    def me_change_password(self: viewsets.GenericViewSet, request, *args, **kwargs):
        user = self.request.user
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if not user.check_password(serializer.validated_data["current"]):
            raise BadRequest(
                {
                    "code": "wrong password",
                    "detail": "Contraseña actual incorrecta",
                },
            )

        user.set_password(serializer.validated_data["new"])
        user.save()

        return Response(
            {"message": "Cambio de contraseña exitoso"}, status=status.HTTP_200_OK
        )


class UserMeMixin(
    UserMeRetrieveMixin,
    UserMeUpdateMixin,
    UserMeChangePasswordMixin,
):

    # @action(detail=False, methods=["GET", "PATCH"], url_path="me")
    # def me(self, request: Request, *args, **kwargs):
    #     if request.method == "GET":
    #         return super().get_current_user(request, *args, **kwargs)

    #     if request.method == "PATCH":
    #         return super().update_current_user(request, *args, **kwargs)
    pass
