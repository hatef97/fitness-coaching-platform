"""Spawn target: import-safe before Django setup, never used by application code."""
import io


def run_private_worker(port, ready):
    import django
    django.setup()
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connections
    from config.database_safety import verify_test_cluster
    verify_test_cluster()
    connection = connections["default"]
    connection.settings_dict["NAME"] = "test_fcp_identity"
    settings.EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    settings.EMAIL_HOST = "127.0.0.1"
    settings.EMAIL_PORT = port
    try:
        ready.set()
        call_command("deliver_auth_mail", once=True, stdout=io.StringIO())
    finally:
        connections.close_all()
