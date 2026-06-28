from apps.business.account.models.role import UserRole
from rest_framework import serializers


class UserRoleSerializer(serializers.ModelSerializer):

    class Meta:
        model = UserRole
        fields = ["role"]


class UserRolePostSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserRole
        exclude = ["user"]
