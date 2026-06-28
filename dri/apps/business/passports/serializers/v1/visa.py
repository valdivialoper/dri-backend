from rest_framework import serializers

from django_restql.mixins import DynamicFieldsMixin

from apps.business.passports.models.visa import Visa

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


class VisaSerializerV1(
    DynamicFieldsMixin,
    serializers.ModelSerializer,
):

    holder = PersonSimpleSerializer(
        read_only=True
    )

    passport = PassportSerializerV1(
        read_only=True
    )

    country = CountrySerializer(
        read_only=True
    )

    class Meta:

        model = Visa

        fields = [
            "id",
            "holder",
            "passport",
            "country",
            "issue_date",
            "validity_start_date",
            "expiration_date",
            "status",
        ]


class VisaCreateSerializerV1(
    DynamicFieldsMixin,
    serializers.ModelSerializer,
):

    holder = serializers.PrimaryKeyRelatedField(
        queryset=Person.objects.all()
    )

    passport = serializers.PrimaryKeyRelatedField(
        queryset=Passport.objects.all()
    )

    country = serializers.PrimaryKeyRelatedField(
        queryset=Country.objects.all()
    )

    class Meta:

        model = Visa

        fields = [
            "holder",
            "passport",
            "country",
            "issue_date",
            "validity_start_date",
            "expiration_date",
            "status",
        ]

        extra_kwargs = {
            "holder": {
                "required": True
            },
            "passport": {
                "required": True
            },
            "country": {
                "required": True
            },
            "issue_date": {
                "required": True
            },
            "validity_start_date": {
                "required": True
            },
            "expiration_date": {
                "required": True
            },
            "status": {
                "required": False
            },
        }

    def validate(self, data):

        issue_date = data.get(
            "issue_date"
        )

        validity_start_date = data.get(
            "validity_start_date"
        )

        expiration_date = data.get(
            "expiration_date"
        )

        passport = data.get(
            "passport"
        )

        if (
            validity_start_date
            and expiration_date
            and validity_start_date > expiration_date
        ):
            raise serializers.ValidationError(
                "La fecha de inicio de validez no puede ser mayor que la fecha de vencimiento."
            )

        if (
            issue_date
            and validity_start_date
            and issue_date > validity_start_date
        ):
            raise serializers.ValidationError(
                "La fecha de emisión no puede ser posterior a la fecha de inicio de validez."
            )

        if (
            issue_date
            and expiration_date
            and expiration_date <= issue_date
        ):
            raise serializers.ValidationError(
                "La fecha de vencimiento debe ser posterior a la fecha de emisión."
            )

        if (
            passport
            and issue_date
            and passport.expiration_date < issue_date
        ):
            raise serializers.ValidationError(
                "El pasaporte está vencido para la fecha de emisión de la visa."
            )

        return data


class VisaUpdateSerializerV1(
    DynamicFieldsMixin,
    serializers.ModelSerializer,
):

    country = serializers.PrimaryKeyRelatedField(
        queryset=Country.objects.all(),
        required=False,
    )

    class Meta:

        model = Visa

        fields = [
            "country",
            "issue_date",
            "validity_start_date",
            "expiration_date",
            "status",
        ]

    def validate(self, data):

        instance = self.instance

        issue_date = data.get(
            "issue_date",
            instance.issue_date,
        )

        validity_start_date = data.get(
            "validity_start_date",
            instance.validity_start_date,
        )

        expiration_date = data.get(
            "expiration_date",
            instance.expiration_date,
        )

        if validity_start_date > expiration_date:
            raise serializers.ValidationError(
                "La fecha de inicio de validez no puede ser mayor que la fecha de vencimiento."
            )

        if issue_date > validity_start_date:
            raise serializers.ValidationError(
                "La fecha de emisión no puede ser posterior a la fecha de inicio de validez."
            )

        if expiration_date <= issue_date:
            raise serializers.ValidationError(
                "La fecha de vencimiento debe ser posterior a la fecha de emisión."
            )

        return data


class VisaRetrieveSerializerV1(
    DynamicFieldsMixin,
    serializers.ModelSerializer,
):

    holder = PersonSimpleSerializer(read_only=True)
    passport = PassportSerializerV1(read_only=True)
    country = CountrySerializer(read_only=True)

    class Meta:

        model = Visa

        fields = [
            "id",
            "holder",
            "passport",
            "country",
            "issue_date",
            "validity_start_date",
            "expiration_date",
            "status",
        ]