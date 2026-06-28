from apps.business.account.managers import UserManager
from shared.mixins import ReadSerializerMixin, CreateVerboseModelMixin


class UserCreateMixin(CreateVerboseModelMixin):
    def perform_create(self, serializer):
        serializer.instance = UserManager.create(**serializer.validated_data)
