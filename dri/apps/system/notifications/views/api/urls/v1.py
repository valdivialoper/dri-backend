""" Módulo para definir las urls del api asociadas a la app tasks """

from rest_framework.routers import DefaultRouter

from apps.system.notifications.views.api.tasks import TaskViewSet

router = DefaultRouter()
router.register("tasks", TaskViewSet)

urlpatterns = router.urls
