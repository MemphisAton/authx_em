from django.urls import path
from .views import RegisterView, LoginView, RefreshView, LogoutView, MeView, DeactivateView, PingView

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/refresh/", RefreshView.as_view(), name="auth-refresh"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("users/me/", MeView.as_view(), name="users-me"),
    path("users/me/deactivate/", DeactivateView.as_view(), name="users-deactivate"),
    path("ping/", PingView.as_view(), name="ping"),
]
