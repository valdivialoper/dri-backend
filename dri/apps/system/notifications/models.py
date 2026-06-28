from django.db import models
from dataclasses import dataclass


@dataclass
class OnTaskCreated:
    task:'Task'
    payload:dict

class Task(models.Model):
    class State(models.TextChoices):
        EXECUTING = "EXECUTING", "EXECUTING"
        ERROR = "ERROR", "ERROR"
        COMPLETED = "COMPLETED", "COMPLETED"

    state = models.CharField(
        max_length=100, choices=State.choices, default=State.EXECUTING
    )
    payload = models.JSONField(blank=True, null=True)
    creation = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.id} - {self.state}"

    class Meta:
        db_table = "tareas"
        