import re

from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from apps.business.persons.utils import CubanIdentityCardParser


class CubanIdentityCardNumberField(serializers.CharField):
    default_error_messages = {
        "format": _("Wrong format"),
        "age_format": _("Wrong format, unable to parse age from {value}"),
        "date_of_birth_format": _(
            "Wrong format, unable to parse date of birth from {value}"
        ),
    }

    def __init__(self, **kwargs):
        super().__init__(min_length=11, max_length=11, **kwargs)

    def to_representation(self, value):
        return value

    def validate_format(self, value):
        try:
            return CubanIdentityCardParser(value)
        except Exception:
            raise self.fail("format")

    def validate_parsable_date_of_birth(self, parser: CubanIdentityCardParser):
        try:
            parser.parse_date_of_birth()
        except Exception:
            raise self.fail("date_of_birth_format", value=parser.value)

    def validate_parsable_sex(self, parser: CubanIdentityCardParser):
        try:
            parser.parse_sex()
        except Exception:
            raise self.fail("date_of_birth_format", value=parser.value)

    def to_internal_value(self, value):
        value = super().to_internal_value(value)

        parser = self.validate_format(value)
        self.validate_parsable_date_of_birth(parser)
        self.validate_parsable_sex(parser)

        return value


class PersonNameField(serializers.CharField):

    name_regex = r"^[a-zA-ZáéíóúÁÉÍÓÚñÑ]+([ '-][a-zA-ZáéíóúÁÉÍÓÚñÑ]+)*$"

    default_error_messages = {
        "invalid_name": "Invalid person name",
    }

    def is_a_valid_name(self, value):
        return re.compile(self.name_regex).match(value)

    def to_representation(self, value):
        return value

    def to_internal_value(self, data):
        data = super().to_internal_value(data)

        if not self.is_a_valid_name(data):
            self.fail("invalid_name")

        return data
