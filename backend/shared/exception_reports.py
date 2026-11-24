"""Preserve Django's report filtering and explicitly protect public credentials."""
from django.conf import settings
from django.views.debug import SafeExceptionReporterFilter


class PublicCredentialReporterFilter(SafeExceptionReporterFilter):
    def get_safe_cookies(self, request):
        cookies = super().get_safe_cookies(request)
        # Cover both environments even when a stale cookie has the other name.
        for name in {"fcp_refresh", "__Secure-fcp_refresh", settings.PUBLIC_REFRESH_COOKIE_NAME}:
            if name in cookies:
                cookies[name] = self.cleansed_substitute
        return cookies
