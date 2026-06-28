from rest_framework.routers import DefaultRouter

from apps.system.observability import views

logs_router = DefaultRouter()

logs_router.register(r"observability/crud-events", views.LogsCRUDEventViewSet)
logs_router.register(r"observability/request-events", views.LogsRequestEventViewSet)
logs_router.register(r"observability/login-events", views.LogsLoginEventViewSet)

urlpatterns = logs_router.urls
