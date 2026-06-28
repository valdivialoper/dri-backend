from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularSwaggerView,
    SpectacularAPIView,
)

# Disabled formater for better inline routes visualization
# fmt: off


swagger = [
    # Swagger drf-spectacular
    path("", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
]


api = {
    "v1": [
        path("v1/", include(swagger)),
        # Business App Routes
        path("v1/", include("apps.business.entity.urls.v1"), name="entity"),
        path("v1/", include("apps.business.missions.urls.v1"), name="missions"),
        path("v1/", include("apps.business.persons.urls.v1"), name="person"),
        path("v1/", include("apps.business.account.urls"), name="auth"),
        path("v1/", include("apps.business.passports.urls.v1"), name="passports"),
        
        # System App Routes
        path("v1/", include("apps.system.authentication.urls"), name="authentication"),
    ]
}

urlpatterns = [
    # Admin
    path("admin/", admin.site.urls),
    # Healthcheck
    path(r"healthcheck/", include("health_check.urls")),
] + [path("api/", include((api[k], k))) for k in api]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += [path("", include(swagger))]

# fmt: on
