import logging
import traceback

from dauto.drf.viewsets.mixin import ByOperationSerializerMixin
from shared.mixins import PUTMethodRemoverMixin
from shared.docs import CustomOpenApiParameters

from drf_spectacular.types import OpenApiTypes
from django_restql.mixins import QueryArgumentsMixin
from drf_spectacular.utils import (
    extend_schema_view,
    extend_schema,
    OpenApiParameter,
)

from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework import status

from apps.business.persons.managers import PersonManager
from apps.business.persons.mixins import (
    PersonNomenclatorsMixin,
    PersonListMixin,
    PersonCreateMixin,
    PersonRetrieveMixin,
    PersonValidationMixin,
    PersonDestroyMixin,
)
from apps.business.persons.mixins.update import PersonUpdateMixin
from apps.business.persons.models import Person
from apps.business.persons.serializers.v1.person import (
    PersonSerializerV1,
    PersonNomenclatorsSerializer,
    PersonCreateSerializerV1,
    PersonUpdateSerializerV1,
    PersonSerializerValidate,
)

# =========================================================
# LOGGER
# =========================================================
logger = logging.getLogger(__name__)


# =========================================================
# DOCUMENTACIÓN
# =========================================================
@extend_schema_view(
    list=extend_schema(
        tags=["Personas"],
        summary="Lista las personas",
        description="Lista las personas con filtros, búsqueda y ordenamiento.",
    ),
    create=extend_schema(
        tags=["Personas"],
        summary="Registrar persona",
    ),
    validation=extend_schema(
        tags=["Personas"],
        summary="Validar datos de persona",
    ),
    update=extend_schema(
        tags=["Personas"],
        summary="Actualizar persona",
    ),
    partial_update=extend_schema(
        tags=["Personas"],
        summary="Actualizar parcialmente persona",
    ),
    retrieve=extend_schema(
        tags=["Personas"],
        summary="Obtener persona",
    ),
    destroy=extend_schema(
        tags=["Personas"],
        summary="Eliminar persona",
    ),
)

# =========================================================
# VIEWSET
# =========================================================
class PersonViewSet(
    PersonListMixin,
    PersonCreateMixin,
    PersonUpdateMixin,
    PersonRetrieveMixin,
    PersonDestroyMixin,
    PersonNomenclatorsMixin,
    PersonValidationMixin,
    ByOperationSerializerMixin,
    PUTMethodRemoverMixin,
    QueryArgumentsMixin,
    viewsets.GenericViewSet,
):

    manager = PersonManager()
    queryset = manager.all()

    serializer_class = {
        "create": PersonCreateSerializerV1,
        "validation": PersonSerializerValidate,
        "update": PersonUpdateSerializerV1,
        "partial_update": PersonUpdateSerializerV1,
        "retrieve": PersonSerializerV1,
        "list": PersonSerializerV1,
        "get_nomenclators": PersonNomenclatorsSerializer,
        "destroy": PersonSerializerV1,
    }

    lookup_field = "pk"

