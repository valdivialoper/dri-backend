from apps.business.account.managers import UserManager
from shared.mixins import ValidateModelMixin
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


class UserValidationMixin(ValidateModelMixin):
    manager = UserManager

    @action(
        methods=["GET"],
        detail=False,
        url_path="validation",
        url_name="validation",
        permission_classes=[IsAuthenticated],
    )
    def validation(self, pk=None, **kwargs):
        pk: str | None = self.request.query_params.get("id", None)
        if pk:
            self.request.query_params.pop("id")

        param = next(iter(self.request.query_params))
        value = self.request.query_params.get(param, None)
        queryset = self.__filter_by_param(param, value)

        if queryset:
            raise ValidationError(
                detail={
                    "code": "invalid_{}".format(param),
                    "detail": "User with {}:{} already exists".format(param, value),
                }
            )

        return Response(
            data={"result": "success", "message": "{} válido".format(param)},
            status=status.HTTP_200_OK,
        )

    def __filter_by_param(self, param: str, value: any):
        if param == "username":
            return UserManager.filter(username=value)

        if param == "email":
            return UserManager.filter(email=value)
