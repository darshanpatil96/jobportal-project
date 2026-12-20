"""
Shared authentication routes — used by both candidates and employers.
Login, register, email verification, password reset.
"""

from django.urls import include, path
from django.views.generic import RedirectView

from core import views

urlpatterns = [
    # Redirect legacy /login/ to canonical /accounts/login/ before Django's auth URLs
    path("login/", RedirectView.as_view(url="/accounts/login/", permanent=True)),

    # Django built-in auth (password reset, etc.)
    path("", include("django.contrib.auth.urls")),

    # Custom auth views
    path("accounts/login/", views.login_user, name="login"),
    path("accounts/logout/", views.logout_user, name="logout"),
    path("accounts/register/", views.register_user, name="register"),
    path("accounts/notifications/", views.notifications_list, name="notifications"),
]
