import os
import re
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlparse
from dauto.database import database
# from djangorestframework_camel_case import util

# util.camelize_re = re.compile(r"[a-z0-9]_[a-z0-9]")
import corsheaders.defaults

BASE_DIR = Path(__file__).parent.parent.parent


DJANGO_APPS = [
    "apps.system.main",  # main app
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework.authtoken",
    "rest_framework_simplejwt.token_blacklist",
    "django_rest_passwordreset",
    "django_filters",
    "drf_spectacular",
    "drf_spectacular_sidecar",
    "django_extensions",
    "django_cleanup.apps.CleanupConfig",
    "corsheaders",
    "whitenoise.runserver_nostatic",
    "import_export",
    "health_check",
    "health_check.db",
    "health_check.contrib.psutil",
    "axes",
    "easyaudit",
    "guardian",
    "simple_history",
    "storages",
]

LOCAL_APPS = [
    # system apps
    #"apps.system.observability",
    #"apps.system.notifications",
    "apps.system.storage",
    "apps.system.authentication",
    # business apps
    "apps.business.account",
    "apps.business.persons",
    "apps.business.entity",
    "apps.business.missions",
    "apps.business.passports",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# Database
print(f"🔍 DEBUG DATABASE_URL: {os.getenv('DATABASE_URL')}")
DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL and DATABASE_URL != "default":
    # Transformar postgresql:// a postgres:// si es necesario
    if DATABASE_URL.startswith("postgresql://"):
        DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgres://", 1)
        print(f"🔧 DEBUG - Transformed DATABASE_URL: {DATABASE_URL}")

    # Usar dauto.database si reconoce el esquema
    try:
        DATABASES = {"default": database(DATABASE_URL)}
        print(f"✅ DEBUG - Using dauto.database() successfully")
    except KeyError as e:
        print(f"⚠️  DEBUG - dauto.database() failed with KeyError: {e}")
        print(f"⚠️  DEBUG - Falling back to manual configuration")

        # Configuración manual de PostgreSQL
        parsed = urlparse(DATABASE_URL)
        DATABASES = {
            "default": {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": parsed.path[1:],  # Eliminar el '/' inicial
                "USER": parsed.username or "postgres",
                "PASSWORD": parsed.password or "",
                "HOST": parsed.hostname or "localhost",
                "PORT": parsed.port or 5432,
            }
        }
ROOT_URLCONF = "config.urls"
STATIC_URL = "static/"
MEDIA_URL = "media/"

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django_session_timeout.middleware.SessionTimeoutMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # "djangorestframework_camel_case.middleware.CamelCaseMiddleWare",
    # "easyaudit.middleware.easyaudit.EasyAuditMiddleware",
    "axes.middleware.AxesMiddleware",
    "shared.middlewares.RedirectV1ToApiV1Middleware",
    "simple_history.middleware.HistoryRequestMiddleware",
]

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# Internationalization
LANGUAGE_CODE = "es-es"
TIME_ZONE = "America/Havana"
USE_TZ = True
USE_I18N = True
USE_L10N = False
DATE_FORMAT = "d, m, Y"

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": (
        "rest_framework.renderers.JSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ),
    "DEFAULT_PARSER_CLASSES": (
        "djangorestframework_camel_case.parser.CamelCaseFormParser",
        "djangorestframework_camel_case.parser.CamelCaseMultiPartParser",
        "djangorestframework_camel_case.parser.CamelCaseJSONParser",
    ),
    "DEFAULT_PAGINATION_CLASS": "shared.pagination.CustomPageNumberPagination",
    "PAGE_SIZE": 10,
    "DEFAULT_FILTER_BACKENDS": ("django_filters.rest_framework.DjangoFilterBackend",),
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_VERSIONING_CLASS": "shared.versioning.SharpVersioning",
    "NON_FIELD_ERRORS_KEY": "__general__",
    "EXCEPTION_HANDLER": "shared.exception_handler.custom_exception_handler",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "DRI CITMA API",
    "DESCRIPTION": "Restful API for DRI CITMA",
    "VERSION": "0.3.0",
    "SERVE_INCLUDE_SCHEMA": True,
    "SWAGGER_UI_DIST": "SIDECAR",
    "SWAGGER_UI_FAVICON_HREF": "SIDECAR",
    "REDOC_DIST": "SIDECAR",
    "SWAGGER_UI_SETTINGS": """{
        deepLinking: true,
        persistAuthorization: true,
        displayOperationId: false,
        docExpansion: "none",
        presets: [SwaggerUIBundle.presets.apis, SwaggerUIStandalonePreset],
        layout: "StandaloneLayout",
        tagsSorter: "alpha",
        operationsSorter: "alpha",
        filter: true,
        displayRequestDuration: true,
        urls: [
            {url: "api/v1/schema/", name: "v1"}
        ]
    }""",
    "COMPONENT_SPLIT_REQUEST": True,
    "ENUM_NAME_OVERRIDES": {
        # "InvitationStatus": "apps.business.account.models.invitation.Invitation.Status",
    },
}

AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",
    "django.contrib.auth.backends.ModelBackend",
    "guardian.backends.ObjectPermissionBackend",
]

AUTH_USER_MODEL = "account.User"
GUARDIAN_MONKEY_PATCH = False

TOKEN_EXP_TIME_SECONDS = 60 * 60 * 24 * 7

SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

# Permitir solicitudes desde cualquier origen
CORS_ALLOW_ALL_ORIGINS = True

SESSION_EXPIRE_SECONDS = 60 * 60  # 1 hour
SESSION_EXPIRE_AFTER_LAST_ACTIVITY = True
SESSION_EXPIRE_AFTER_LAST_ACTIVITY_GRACE_PERIOD = 60 * 20  # 20 min

AXES_ENABLE_ACCESS_FAILURE_LOG = True
AXES_COOLOFF_TIME = 0.75  # 45 min
AXES_FAILURE_LIMIT = 6
AXES_LOCKOUT_PARAMETERS = ["username"]

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=60),
    "REFRESH_TOKEN_LIFETIME": timedelta(minutes=45),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "ALGORITHM": "HS256",
    "TOKEN_OBTAIN_SERIALIZER": "shared.security.authentication.serializers.authentication.AuthenticationSerializer",
}
INVITATION_ACCESS_TOKEN_LIFETIME = timedelta(days=3)
INVITATION_REFRESH_TOKEN_LIFETIME = timedelta(days=3)

WEB_APP_BASE_URL = os.getenv("WEB_APP_BASE_URL")
WEB_APP_REGISTER_URL = os.getenv("WEB_APP_REGISTER_URL")
WEB_APP_PASSWORD_RESET_URL = os.getenv("WEB_APP_PASSWORD_RESET_URL")
WEB_APP_LOGIN_URL = os.getenv("WEB_APP_LOGIN_URL")
WEB_APP_PROJECT_SHEET_URL = WEB_APP_BASE_URL + os.getenv("WEB_APP_PROJECT_SHEET_URL")

EMAIL_HOST = os.getenv("EMAIL_HOST")
EMAIL_PORT = os.getenv("EMAIL_PORT")
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD")
EMAIL_USE_TLS = True
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
if os.environ.get("EMAIL_USE_SSL", False):
    EMAIL_USE_SSL = os.getenv("EMAIL_USE_SSL")


MINIO_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
MINIO_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT")
AWS_STORAGE_BUCKET_NAME = os.getenv("AWS_STORAGE_BUCKET_NAME")

PDF_GENERATOR_URL = os.getenv("PDF_GENERATOR_URL")

SERVICES = {
    "PERSON": "apps.business.persons.services.person.PersonService",
    "USER": "apps.business.account.services.user.UserService",
    "ENTITY": "apps.business.entity.services.entity.EntityService",
    "COUNTRY": "apps.business.entity.services.country.CountryService",
    "PROVINCE": "apps.business.entity.services.province.ProvinceService",
    "MUNICIPALITY": "apps.business.entity.services.province.MunicipalityService",
    "PROJECT": "apps.business.spp.services.project.ProjectService",
    "PROGRAM": "apps.business.spp.services.program.ProgramService",
    "STORAGE": "apps.system.storage.services.storage.StorageService",
    "PDF_GENERATOR": "apps.business.reports.services.generator.PdfGeneratorService",
}
