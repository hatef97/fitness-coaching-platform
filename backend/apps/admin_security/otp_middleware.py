import uuid

from django_otp.middleware import OTPMiddleware

from .models import AdminTOTPDevice


class AdministratorOTPMiddleware(OTPMiddleware):
    # django-otp's base loader casts device IDs to int. This approved custom
    # UUID Device needs a narrow loader while retaining the library's binding,
    # confirmation and session integration.
    @staticmethod
    def device_uuid(persistent_id):
        try:
            label, identifier = persistent_id.rsplit("/", 1)
            if label == AdminTOTPDevice.model_label():
                return uuid.UUID(identifier)
        except (ValueError, TypeError, AttributeError):
            pass
        return None

    def _device_from_persistent_id(self, persistent_id):
        identifier = self.device_uuid(persistent_id)
        return AdminTOTPDevice.objects.filter(pk=identifier).first() if identifier else None

    async def _adevice_from_persistent_id(self, persistent_id):
        identifier = self.device_uuid(persistent_id)
        return await AdminTOTPDevice.objects.filter(pk=identifier).afirst() if identifier else None
