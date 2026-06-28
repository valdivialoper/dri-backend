import re
from dataclasses import dataclass
from typing import Type, Any, Optional

from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _
from django_restql.fields import DynamicSerializerMethodField
from django_restql.mixins import DynamicFieldsMixin
from django_restql.parser import Query
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework.serializers import Serializer

from shared.utils import truncate_to_x_decimals, DjangoRestqlUtils, reverse_querystring
from shared.validations import parse_money_char_value


class TruncatedCharLikeFloatField(serializers.CharField):
    """
    Campo que representa un valor de coma flotante truncado a una cantidad de decimales específica (por defecto en 2)
    """

    def __init__(self, decimal_places=2):
        """
        :param decimal_places: Cantidad de decimales a truncar
        """
        super().__init__()
        self.decimal_places = decimal_places

    default_error_messages = {
        "incorrect_type": "Tipo de dato incorrecto. Se esperó un string, pero se recibió {input_type}",
        "invalid_value": "Valor inválido {value}",
        "min_value": "El valor debe ser mayor que 0",
    }

    def to_representation(self, value):
        return value

    def to_internal_value(self, data):
        if not isinstance(data, str):
            self.fail("incorrect_type", input_type=type(data).__name__)
        try:
            value = parse_money_char_value(data, self.decimal_places)
        except Exception:
            self.fail("invalid_value", value=data)

        if value == 0:
            self.fail("min_value")

        return value


class TruncatedFloatField(serializers.FloatField):
    """
    Campo que representa un valor de coma flotante truncado a una cantidad de decimales específica (por defecto en 2)
    """

    def __init__(self, decimal_places=2):
        """
        :param decimal_places: Cantidad de decimales a truncar
        """
        super().__init__()
        self.decimal_places = decimal_places

    default_error_messages = {
        "incorrect_type": "Tipo de dato incorrecto. Se esperó un float, pero se recibió {input_type}",
        "min_value": "El valor debe ser mayor que 0",
    }

    def to_representation(self, value):
        return value

    def to_internal_value(self, data):

        try:
            data = float(data)
        except ValueError:
            self.fail("incorrect_type")

        if not data > 0:
            self.fail("min_value")

        value = truncate_to_x_decimals(data)

        return value


class PercentField(serializers.FloatField):
    """
    Campo que representa un valor de porcentaje
    """

    def __init__(self, min_value=0):
        super().__init__(max_value=100, min_value=min_value)

    def to_internal_value(self, data):
        if 0 <= data <= 1:
            return data

        return data / 100

    def to_representation(self, value):
        return float(value)


class KeywordsField(serializers.ListField):
    """
    ListField to handle keywords. Serialize keywords internally as a string joined by semicolon.

    Given:
        * ['keyword-one', 'keyword-two', 'keyword-three']

    Serialize as:
        * 'keyword-one;keyword-two;keyword-three'
    """

    default_error_messages = {
        "not_a_list": _('Expected a list of items but got type "{input_type}".'),
        "empty": _("This list may not be empty."),
        "min_length": _("Ensure this field has at least {min_length} elements."),
        "max_length": _("Ensure this field has no more than {max_length} elements."),
    }

    class _KeywordField(serializers.CharField):

        keyword_regex = r"^[a-zA-Z]+(?:[ -_][a-zA-Z]+)*$"

        default_error_messages = {
            "invalid_keyword": "Invalid keyword",
        }

        def __init__(self, **kwargs):
            super().__init__(**kwargs)

            validator = RegexValidator(
                re.compile(self.keyword_regex, re.UNICODE),
                message=self.default_error_messages["invalid_keyword"],
            )
            self.validators.append(validator)

    child = _KeywordField()

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.min_length = kwargs.pop("min_length", None)
        self.max_length = kwargs.pop("max_length", None)

        self.validators.clear()

    def to_representation(self, data):
        return data.split(";")

    def to_internal_value(self, data):
        if self.min_length and not len(data) >= self.min_length:
            self.fail("min_length", min_length=self.min_length)

        if self.max_length and not len(data) <= self.max_length:
            self.fail("max_length", max_length=self.max_length)

        data = super().to_internal_value(data)
        return ";".join(data)


class WordLimitedCharField(serializers.CharField):
    """
    CharField class to restrict word count.
    """

    default_error_messages = {
        "min_word_count": "Word count lower bound not reached, min {min_word_count} words}",
        "max_word_count": "Word count limit exceeded, up to {max_word_count} words",
    }

    def __init__(self, max_word_count: int, min_word_count=0, **kwargs):
        kwargs.pop("min_length", None)
        kwargs.pop("max_length", None)

        super().__init__(**kwargs)

        if max_word_count:
            assert (
                min_word_count <= max_word_count
            ), "min_word_count must be less than max_word_count"

        self.max_word_count = max_word_count
        self.min_word_count = min_word_count

    def _word_count(self, value: str) -> int:
        return len(value.split(" "))

    def to_internal_value(self, data):
        data = super().to_internal_value(data)

        if not self._word_count(data) >= self.min_word_count:
            self.fail("min_word_count", min_word_count=self.min_word_count)

        if not self._word_count(data) <= self.max_word_count:
            self.fail("max_word_count", max_word_count=self.max_word_count)

        return data


class PdfFileField(serializers.FileField):

    def to_internal_value(self, data):
        # Optionally, validate the file content type
        data = super().to_internal_value(data)

        if data.content_type != "application/pdf":
            raise ValidationError(
                "Invalid file content type. Only PDF files are allowed."
            )

        return data


