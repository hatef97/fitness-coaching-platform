from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from apps.accounts.validation import canonical_phone


class StrictSerializer(serializers.Serializer):
    def to_internal_value(self, data):
        if isinstance(data, dict) and set(data) - set(self.fields):
            raise serializers.ValidationError({"non_field_errors": ["فیلد نامعتبر در درخواست وجود دارد."]})
        return super().to_internal_value(data)


class LoginRequestSerializer(StrictSerializer):
    phone = serializers.CharField(max_length=32, trim_whitespace=False)

    def validate_phone(self, value):
        try:
            return canonical_phone(value)
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages[0]) from None


class RegistrationRequestSerializer(LoginRequestSerializer):
    role = serializers.ChoiceField(choices=["ATHLETE", "COACH"], error_messages={"invalid_choice": "نقش باید ورزشکار یا مربی باشد."})


class RequestAcceptedSerializer(serializers.Serializer):
    message = serializers.CharField()
    challenge_id = serializers.UUIDField()
    expires_in = serializers.IntegerField()
    demo_otp = serializers.CharField(allow_null=True)
    demo_mode = serializers.BooleanField()
    resend_after = serializers.IntegerField(min_value=10, max_value=120)


class ErrorSerializer(serializers.Serializer):
    code = serializers.CharField()
    message = serializers.CharField()
    field_errors = serializers.JSONField(required=False)
    request_id = serializers.UUIDField()
    retry_after_seconds = serializers.IntegerField(min_value=1, required=False)
    retry_at = serializers.DateTimeField(required=False)
    server_time = serializers.DateTimeField(required=False)
    limit_reason = serializers.ChoiceField(choices=["RESEND_COOLDOWN", "REQUEST_QUOTA"], required=False)


class CsrfBootstrapSerializer(serializers.Serializer):
    csrfToken = serializers.CharField()


class RegistrationVerifySerializer(StrictSerializer):
    challenge_id = serializers.UUIDField()
    code = serializers.CharField(trim_whitespace=False, max_length=8, min_length=8)

    def validate_code(self, value):
        normalized = value.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
        if len(normalized) != 8 or not normalized.isascii() or not normalized.isdecimal():
            raise serializers.ValidationError("کد باید هشت رقم باشد.")
        return normalized


class BasicProfileSerializer(serializers.Serializer):
    display_name = serializers.CharField(allow_blank=True)


class OwnAccountSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    email = serializers.EmailField(allow_null=True)
    phone = serializers.CharField(allow_null=True)
    identity_kind = serializers.ChoiceField(choices=["EMAIL", "PHONE_DEMO"])
    verification_method = serializers.ChoiceField(choices=["LEGACY_EMAIL", "DEMO_OTP"])
    phone_verified = serializers.BooleanField()
    role = serializers.ChoiceField(choices=["ATHLETE", "COACH"])
    profile = BasicProfileSerializer()
    email_verified = serializers.BooleanField()
    profile_complete = serializers.BooleanField()
    coach_verification_status = serializers.ChoiceField(choices=["UNVERIFIED", "VERIFIED"], required=False)


class AccessSerializer(serializers.Serializer):
    access_token = serializers.CharField()
    token_type = serializers.ChoiceField(choices=["Bearer"])
    expires_in = serializers.IntegerField()


class RegistrationVerifiedSerializer(AccessSerializer):
    account = OwnAccountSerializer()
