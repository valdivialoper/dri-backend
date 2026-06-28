from datetime import datetime, timedelta

import pytz
from axes.models import AccessAttempt
from django.conf import settings
from django.utils import timezone
from django.utils.timezone import localtime
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers


class AccessAttemptSerializer(serializers.ModelSerializer):
    remaining_minutes = serializers.SerializerMethodField()
    blocked_until = serializers.SerializerMethodField()

    @extend_schema_field(datetime)
    def get_blocked_until(self, obj) -> datetime:
        cooloff_time = settings.AXES_COOLOFF_TIME * 60
        block_until = obj.attempt_time + timedelta(minutes=cooloff_time)
        timestamp = localtime(block_until, pytz.timezone(settings.TIME_ZONE))
        return timestamp.isoformat()

    @extend_schema_field(int)
    def get_remaining_minutes(self, obj):
        cooloff_time = settings.AXES_COOLOFF_TIME * 60
        block_until = obj.attempt_time + timedelta(minutes=cooloff_time)
        remaining_time = block_until - timezone.now()
        return int(remaining_time.seconds / 60)

    class Meta:
        model = AccessAttempt
        exclude = ["get_data", "post_data", "path_info", "http_accept"]
