import logging
import uuid
from typing import Any

from django.db.models import Q, QuerySet
from django_restql.parser import Query, QueryParser
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request
from rest_framework.reverse import reverse

from apps.business.persons.managers import PersonManager
from apps.business.persons.models import Person
from apps.business.persons.serializers.v1.person import (
    PersonSerializerV1,
    PersonSerializerUniqueValuesIgnored,
    PersonBasicPostSerializer,
    PersonCreateSerializerV1,
)

from shared.utils import (
    reverse_querystring,
    ObjectResolverByUrl,
    DjangoRestqlUtils,
    list_to_comma_separated_str,
)

logger = logging.getLogger(__name__)


class PersonService:

    read_serializer_v1 = PersonSerializerV1
    create_serializer = PersonCreateSerializerV1
    create_serializer_unique_fields_ignored = PersonSerializerUniqueValuesIgnored
    create_serializer_basic = PersonBasicPostSerializer

    django_restql_utils = DjangoRestqlUtils()

    # =========================================================
    # SERIALIZER RESOLVER
    # =========================================================
    def get_read_serializer(self, request=None):
        read_serializer_by_version = {
            "v1": PersonSerializerV1,
        }

        if request is None:
            return read_serializer_by_version["v1"]

        return read_serializer_by_version.get(request.version, PersonSerializerV1)

    # =========================================================
    # FILTER
    # =========================================================
    def filter_persons(
        self,
        q,
        ids=None,
        limit=None,
        request=None,
        pk_only=False,
        **kwargs
    ) -> list[dict[str, Any]]:

        queryset = PersonManager().filter(q)

        if ids:
            queryset = queryset.filter(id__in=ids)

        if request:
            queryset = self._apply_query_params_filters(queryset, request)

        if limit:
            queryset = queryset[: int(limit)]

        if pk_only:
            return queryset.values_list("pk", flat=True)

        serializer = self.get_read_serializer(request)

        query = request.query_params.get("query") if request else None

        if query:
            parsed_query = QueryParser().parse(query)
            return serializer(
                queryset,
                many=True,
                parsed_query=parsed_query,
                context={"request": request},
            ).data

        return serializer(
            queryset,
            many=True,
            context={"request": request},
        ).data

    # =========================================================
    # QUERY PARAM FILTERS
    # =========================================================
    def _apply_query_params_filters(self, queryset, request):

        qp = request.query_params

        filters_map = {
            "scientific_category": "scientific_category",
            "educational_category": "educational_category",
            "scientific_degree": "scientific_degree",
            "academic_degree": "academic_degree",
            "technology_category": "technology_category",
            "sex": "sex",
            "skin_color": "skin_color",
            "hair_color": "hair_color",
        }

        for param, field in filters_map.items():
            value = qp.get(param)
            if value:
                queryset = queryset.filter(**{field: value})

        search = qp.get("search")

        if search:
            queryset = queryset.filter(
                Q(full_name__icontains=search)
                | Q(identity_card_number__startswith=search)
                | Q(phone__startswith=search)
                | Q(email__icontains=search)
            )

        return queryset

    # =========================================================
    # EXISTS
    # =========================================================
    def exists_person(self, id):
        return PersonManager().filter(id=id).exists()

    def exists_person_by_ci(self, identity_card_number):
        return PersonManager().filter(identity_card_number=identity_card_number).exists()

    # =========================================================
    # GETTERS
    # =========================================================
    def get_person_by_id(
        self, id: uuid.UUID, request, parsed_query: Query = None
    ) -> dict[str, Any] | None:

        try:
            obj = PersonManager().get(pk=id)
            serializer = self.get_read_serializer(request)

            if parsed_query:
                return serializer(
                    obj,
                    context={"request": request},
                    parsed_query=parsed_query,
                ).data

            return serializer(obj, context={"request": request}).data

        except Person.DoesNotExist:
            return None

    def get_people_by_ids(self, ids: list[uuid.UUID], request):
        queryset = PersonManager().filter(id__in=ids)
        serializer = self.get_read_serializer(request)
        return serializer(queryset, many=True, context={"request": request}).data

    def get_person_object_by_id(self, id: uuid.UUID) -> Person | None:
        return PersonManager().filter(id=id).first()

    def get_person_object_by_ci(self, ci: str) -> Person | None:
        return PersonManager().filter(identity_card_number=ci).first()

    # =========================================================
    # URLS
    # =========================================================
    def get_people_url_by_entity_id(self, entity_id: uuid.UUID, request) -> str:
        return reverse_querystring(
            view_name="person-list",
            request=request,
            query_kwargs={"entity": entity_id},
        )

    def get_person_reverse_url(self, id: uuid.UUID, request) -> str:
        return reverse(
            viewname="person-detail",
            kwargs={"pk": id},
            request=request,
        )

    def get_person_list_reverse_url(self, ids: list[uuid.UUID], request) -> str:
        return reverse_querystring(
            view_name="person-list",
            query_kwargs={"id__in": list_to_comma_separated_str(ids)},
            request=request,
        )

    def get_person_id_by_url(self, url: str, request) -> uuid.UUID | None:
        try:
            person = ObjectResolverByUrl(
                url=url,
                view_name="person-detail",
                request=request,
                queryset=PersonManager().all(),
            )()
            return person.id if person else None
        except ValidationError:
            return None

    # =========================================================
    # SEARCH
    # =========================================================
    def search_persons(
        self,
        query: str,
        ids: list[uuid.UUID] = None,
        queryset: QuerySet = None,
        **kwargs,
    ):

        if queryset is None:
            queryset = PersonManager().all()

        if ids:
            queryset = queryset.filter(id__in=ids)

        queryset = queryset.filter(
            Q(full_name__icontains=query)
            | Q(identity_card_number__startswith=query)
            | Q(phone__startswith=query)
            | Q(email__icontains=query)
        )

        return queryset.values_list("id", flat=True)

    # =========================================================
    # CREATE / UPDATE
    # =========================================================
    def create_person(self, data) -> uuid.UUID:
        person = PersonManager().create(data)
        return person.id

    def update_person(
        self,
        person_id: uuid.UUID,
        data: dict[str, Any],
        request: Request,
    ) -> uuid.UUID:

        instance = PersonManager().get(id=person_id)
        person = PersonManager().update_person(instance, **data)
        return person.id

    def get_or_create_person(self, data) -> Person:
        return PersonManager().get_or_create_person(data)

    # =========================================================
    # OTROS
    # =========================================================
    def get_person_email_by_id(self, id: uuid.UUID) -> str | None:
        person = PersonManager().filter(id=id).first()
        return person.email if person else None

    def get_person_full_name_by_id(self, id: uuid.UUID) -> str | None:
        person = PersonManager().filter(id=id).first()
        return person.full_name if person else None

    def get_list_ids_by_full_name(self, search_string: str):
        return PersonManager().get_ids_by_full_name(search_string)