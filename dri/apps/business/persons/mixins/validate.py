from apps.business.persons.managers import PersonManager
from shared.mixins import ReadSerializerMixin
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response


class PersonValidationMixin(ReadSerializerMixin):
    manager = PersonManager()

    @extend_schema(
        tags=["Personas"],
        summary="Valida si la persona tiene los datos requeridos para un trámite",
        description="Valida por id de persona y tipo de trámite si están completos los datos requeridos.",
    )
    @action(
        methods=["PATCH"],
        detail=False,
        url_path="validation",
        url_name="validation",
    )
    def validation(self, request, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        validated_data = serializer.validated_data
        person_id = validated_data["id"]
        tramite_type = validated_data["tramite_type"]

        is_valid = self.manager.validate_person_for_tramite(
            person_id=person_id,
            tramite_type=tramite_type,
        )

        if is_valid:
            return Response(
                {"message": "La persona tiene los datos requeridos para el trámite."},
                status=status.HTTP_200_OK,
            )

        return Response(
            {"message": "A la persona le faltan datos para este trámite."},
            status=status.HTTP_400_BAD_REQUEST,
        )