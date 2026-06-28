from django_restql.mixins import DynamicFieldsMixin
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from  apps.business.entity.models.country import Country
from  shared.utils import reverse_querystring



class CountrySerializer(DynamicFieldsMixin, serializers.HyperlinkedModelSerializer):

    class Meta:
        model = Country
        fields = [
            "id", 
            "url", 
            "code_global", 
            "code_region", 
            "name_region", 
            "code_subregion", 
            "name_subregion", 
            "code_intermediate_region", 
            "name_intermediate_region", 
            "country_or_area", 
            "code_M49", 
            "code_ISO_alpha3"
        ]
