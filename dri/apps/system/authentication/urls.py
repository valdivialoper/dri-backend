from django.urls import path

from .views import (
    TokenObtainPairWithUserView,
    CustomTokenRefreshView,
    CustomTokenBlacklistView,
    CustomLogoutView
)

# fmt: off

urlpatterns = [
    path("token", TokenObtainPairWithUserView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", CustomTokenRefreshView.as_view(), name="token_refresh"),
    path("logout", CustomLogoutView.as_view({
    'post': 'logout',  # POST llama al método logout
}), name="logout"),
    # path("token/blacklist/", CustomTokenBlacklistView.as_view(), name="token_blacklist"),
]

# fmt: on
