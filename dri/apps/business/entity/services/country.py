import uuid
from typing import Any

from django_restql.parser import Query
from rest_framework.reverse import reverse


from apps.business.entity.managers.country import CountryManager
from apps.business.entity.serializers.v1.country import CountrySerializer
from apps.business.entity.models.country import Country
from shared.utils import (
    DjangoRestqlUtils,
    ObjectResolverByUrl,
    list_to_comma_separated_str,
    reverse_querystring,
)
class CountryService:
    read_serializer_v1 = CountrySerializer
    serializer = CountrySerializer
    django_restql_utils = DjangoRestqlUtils()

    def get_country_object_by_id(self, id: int) -> Country | None:
        return CountryManager().filter(id=id).first()

