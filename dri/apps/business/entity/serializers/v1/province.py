from django_restql.mixins import DynamicFieldsMixin
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.business.entity.models.province import Municipality, Province
from shared.utils import reverse_querystring


class MunicipalitySerializer(
    DynamicFieldsMixin,
    serializers.HyperlinkedModelSerializer,
):

    class Meta:
        model = Municipality
        fields = ["id", "url", "dpa", "name", "province_id"]


class SimpleMunicipalitySerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Municipality
        fields = ["id", "name"]


class ProvinceSerializer(DynamicFieldsMixin, serializers.HyperlinkedModelSerializer):

    class Meta:
        model = Province
        fields = ["id", "url", "dpa", "name", "codename"]


class SimpleProvinceSerializer(serializers.ModelSerializer):

    class Meta:
        model = Province
        fields = ["id", "name"]
