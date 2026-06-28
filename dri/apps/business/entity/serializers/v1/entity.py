from django_restql.mixins import DynamicFieldsMixin
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from apps.business.entity.serializers.v1.country import CountrySerializer
from apps.business.entity.serializers.v1.province import (
    SimpleMunicipalitySerializer,
    SimpleProvinceSerializer,
)
from apps.business.entity.models.entity import Entity


class EntitySerializerV1(DynamicFieldsMixin, serializers.HyperlinkedModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name="entities-detail")
    id = serializers.PrimaryKeyRelatedField(read_only=True)
    country = serializers.SerializerMethodField()
    province = SimpleProvinceSerializer(read_only=True, allow_null=True)
    municipality = SimpleMunicipalitySerializer(read_only=True, allow_null=True)

    class Meta:
        model = Entity
        fields = [
            "url",
            "id",
            "name",
            "short_name",
            "abbreviated_name",
            "email",
            "contact_phone",
            "web_site",
            "general_manager_name",
            "country",
            "province",
            "municipality",
            "legal_domicile",
            "dpa",
            "nae",
            "nae_description",
            "cnae",
            "cnae_description",
            "forg",
            "forg_description",
            "code",
        ]

    @extend_schema_field(CountrySerializer)
    def get_country(self, obj: Entity):
        serializer = CountrySerializer(obj.country, context=self.context)
        
        return {
            "id": serializer.data.get("id"),
            "name": serializer.data.get("country_or_area"),
        }

class EntityWriteSerializerV1(serializers.HyperlinkedModelSerializer):
    name = serializers.CharField()
    short_name = serializers.CharField(required=False)
    abbreviated_name = serializers.CharField(required=False)

    class Meta:
        model = Entity
        fields = [
            "name",
            "short_name",
            "abbreviated_name",
            "email",
            "general_manager_name",
            "country",
            "code",
            "legal_domicile",
        ]

class SimpleEntitySerializerV1(serializers.ModelSerializer):
    id = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Entity
        fields = ["id", "name"]