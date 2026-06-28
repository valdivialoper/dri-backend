from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets, mixins

from shared.docs import CustomOpenApiParameters
from apps.system.notifications.gateway.serializers.task import TaskSerializer
from apps.system.notifications.gateway.managers.tasks import TasksManager
from apps.system.notifications.views.api.mixins.list import ListTaskMixin


@extend_schema_view(
    retrieve=extend_schema(
        tags=["Tareas"],
        description="Obtiene los detalles de una tarea",
        summary="Obtiene los detalles de una tarea",
        parameters=[CustomOpenApiParameters.QUERY],
    ),
    list=extend_schema(
        tags=["Tareas"],
        description="Lista las tareas",
        summary="Lista las tareas",
        parameters=[CustomOpenApiParameters.QUERY],
    ),
)
class TaskViewSet(
    ListTaskMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    manager = TasksManager()
    queryset = manager.all()
    serializer_class = TaskSerializer
