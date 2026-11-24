"""Explicit MFA-gated Administration web profile; no operator authorization store."""
import os

if os.environ.get("FCP_ENVIRONMENT") == "production":
    from .production import *
else:
    from .local import *

FCP_ADMIN_LOGIN_ENABLED = True
