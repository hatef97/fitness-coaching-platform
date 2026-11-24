from django.apps import AppConfig


class PublicAuthConfig(AppConfig):
    name = "apps.public_auth"

    def ready(self):
        from . import schema  # Register the actual public Bearer OpenAPI scheme.
