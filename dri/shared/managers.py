import typing
from typing import T

from django.db import transaction, models
from django.db.models import Manager
from rest_framework.request import Request


class ModelManager(Manager):
    def __init__(self) -> None:
        temp = self.model
        super().__init__()
        self.model = temp

    def __init_subclass__(cls, model: T) -> None:
        cls.model = model
        return super().__init_subclass__()


class CreateModelUseCaseMixin(Manager):

    @transaction.atomic
    def create(self, data: typing.Dict[str, typing.Any]) -> models.Model:
        if "request" in data and isinstance(data["request"], Request):
            data.pop("request")

        instance = self.model(**data)
        instance.save()
        return instance


class UpdateModelUseCaseMixin(Manager):

    @transaction.atomic
    def update(
        self, instance: models.Model, data: typing.Dict[str, typing.Any]
    ) -> models.Model:
        if "request" in data and isinstance(data["request"], Request):
            data.pop("request")

        for field, value in data.items():
            setattr(instance, field, value)
        instance.save()
        return instance


class DeleteModelUseCaseMixin(Manager):

    @transaction.atomic
    def delete(self, instance: models.Model, request) -> None:
        instance.delete()
