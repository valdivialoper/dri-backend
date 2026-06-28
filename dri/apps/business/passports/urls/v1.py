from django.urls import path

from rest_framework.routers import DefaultRouter

from apps.business.passports.views.passport import PassportViewSet, PassportTypeViewSet
from apps.business.passports.views.passport_request import PassportRequestViewSet
from apps.business.passports.views.visa_request import VisaRequestViewSet
from apps.business.passports.views.visa import VisaViewSet

router = DefaultRouter(trailing_slash=True)

router.register("passports", PassportViewSet)
router.register("passport_types", PassportTypeViewSet)
router.register("passport_requests", PassportRequestViewSet)
router.register("visa_requests", VisaRequestViewSet)
router.register("visas", VisaViewSet)

urlpatterns = router.urls
