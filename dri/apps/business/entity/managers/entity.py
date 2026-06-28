from typing import Dict, Any
import typing

from django.db import transaction
from django.db.models import QuerySet
from rest_framework.request import Request

from apps.business.entity.managers.province import ProvinceManager
from apps.business.entity.models.entity import Entity
from apps.business.entity.models.province import Province
from shared.managers import (
    ModelManager,
    UpdateModelUseCaseMixin,
    CreateModelUseCaseMixin,
)


class EntityManager(
    CreateModelUseCaseMixin, UpdateModelUseCaseMixin, ModelManager, model=Entity
):

    def get_province_of(self, entity: Entity) -> Province | None:
        if entity.dpa:
            province_dpa = entity.dpa[:2]
            province = ProvinceManager().get_by_dpa(province_dpa)
            return province

        return None

    @transaction.atomic
    def update_entity(self, instance: Entity, **kwargs) -> Entity:
        update_fields = [
            key for key, value in kwargs.items() if getattr(instance, key) != value
        ]

        for field in update_fields:
            setattr(instance, field, kwargs.get(field))

        instance.save(update_fields=update_fields)
        return instance

    @transaction.atomic
    def create(self, data: typing.Dict[str, typing.Any]) -> Entity:
        if "request" in data and isinstance(data["request"], Request):
            data.pop("request")

        instance = self.model(**data)
        instance.type = Entity.EntityTypesChoice.FOREIGN_COMPANY
        instance.save()
        return instance
