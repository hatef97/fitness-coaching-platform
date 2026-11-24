"""Explicit operator-only configuration; never selected by a web process."""
import os

if os.environ.get("FCP_ENVIRONMENT") == "production":
    from .production import *
else:
    from .local import *

FCP_OPERATIONS_ENABLED = True
