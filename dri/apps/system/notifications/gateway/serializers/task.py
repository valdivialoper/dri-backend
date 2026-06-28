from django_restql.mixins import DynamicFieldsMixin
from rest_framework import serializers

from apps.system.notifications.models import Task
from shared.serializers import AlphaSortedFieldsSerializer


class TaskSerializer(
    DynamicFieldsMixin,
    AlphaSortedFieldsSerializer,
    serializers.HyperlinkedModelSerializer,
):
    url = serializers.HyperlinkedIdentityField(view_name="task-detail#v1")
    id = serializers.PrimaryKeyRelatedField(read_only=True)
    state = serializers.CharField()
    payload = serializers.JSONField()
    creation = serializers.DateField()

    class Meta:
        model = Task
        fields = ["id", "url", "state", "payload", "creation"]
