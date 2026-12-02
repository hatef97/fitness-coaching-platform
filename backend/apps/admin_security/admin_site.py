from django_otp.admin import OTPAdminSite
from django.urls import path
from drf_spectacular.views import SpectacularJSONAPIView, SpectacularSwaggerView

from .gate import verified_session_valid
from .read_only import ReadOnlyAccountAdmin
from apps.accounts.models import User


class SecureAdminSite(OTPAdminSite):
    site_header = "مدیریت سامانهٔ مربیگری"

    def has_permission(self, request):
        return (super().has_permission(request) and verified_session_valid(request)
                and request.user.has_perm("accounts.view_user"))

    def get_urls(self):
        # No default password-change view: controlled audited recovery only.
        documentation = [
            path("api-schema/", self.admin_view(SpectacularJSONAPIView.as_view(
                urlconf="config.urls", authentication_classes=[], permission_classes=[])), name="api-schema"),
            path("api-docs/", self.admin_view(SpectacularSwaggerView.as_view(
                url_name="admin:api-schema", authentication_classes=[], permission_classes=[])), name="api-docs"),
        ]
        return documentation + [pattern for pattern in super().get_urls()
                if getattr(pattern, "name", None) not in {"password_change", "password_change_done"}]

    def login(self, request, extra_context=None):
        from .views import administrator_login
        return administrator_login(request)

    def logout(self, request, extra_context=None):
        from .views import administrator_logout
        return administrator_logout(request)


secure_admin_site = SecureAdminSite(name="admin")
secure_admin_site.register(User, ReadOnlyAccountAdmin)

from .phase2_admin import register_phase2_admin
register_phase2_admin(secure_admin_site)
