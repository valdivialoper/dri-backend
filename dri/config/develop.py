"""
This is the settings file that you use when you're working on the project locally.
Local development-specific include DEBUG mode, log level, and activation of developer tools like django-debug-toolsbar
"""

import corsheaders.defaults

from .base_develop import *

# # Read dot env file for development builds
DEBUG = True
print(f"DEBUG value: {DEBUG}")


# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "django-insecure-jq3hf0go!7fw48=%^s+#e@5&*(uufd67w+*_z_7@th6d#&u&c9"

ALLOWED_HOSTS = ["*"]

CORS_ALLOW_ALL_ORIGINS = True

# media files
STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")
MEDIA_ROOT = os.path.join(BASE_DIR, "mediafiles")

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(days=1),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "ALGORITHM": "HS256",
    "TOKEN_OBTAIN_SERIALIZER": "shared.security.authentication.serializers.authentication.AuthenticationSerializer",
}
