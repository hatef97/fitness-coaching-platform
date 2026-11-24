"""Owned basic-profile mutation; session authority is rechecked under lock."""
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import DatabaseError
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import serializers
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.public_auth.authentication import PublicJWTAuthentication, PublicAuthError
from apps.public_auth.sessions import update_owned_profile
from apps.public_auth.serializers import StrictSerializer, OwnAccountSerializer, ErrorSerializer
from .validation import canonical_display_name


class DisplayNameField(serializers.CharField):
    def to_internal_value(self, data):
        try:
            return canonical_display_name(data)
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages[0]) from None


class ProfileUpdateSerializer(StrictSerializer):
    display_name = DisplayNameField(trim_whitespace=False)


@method_decorator(csrf_protect, name="dispatch")
class OwnProfileView(APIView):
    authentication_classes = [PublicJWTAuthentication]
    parser_classes = [JSONParser]

    @extend_schema(request=ProfileUpdateSerializer,
        responses={200: OwnAccountSerializer, 400: ErrorSerializer, 401: ErrorSerializer,
                   403: ErrorSerializer, 503: ErrorSerializer},
        parameters=[OpenApiParameter("X-CSRFToken", str, OpenApiParameter.HEADER, required=True)],
        description="Update only the authenticated owner's display name. Trim outer whitespace; 2-80 Unicode code points; at least one L/Nd character. Preserve internal spaces/ZWNJ; reject controls, surrogates, line breaks and Bidi_Control. Lock/revalidate session before account; unknown/read-only fields fail without mutation.")
    def patch(self, request):
        serializer = ProfileUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            result = update_owned_profile(request.auth.pk, request.user.pk, serializer.validated_data["display_name"])
            if result is None:
                raise PublicAuthError()
            return Response(result)
        except DatabaseError:
            raise PublicAuthError("SERVICE_UNAVAILABLE", 503) from None
