from rest_framework.routers import DefaultRouter

from apps.business.missions.views.mission_request import (
    MissionRequestViewSet,
)


r = DefaultRouter(trailing_slash=True)

r.register("mission_request", MissionRequestViewSet, basename="mission_request"),

urlpatterns = r.urls
