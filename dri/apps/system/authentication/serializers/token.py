from django.core.validators import validate_email
from rest_framework import serializers


class TokenSerializer(serializers.Serializer):
    token = serializers.CharField()


class TokenRequestSerializer(serializers.Serializer):
    email = serializers.CharField()
    password = serializers.CharField()

    def validate_email(self, value: str):
        if value.__contains__("@"):
            validate_email(value)

        return value
