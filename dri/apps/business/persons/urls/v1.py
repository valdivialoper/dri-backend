from django.urls import path

from rest_framework.routers import DefaultRouter

from apps.business.persons.views.person import PersonViewSet

router = DefaultRouter(trailing_slash=True)

router.register("persons", PersonViewSet)

urlpatterns = router.urls
