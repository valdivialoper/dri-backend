import django_filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins

from apps.system.notifications.models import Task


class TaskFilterSet(django_filters.FilterSet):
    class Meta:
        model = Task
        fields = {
            "creation": ["exact", "gte", "lte"],
            "state": ["exact", "in"],
        }


class ListTaskMixin(mixins.ListModelMixin):
    filter_backends = (DjangoFilterBackend,)
    filterset_class = TaskFilterSet
