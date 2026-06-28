from apps.system.notifications.models import Task
from shared.managers import ModelManager


class TasksManager(ModelManager, model=Task): ...
