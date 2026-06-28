from dauto.drf.viewsets import mixin as dauto_mixins
from django.core.exceptions import (
    ImproperlyConfigured,
    ValidationError as DjangoValidationError,
)
from django.db import models
from django.db.models.manager import BaseManager
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_lazy as _
from rest_framework import viewsets, status, mixins
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, ValidationError as RestValidationError
from rest_framework.response import Response


class ValidateModelMixin:
    """
    Mixin para validar los datos de entrada del modelo.
    """

    success_validation_message = {"message": _("Datos válidos")}

    def get_model_manager(self) -> models.Manager:
        try:
            manager = getattr(self, "manager")
            return manager
        except Exception as e:
            raise ImproperlyConfigured(
                f"Missing model manager class to perform validation in {self.__class__.__name__}"
            )

    def get_model(self) -> models.Model:
        manager = self.get_model_manager()
        return manager.model

    @action(
        methods=["POST"],
        detail=False,
        url_path="validate",
        url_name="validate",
    )
    def validate(self, request):
        pk = request.data.get("id", None)
        instance = self.get_model_manager().filter(pk=pk).first()

        if pk is not None and instance is None:
            raise NotFound(
                f"{self.get_model()._meta.verbose_name.title()} no encontrada."
            )

        serializer = self.get_serializer(
            instance=instance, data=self.request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)

        return Response(self.success_validation_message)


class ReadSerializerMixin:
    """
    Mixin que brinda los mecanismos para determinar el serializador de lectura del ViewSet.
    """

    def get_read_serializer(self: viewsets.GenericViewSet, *args, **kwargs):
        """
        Return the serializer instance that should be used for validating and
        deserializing input, and for serializing output.
        """
        action = None
        if hasattr(self, "action") and self.action is not None:
            action = self.action
            self.action = None

        method = self.request.method
        self.request.method = "GET"
        self.action = "retrieve"
        serializer_class = self.get_serializer_class()

        if hasattr(self, "action"):
            self.action = action

        self.request.method = method
        kwargs.setdefault("context", self.get_serializer_context())
        return serializer_class(*args, **kwargs)


class GetModelManagerMixin[T: BaseManager]:

    def get_manager(self) -> T:
        if not hasattr(self, "manager"):
            raise AttributeError(f"Missing manager at {self.__class__.__name__}")

        return self.manager


class CreateVerboseModelMixin(
    GetModelManagerMixin,
    ReadSerializerMixin,
    dauto_mixins.CreateVerboseModelMixin,
):

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        read_serializer = self.get_read_serializer(
            self.get_read_object(serializer.instance)
        )
        headers = self.get_success_headers(read_serializer.data)
        return Response(
            read_serializer.data, status=status.HTTP_201_CREATED, headers=headers
        )

    def create_operation(self, data: object) -> models.Model:
        try:
            return self.get_manager().create(data)
        except DjangoValidationError as e:
            raise RestValidationError(
                e.message if hasattr(e, "message") else e.message_dict
            )

    def perform_create(self, serializer):
        serializer.instance = self.create_operation(serializer.validated_data)


class UpdateVerboseModelMixin(
    GetModelManagerMixin,
    ReadSerializerMixin,
    dauto_mixins.UpdateVerboseModelMixin,
):

    # noinspection PyArgumentList
    def update_operation(self, instance: models.Model, data: object) -> models.Model:
        self.get_manager().update(instance, data)
        return instance

    def perform_update(self, serializer):
        try:
            serializer.instance = self.update_operation(
                serializer.instance,
                serializer.validated_data,
            )
        except DjangoValidationError as e:
            raise RestValidationError(
                e.message if hasattr(e, "message") else e.message_dict
            )


class CustomDestroyModelMixin(
    GetModelManagerMixin,
    mixins.DestroyModelMixin,
):
    def delete_operation(self, object: models.Model, request) -> None:
        try:
            self.get_manager().delete(object, request)
        except DjangoValidationError as e:
            raise RestValidationError(e.message_dict)

    # noinspection PyUnresolvedReferences
    def perform_destroy(self, instance):
        self.delete_operation(instance, self.request)


class PUTMethodRemoverMixin(viewsets.GenericViewSet):
    """
    Mixin que remueve la operación 'PUT' de la vista
    """

    http_method_names = [
        "get",
        "post",
        # "put",
        "patch",
        "delete",
        "head",
        "options",
        "trace",
    ]


class MultipleFieldLookupMixin:
    """
    Apply this mixin to any view or viewset to get multiple field filtering
    based on multiples url kwargs.
    """

    #  Treats lookup
    lookup_url_kwargs: dict[str, str] = {}

    # noinspection PyUnresolvedReferences
    def get_object(self):
        queryset = self.get_queryset()  # Get the base queryset
        queryset = self.filter_queryset(queryset)  # Apply any filter backends
        filter = {}
        for url_kwarg, field in self.lookup_url_kwargs.items():
            filter[field] = self.request.kwargs[url_kwarg]
        obj = get_object_or_404(queryset, **filter)  # Lookup the object
        self.check_object_permissions(self.request, obj)
        return obj