class UniqueFieldsListField(serializers.ListField):

    default_error_messages = {
        "unique_value": _("Duplicated values for field {unique_field}"),
    }

    def __init__(self, **kwargs):
        self.unique: set[str] | None = kwargs.pop("unique", None)
        super().__init__(**kwargs)

    def to_internal_value(self, data):
        if self.unique:
            for unique_f in self.unique:
                values = [data[unique_f] for i in data]

                if not len(set(values)) == len(values):
                    self.fail("unique_value", unique_field=unique_f)

        return data


@dataclass(frozen=True)
class URLConfig:
    view_name: str
    path_params: dict[str, Any] | None = None
    query_params: dict[str, Any] | None = None


@dataclass(frozen=True)
class HyperlinkedNestedMethodConfig:
    """
    Represents a configuration for a nested and hyperlinked method.

    This class is used to define and store the configuration required to handle
    hyperlinked nested relations in serializers. It includes information
    about the related instance, URL configuration, and an optional serializer
    class.

    Attributes:
        instance (Any): The related instance associated with the hyperlinked
        nested configuration.

        url_config (URLConfig): The configuration object that holds the URL
        data related to this nested relation.

        serializer_class (type(serializers.Serializer) | None): The serializer
        class (if any) associated with the current nested method configuration.
        If not provided, the default value is `None`.
    """

    instance: Any
    url_config: URLConfig
    serializer_class: Optional[type(serializers.Serializer)] = None


class HyperlinkedNestedSerializerMethodField(DynamicSerializerMethodField):
    """
    A specialized field that integrates HATEOAS (Hypermedia as the Engine of Application State)
    with nested resource serialization in a single field.

    This field allows:
     - Dynamically generating hyperlinked URLs for related resources.
     - Serializing nested resources when query arguments specify field inclusion or exclusion.

    Behavior:
      - If query parameters request specific nested fields, the related resource(s) will be serialized using the provided `serializer_class`, respecting the parsed query structure.
      - Otherwise, the field will return a hyperlink to the related resource, constructed using a method defined on the parent serializer.

    Parameters:
        serializer_class (Type[Serializer]): The serializer class to use for nested resource serialization.
        source (str, optional): The source attribute from which the field retrieves data. Defaults to `None`,
            which assigns it to the field name.
        many (bool, optional): Whether the field should handle multiple related instances. Defaults to `False`.
        method_name (str): The name of the method on the parent serializer responsible for
            providing the URL configuration. By default, is resolved with get_<field_name>

    Raises:
        ImproperlyConfigured: If the method specified in `method_name` does not return a tuple with the instance(s) to serialize and a `URLConfig`.

    Example:
        class ExampleSerializer(serializers.Serializer):
            related_resource = HyperlinkedNestedSerializerMethodField(
                serializer_class=NestedResourceSerializer
            )

            def get_related_resource(self, obj, parsed_query):
                instance = obj.related_resource

                url_config = URLConfig(
                    view_name="related-resource-detail",
                    path_params={"pk": instance.related.id}
                )

                return instance, url_config
    """

    def __init__(
        self,
        serializer_class: Type[Serializer] = None,
        many: bool = False,
        method_name: str = None,
        **kwargs,
    ):
        super().__init__(method_name=method_name, **kwargs)
        self._restql_utils = DjangoRestqlUtils()

        self.serializer_class = serializer_class
        self.many = many

    # noinspection PyTypeChecker,PyUnresolvedReferences,PyCallingNonCallable
    def to_representation(self, value):
        method = getattr(self.parent, self.method_name)

        is_parsed_query_available = (
            hasattr(self.parent, "restql_nested_parsed_queries")
            and self.field_name in self.parent.restql_nested_parsed_queries
        )

        if is_parsed_query_available:
            parsed_query = self.parent.restql_nested_parsed_queries[self.field_name]
        else:
            # Include all fields
            parsed_query = Query(
                field_name=None,
                included_fields=["*"],
                excluded_fields=[],
                aliases={},
                arguments={},
            )

        has_fields = (
            parsed_query.included_fields
            and "*" not in parsed_query.included_fields
            or parsed_query.excluded_fields
            or parsed_query.aliases
        )

        config = method(value)

        if not config:
            return None

        self._validate_config(config)

        if has_fields:
            if config.instance is None:
                return None

            self.serializer_class = config.serializer_class or self.serializer_class

            if issubclass(self.serializer_class, DynamicFieldsMixin):
                return self.serializer_class(
                    instance=config.instance,
                    context=self.context,
                    parsed_query=parsed_query,
                    many=self.many,
                ).data
            else:
                return self.serializer_class(
                    instance=config.instance,
                    context=self.context,
                    many=self.many,
                ).data

        return self.reverse_url(config.url_config)

    def reverse_url(self, url_config: URLConfig):
        return reverse_querystring(
            view_name=url_config.view_name,
            kwargs=url_config.path_params,
            query_kwargs=url_config.query_params,
            request=self.parent.context.get("request"),
        )

    def _validate_config(self, config):
        if not isinstance(config, HyperlinkedNestedMethodConfig):
            raise ValueError(
                f"Invalid return of {self.__class__.__name__} in {self.parent.__class__.__name__}, expected a {HyperlinkedNestedMethodConfig.__name__}, got {type(config).__name__}"
            )

        if self.serializer_class is None and config.serializer_class is None:
            raise ValueError(
                f"The field '{self.field_name}' in {self.parent.__class__.__name__}'s is missing a 'SerializerClass' for nested representation"
                f"for '{self.__class__.__name__}'. Specify one during initialization or in {HyperlinkedNestedMethodConfig.__name__}."
            )
