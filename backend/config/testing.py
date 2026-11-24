from django.core.exceptions import ImproperlyConfigured
from django.test.runner import DiscoverRunner

from .database_safety import verify_test_cluster


class IsolatedDiscoverRunner(DiscoverRunner):
    def setup_databases(self, **kwargs):
        if self.keepdb or self.parallel > 1:
            raise ImproperlyConfigured("Use fresh single-process isolated PostgreSQL test databases.")
        verify_test_cluster()
        return super().setup_databases(**kwargs)
