from rest_framework.routers import DefaultRouter

from apps.business.account.views import UserViewSet
from apps.business.account.views.password_reset import (
    CustomResetPasswordValidateTokenViewSet,
    CustomResetPasswordRequestTokenViewSet,
    CustomResetPasswordConfirmViewSet,
)

r = DefaultRouter()

# fmt: off
r.register("users", UserViewSet)
r.register("password-reset",CustomResetPasswordRequestTokenViewSet,"password_reset_request_token")
r.register("password-reset/validate-token",CustomResetPasswordValidateTokenViewSet,"password_reset_validate_token")
r.register("password-reset/confirm-token",CustomResetPasswordConfirmViewSet,"password_reset_confirm_token")

urlpatterns = r.urls

# fmt: off
