from django.urls import path, re_path
from apps.public_auth.api import csrf_bootstrap
from apps.admin_security.views import administration_unavailable
from apps.public_auth.api import RegistrationRequestView, LoginRequestView
from apps.public_auth.api import RegistrationVerifyView, OwnAccountView, DashboardView
from django.conf import settings
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("api/v1/auth/csrf/", csrf_bootstrap, name="csrf-bootstrap"),
    path("api/v1/auth/registration/request/", RegistrationRequestView.as_view(), name="registration-request"),
    path("api/v1/auth/login/request/", LoginRequestView.as_view(), name="login-request"),
    path("api/v1/auth/registration/verify/", RegistrationVerifyView.as_view(), name="registration-verify"),
    path("api/v1/me/", OwnAccountView.as_view(), name="own-account"),
    path("api/v1/dashboards/athlete/", DashboardView.as_view(role="ATHLETE"), name="athlete-dashboard"),
    path("api/v1/dashboards/coach/", DashboardView.as_view(role="COACH"), name="coach-dashboard"),
    re_path(r"^admin(?:/.*)?$", administration_unavailable, name="administration-unavailable"),
]

if settings.SETTINGS_MODULE != "config.settings.production":
    urlpatterns += [
        path("api/schema/", SpectacularAPIView.as_view(authentication_classes=[], permission_classes=[]), name="schema"),
        path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema", authentication_classes=[], permission_classes=[]), name="swagger-ui"),
    ]
