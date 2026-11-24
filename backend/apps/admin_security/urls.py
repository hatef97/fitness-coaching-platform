from django.urls import path

from .admin_site import secure_admin_site
from .views import administrator_login, administrator_logout, verify_second_factor, enroll_administrator

urlpatterns = [
    path("admin/login/", administrator_login, name="admin-login"),
    path("admin/logout/", administrator_logout, name="admin-logout"),
    path("admin/security/verify/", verify_second_factor, name="admin-verify"),
    path("admin/security/enroll/", enroll_administrator, name="admin-enroll"),
    path("admin/", secure_admin_site.urls),
]
