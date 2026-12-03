"""Only a new named synthetic restore instance; never the source/demo database."""
import re
from django.core.exceptions import ImproperlyConfigured
from .local import *

_target=os.environ.get('FCP_RESTORE_TARGET_ID','')
_suffix=_target.removeprefix('fcp-p2-restore-')
if (not re.fullmatch(r'fcp-p2-restore-[a-f0-9]{32}',_target) or
        os.environ.get('FCP_ENVIRONMENT')!='test' or os.environ.get('FCP_PHASE2_PROFILE')!='phase2-restore' or
        os.environ.get('FCP_DATA_ENVIRONMENT_ID')!='fcp-p2-test' or PHONE_DEMO.enabled or
        DATABASES['default']['HOST']!='postgres_test' or DATABASES['default']['USER']!='fcp_app' or
        DATABASES['default']['NAME']!='fcp_p2_restore_'+_suffix or
        os.environ.get('FCP_RESTORE_DATABASE')!=DATABASES['default']['NAME'] or
        os.environ.get('FCP_STORAGE_BUCKET')!=_target or
        not re.fullmatch(r'[a-f0-9]{64}',os.environ.get('FCP_RESTORE_CHECKPOINT_DIGEST',''))):
    raise ImproperlyConfigured('A separate named synthetic restore target is required.')

FCP_ADMIN_LOGIN_ENABLED=True
