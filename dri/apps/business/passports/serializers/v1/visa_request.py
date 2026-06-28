from rest_framework import serializers

from django_restql.mixins import DynamicFieldsMixin

from apps.business.passports.models.visa_request import (
    VisaRequest,
    VisaAttachment,
)

from apps.business.persons.serializers.v1.person import (
    PersonSimpleSerializer,
)

from apps.business.passports.serializers.v1.passport import (
    PassportSerializerV1,
)

from apps.business.entity.serializers.v1.country import (
    CountrySerializer,
)

from apps.business.persons.models import Person
from apps.business.passports.models.passport import Passport
from apps.business.entity.models.country import Country


class VisaAttachmentSerializer(
    DynamicFieldsMixin,
    serializers.ModelSerializer,
):

    class Meta:

        model = VisaAttachment

        fields = [
            "id",
            "file",
            "description",
            "uploaded_at",
        ]

        read_only_fields = [
            "id",
            "uploaded_at",
        ]


class VisaRequestSerializerV1(
    DynamicFieldsMixin,
    serializers.ModelSerializer,
):

    person = PersonSimpleSerializer(
        read_only=True
    )

    passport = PassportSerializerV1(
        read_only=True
    )

    destination_country = CountrySerializer(
        read_only=True
    )

    # attachments = VisaAttachmentSerializer(
    #     many=True,
    #     read_only=True,
    # )

    class Meta:

        model = VisaRequest

        fields = [
            "id",
            "person",
            "passport",
            "destination_country",
            "start_date",
            "end_date",
            "travel_motives",
            "status",
            "request_date",
            # "attachments",
        ]


class VisaRequestCreateSerializerV1(
    DynamicFieldsMixin,
    serializers.ModelSerializer,
):

    person = serializers.PrimaryKeyRelatedField(
        queryset=Person.objects.all()
    )

    passport = serializers.PrimaryKeyRelatedField(
        queryset=Passport.objects.all()
    )

    destination_country = serializers.PrimaryKeyRelatedField(
        queryset=Country.objects.all()
    )

    class Meta:

        model = VisaRequest

        fields = [
            "person",
            "passport",
            "destination_country",
            "start_date",
            "end_date",
            "travel_motives",
            "status",
        ]

        extra_kwargs = {
            "person": {
                "required": True
            },
            "passport": {
                "required": True
            },
            "destination_country": {
                "required": True
            },
            "start_date": {
                "required": True
            },
            "end_date": {
                "required": True
            },
            "travel_motives": {
                "required": True
            },
            "status": {
                "required": False
            },
        }

    def validate(self, data):

        start_date = data.get(
            "start_date"
        )

        end_date = data.get(
            "end_date"
        )

        passport = data.get(
            "passport"
        )

        if (
            start_date
            and end_date
            and start_date > end_date
        ):
            raise serializers.ValidationError(
                "La fecha de inicio no puede ser mayor que la fecha de fin."
            )

        if (
            passport
            and start_date
            and passport.expiration_date < start_date
        ):
            raise serializers.ValidationError(
                "El pasaporte está vencido para la fecha del viaje."
            )

        return data


class VisaRequestUpdateSerializerV1(
    DynamicFieldsMixin,
    serializers.ModelSerializer,
):

    destination_country = serializers.PrimaryKeyRelatedField(
        queryset=Country.objects.all(),
        required=False,
    )

    class Meta:

        model = VisaRequest

        fields = [
            "destination_country",
            "start_date",
            "end_date",
            "travel_motives",
            "status",
        ]

    def validate(self, data):

        instance = self.instance

        start_date = data.get(
            "start_date",
            instance.start_date,
        )

        end_date = data.get(
            "end_date",
            instance.end_date,
        )

        if start_date > end_date:
            raise serializers.ValidationError(
                "La fecha de inicio no puede ser mayor que la fecha de fin."
            )

        return data


class VisaRequestRetrieveSerializerV1(
    DynamicFieldsMixin,
    serializers.ModelSerializer,
):
    person = PersonSimpleSerializer(read_only=True)
    passport = PassportSerializerV1(read_only=True)
    destination_country = CountrySerializer(read_only=True)
    # attachments = VisaAttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = VisaRequest
        fields = [
            "id",
            "person",
            "passport",
            "destination_country",
            "start_date",
            "end_date",
            "travel_motives",
            "status",
            "request_date",
            # "attachments",
        ]