"""Existing Admin enabled only for the named isolated synthetic browser target."""
import os

from django.core.exceptions import ImproperlyConfigured

from .local import *

if (os.environ.get('FCP_ENVIRONMENT')!='test' or os.environ.get('FCP_PHASE2_PROFILE')!='phase2-test' or
        os.environ.get('FCP_DATA_ENVIRONMENT_ID')!='fcp-p2-test' or
        DATABASES['default']['NAME']!='fcp_phase2_test' or DATABASES['default']['HOST']!='postgres_test' or
        DATABASES['default']['USER']!='fcp_app' or PHONE_DEMO.enabled):
    raise ImproperlyConfigured('The isolated Phase2 browser identity is required.')

# Password/TOTP/current-session/permission gates remain the existing ones.
# No other local, demonstration or production settings enable Admin here.
FCP_ADMIN_LOGIN_ENABLED=True
