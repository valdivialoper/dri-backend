import abc
import enum
from collections import OrderedDict
from typing import Any

from django.db.models import Model
from django.utils.translation import gettext_lazy as _
from django_restql.fields import DynamicSerializerMethodField
from django_restql.mixins import DynamicFieldsMixin
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from shared.utils import ModelViewNameMapper, ObjectResolverByUrl
from shared.validations import DateTimeValidations


class KeySerializer(serializers.Serializer):
    key = serializers.CharField()


class AcronymSerializer(serializers.Serializer):
    acronym = serializers.CharField()


class ValueSerializer(serializers.Serializer):
    value = serializers.CharField()


class LabelSerializer(serializers.Serializer):
    label = serializers.CharField()


class KeyValueSerializer(DynamicFieldsMixin, KeySerializer, ValueSerializer):
    """
    Serializer for key - value responses
    """

    pass


class KeyLabelSerializer(KeySerializer, LabelSerializer):
    """
    Serializer for key - label responses
    """

    pass


class KeyLabelAcronymSerializer(KeySerializer, LabelSerializer, AcronymSerializer):
    """
    Serializer for key - label - acronym  responses
    """

    pass


class DateTimeRangeQuerySerializer(serializers.Serializer):
    min_date = serializers.DateTimeField(allow_null=True)
    max_date = serializers.DateTimeField(allow_null=True)

    def validate(self, attrs):
        if attrs.get("min_date") and attrs.get("max_date"):
            DateTimeValidations.validate_date_range(
                start_date=attrs.get("min_date"), end_date=attrs.get("max_date")
            )

        if attrs.get("max_date") and not attrs.get("min_date"):
            DateTimeValidations.validate_until_now(date=attrs.get("max_date"))

        return attrs


class AlphaSortedFieldsSerializer(serializers.Serializer):
    """
    Serializer that sorts fields alphabetically. Order first 'url' and 'id' fields typically resources identifiers
    """

    sorted_first_fields: set[str] = ("url", "id")

    def sort_fields(self, representation: dict[str, Any]) -> dict:
        """
        Sort representation keys alphabetically.
        Place first those fields in sorted_first_fields prop, by default identity fields ('id' and 'url')
        and last meta fields (starting with '_')


        :param representation: default
        :return: sorted dict
        """

        # Sort the fields alphabetically by key
        sorted_representation = OrderedDict(sorted(representation.items()))

        # Extract sorted fists fields
        sorted_first_dict = {
            field: sorted_representation.pop(field)
            for field in self.sorted_first_fields
            if field in sorted_representation
        }

        # Extract meta fields
        meta_fields_dict = {
            field: sorted_representation.get(field)
            for field in representation
            if field.startswith("_") or field == "meta"
        }

        if sorted_first_dict:
            sorted_representation = {**sorted_first_dict, **sorted_representation}

        if meta_fields_dict:
            for field in meta_fields_dict:
                sorted_representation.pop(field)
            sorted_representation = {**sorted_representation, **meta_fields_dict}

        return sorted_representation

    def to_representation(self, instance):
        return self.sort_fields(super().to_representation(instance))


class ResourceActionListSerializer(DynamicFieldsMixin, serializers.ListSerializer):
    class _Child(DynamicFieldsMixin, serializers.Serializer):
        action = serializers.CharField()
        ref = serializers.CharField()

    child = _Child()


class ContentObjectResolverByUrlMixin(ModelViewNameMapper, serializers.Serializer):
    """
    Serializer for inject into validated_data the model instance corresponding to a GenericForeignKey field,
    generally referred to 'content_object'.

    Given:
        - url_field: str = "url"
        - content_type_object_field: str = "content_object"
        - content_type_field: str = "content_type"
        - content_object_field: str = "content_object"
    """

    # Serializer Field name for the object
    object_url_serializer_field_name: str = "url"

    # Serializer field name for the content object
    content_type_serializer_field_name: str = "content_type"

    # Key for the content_object in serializer validated_data
    object_field_name_in_validated_data: str = "content_object"

    def to_internal_value(self, data):
        data = super().to_internal_value(data)
        model_class = self.get_model_class(data)
        content_object: Model | None = self.get_content_object(
            url=data["url_field"],
            view_name=self.get_detail_view_name_by_model(model_class),
            queryset=model_class.objects.all(),
        )

        if not content_object:
            raise ValidationError(
                {
                    f"{self.object_url_serializer_field_name}": "No se encontró la instancia."
                }
            )

        data[self.object_field_name_in_validated_data] = content_object
        return data

    def get_model_class(self, data):
        model_class = data[self.content_type_serializer_field_name].model_class()
        return model_class

    def get_content_object(self, url, view_name, queryset):
        return ObjectResolverByUrl(
            url=url,
            queryset=queryset,
            view_name=view_name,
            request=self.context.get("request"),
        )()


class RequestInjectedMixin(serializers.Serializer):
    """
    Serializer mixin that adds request injection to validated_data.
    """

    def to_internal_value(self, data):
        data = super().to_internal_value(data)
        data["request"] = self.context["request"]
        return data


class UniqueFieldsSerializers(serializers.Serializer):
    """
    Serializer for check unique constraints at ListFields.
    Must specify unique fields in unique_fields property in format list_field.prop, where 'list_field' is an ListField
    and prop is the field to be checked.
    """

    unique_fields = ()

    default_error_messages = {
        "unique_value": _(
            "Duplicated values for field '{unique_field}' at list '{list_prop}'"
        ),
    }

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def validate(self, attrs):
        if not self.unique_fields:
            return attrs

        for unique_f in self.unique_fields:
            prop, field = unique_f.split(".")
            values = [i[field] for i in attrs[prop]]
            if not len(set(values)) == len(values):
                self.fail("unique_value", unique_field=field, list_prop=prop)

        return attrs


class Action:
    class Method(enum.StrEnum):
        GET = "GET"
        POST = "POST"
        PUT = "PUT"
        DELETE = "DELETE"
        PATCH = "PATCH"
        OPTIONS = "OPTIONS"
        HEAD = "HEAD"

    name: str
    method: Method

    @abc.abstractmethod
    def get_url(self, obj: Model, context: dict[str, Any]) -> str:
        pass

    @abc.abstractmethod
    def available(self, obj: Model, context: dict[str, Any]) -> bool:
        pass


class WithActionsSerializer(DynamicFieldsMixin, serializers.Serializer):
    """
    Serializer for defining resource actions.
    """

    class ActionSerializer(DynamicFieldsMixin, serializers.Serializer):
        name = serializers.CharField()
        method = serializers.CharField()
        url = serializers.CharField()

    actions = DynamicSerializerMethodField()
    action_list: list[Action]

    @extend_schema_field(serializers.ListField(child=ActionSerializer()))
    def get_actions(self, instance, parsed_query):
        actions = []

        for action in self.action_list:
            if action.available(obj=instance, context=self.context):
                actions.append(
                    {
                        "name": action.name,
                        "method": action.method,
                        "url": action.get_url(obj=instance, context=self.context),
                    }
                )

        return self.ActionSerializer(
            instance=actions,
            many=True,
            context=self.context,
            parsed_query=parsed_query,
        ).data
