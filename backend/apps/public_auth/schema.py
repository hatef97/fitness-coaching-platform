from drf_spectacular.extensions import OpenApiAuthenticationExtension


class PublicBearerScheme(OpenApiAuthenticationExtension):
    target_class = "apps.public_auth.authentication.PublicJWTAuthentication"
    name = "PublicBearer"

    def get_security_definition(self, auto_schema):
        return {"type": "http", "scheme": "bearer", "bearerFormat": "JWT",
                "description": "Five-minute public access JWT; PostgreSQL session and current public subject are validated on every protected request. Admin cookies do not authorize this API."}
