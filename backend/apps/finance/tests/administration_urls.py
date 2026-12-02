"""Private combined test URLConf; no alternate runtime login route.

config.urls selects the Admin boundary once at process import. Test settings
overrides must not depend on which unrelated API test imported it first.
"""
from apps.admin_security.urls import urlpatterns as administration_patterns
from config.urls import urlpatterns as application_patterns

urlpatterns=[*administration_patterns,*application_patterns]
