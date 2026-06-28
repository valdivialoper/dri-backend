import os

import corsheaders.defaults

from .base_develop import *

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")

DEBUG = False

# ALLOWED_HOSTS = os.getenv("DJANGO_ALLOWED_HOSTS").split(",")
ALLOWED_HOSTS = ["*"]

CSRF_COOKIE_SECURE = True
# CSRF_TRUSTED_ORIGINS = os.getenv("CSRF_TRUSTED_ORIGINS").split(",")

CORS_ALLOW_ALL_ORIGINS = True

STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

MEDIA_ROOT = os.path.join(BASE_DIR, "mediafiles")

# ✅ REST FRAMEWORK CONFIGURATION CORREGIDA
REST_FRAMEWORK = {
    **REST_FRAMEWORK,

}

# ✅ ✅ ✅ CONFIGURACIÓN COMPLETA DE SPECTACULAR
SPECTACULAR_SETTINGS = {
    "TITLE": "DRI CITMA API",
    "DESCRIPTION": "Restful API for DRI CITMA",
    "VERSION": "0.3.0",
    "SERVE_INCLUDE_SCHEMA": True,
    "SWAGGER_UI_DIST": "SIDECAR",
    "SWAGGER_UI_FAVICON_HREF": "SIDECAR",
    "REDOC_DIST": "SIDECAR",
    "SWAGGER_UI_SETTINGS": {
        "deepLinking": True,
        "persistAuthorization": True,
        "displayOperationId": False,
        "docExpansion": "none",
        "filter": True,
        "displayRequestDuration": True,
        # "url": "/api/v1/schema/",
    },
    "COMPONENT_SPLIT_REQUEST": True,
    "ENUM_NAME_OVERRIDES": {},
    # ✅ CONFIGURACIONES CLAVE QUE FALTAN:
    "SERVE_PUBLIC": True,
    "SERVE_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    # ✅ Configuración de autenticación
    "APPEND_COMPONENTS": {
        "securitySchemes": {
            "Bearer": {
                "type": "http",
                "scheme": "bearer",
            }
        }
    },
    "SECURITY": [{"Bearer": []}],
    # ✅ Incluir formatos
    # "SCHEMA_PATH_PREFIX_INSERT": "",
}
# servicios
SERVICES = {
    "PERSON": "apps.business.persons.services.person.PersonService",
    "USER": "apps.business.account.services.user.UserService",
    "ENTITY": "apps.business.entity.services.entity.EntityService",
    "PROVINCE": "apps.business.entity.services.province.ProvinceService",
    "MUNICIPALITY": "apps.business.entity.services.province.MunicipalityService",
    "PROJECT": "apps.business.spp.services.project.ProjectService",
    "PROGRAM": "apps.business.spp.services.program.ProgramService",
    "STORAGE": "apps.system.storage.services.storage.StorageService",
    "PDF_GENERATOR": "apps.business.reports.services.generator.PdfGeneratorService",
}
# Logging settings
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {message}",
            "style": "{",
        },
        "simple": {
            "format": "{levelname} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "level": "DEBUG",
            "class": "logging.StreamHandler",
            "formatter": "simple",
        },
        "mail_admins": {
            "level": "ERROR",
            "class": "django.utils.log.AdminEmailHandler",
        },
        "file": {
            "level": "DEBUG",
            "class": "logging.FileHandler",
            "filename": os.path.join(BASE_DIR, "debug.log"),
            "formatter": "verbose",
        },
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "propagate": True,
        },
        "django.request": {
            "handlers": ["mail_admins"],
            "level": "ERROR",
            "propagate": False,
        },
        "innovation_ecosystem": {
            "handlers": ["console", "file"],
            "level": "DEBUG",
            "propagate": False,
        },
        "persons": {
            "handlers": ["console", "file"],
            "level": "ERROR",
            "propagate": False,
        },
        "account": {
            "handlers": ["console", "file"],
            "level": "ERROR",
            "propagate": False,
        },
    },
}

SESSION_COOKIE_SECURE = False
SECURE_REFERRER_POLICY = "origin"
SECURE_HSTS_PRELOAD = (
    True  # Without this, your site cannot be submitted to the browser preload list.
)
# cookies
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_AGE = 600  # 10 minutes only
