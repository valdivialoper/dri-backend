from rest_framework.routers import DefaultRouter


from apps.business.entity.views.country import CountryViewSet
from apps.business.entity.views.province import MunicipalityViewSet, ProvinceViewSet
from apps.business.entity.views.entity import EntityViewSet

r = DefaultRouter(trailing_slash=True)

r.register("entities", EntityViewSet,basename='entities'),

#----------NOMENCLADORES----------#
r.register("paises", CountryViewSet),
r.register("provinces", ProvinceViewSet)
r.register("municipalities", MunicipalityViewSet)

urlpatterns = r.urls
