from rest_framework import decorators, request, response, status

from apps.system.notifications import bus
from apps.system.notifications.models import Task, OnTaskCreated


class CreateTaskMixin:
    bus = CustomEventBus()
    topic: str = None
    version: str = None

    @decorators.action(methods=["POST"], detail=False)
    def make(self, r: request.Request, *args, **kwargs):
        assert self.topic is not None

        task = Task.objects.create()
        # noinspection PyUnresolvedReferences
        serializer = self.get_serializer(data=r.data, context={"request": self.request})
        serializer.is_valid(raise_exception=True)

        bus.dispatch(
            OnTaskCreated(
                **{
                    "task": task,
                    "data": serializer.data | serializer.validated_data,
                }
            )
        )

        # noinspection PyUnresolvedReferences
        serializer = TaskSerializer(instance=task, context={"request": self.request})
        return response.Response(serializer.data, status=status.HTTP_201_CREATED)
