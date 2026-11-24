import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")
if os.environ["DJANGO_SETTINGS_MODULE"] in {"config.settings.assets", "config.settings.test", "config.settings.test_database", "config.settings.migration"}:
    raise RuntimeError("Asset/test/migration settings cannot serve the HTTP application.")
application = get_asgi_application()
