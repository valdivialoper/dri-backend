from django_restql.fields import DynamicSerializerMethodField
from django_restql.mixins import DynamicFieldsMixin
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.business.account.dependencies.person import get_person_service
from apps.business.account.managers import UserRoleManager, UserManager
from apps.business.account.models import User
from apps.business.account.serializers.role import UserRoleSerializer
from shared.utils import DjangoRestqlUtils


# class UserRoleSerializer(serializers.Serializer):
#     role = UserRoleSerializer()


class UserSerializer(DynamicFieldsMixin, serializers.HyperlinkedModelSerializer):
    id = serializers.PrimaryKeyRelatedField(read_only=True)
    person = DynamicSerializerMethodField()
    roles = serializers.SerializerMethodField()
    is_super_admin = serializers.BooleanField(source="is_superuser", read_only=True)
    is_admin = serializers.BooleanField(source="is_superuser", read_only=True)

    @extend_schema_field(UserRoleSerializer)
    def get_roles(self, user):
        roles = UserRoleManager.get_roles_for(user=user)
        return roles

    @extend_schema_field(get_person_service().read_serializer_v1)
    def get_person(self, user, parsed_query):
        person_id = UserManager.get_person_id_of_user(user)
        if not person_id:
            return None

        django_restql_utils = DjangoRestqlUtils()
        return get_person_service().get_person_by_id(
            id=person_id,
            request=self.context.get("request"),
            parsed_query=django_restql_utils.remove_field_name(parsed_query),
        )

    class Meta:
        model = User
        exclude = ["password"]
        read_only_fields = ["is_admin", "is_active", "last_login"]


class UserPostSerializer(serializers.ModelSerializer):
    person = serializers.UUIDField()

    class Meta:
        model = User
        exclude = ["last_login", "is_active"]


class UserChangePasswordSerializer(serializers.Serializer):
    current = serializers.CharField()
    new = serializers.CharField()
    confirm = serializers.CharField()

    def validate(self, attrs):
        if attrs["new"] != attrs["confirm"]:
            raise serializers.ValidationError("Passwords don't match")

        return attrs


class PasswordResetSerializer(serializers.Serializer):
    password = serializers.CharField()
