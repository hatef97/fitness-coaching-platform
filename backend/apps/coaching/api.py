from uuid import UUID
import unicodedata

from django.db import DatabaseError
from django.db.models import Q
from django.core import signing
from django.utils.dateparse import parse_datetime
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework import serializers
from rest_framework.parsers import JSONParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiParameter

from apps.engagements.commands import CommandError, database_now
from apps.public_auth.authentication import PublicJWTAuthentication, PublicAuthError
from apps.public_auth.serializers import StrictSerializer, ErrorSerializer
from shared.api import error_body
from .services import (owned_offering, profile_projection, public_offerings, update_professional_profile,
    owned_packages, package_projection, save_package, toman_to_irr, require_coach, capacity_projection, update_capacity)

MUTATION_HEADERS = [OpenApiParameter("X-CSRFToken", str, OpenApiParameter.HEADER, required=True),
    OpenApiParameter("Idempotency-Key", UUID, OpenApiParameter.HEADER, required=True)]
REVISION_HEADER = OpenApiParameter("If-Match", str, OpenApiParameter.HEADER, required=True)


class PublicTextField(serializers.CharField):
    def to_internal_value(self, data):
        if not isinstance(data, str):
            raise serializers.ValidationError("متن معتبر وارد کنید.")
        value = super().to_internal_value(data)
        if any((unicodedata.category(char) in {"Cc", "Cs"} and char not in "\n\t") or
                unicodedata.bidirectional(char) in {"LRE", "RLE", "LRO", "RLO", "PDF", "LRI", "RLI", "FSI", "PDI"}
                for char in value):
            raise serializers.ValidationError("متن نباید شامل نویسه‌های کنترلی باشد.")
        return value


class ProfessionalUpdateSerializer(StrictSerializer):
    introduction = PublicTextField(max_length=2000, allow_blank=False, required=False)
    collaboration_conditions = PublicTextField(max_length=2000, allow_blank=False, required=False)
    specialties = serializers.ListField(child=serializers.ChoiceField(choices=["TRAINING", "NUTRITION"]), max_length=2, required=False)

    def validate(self, attrs):
        if not attrs or ("specialties" in attrs and len(set(attrs["specialties"])) != len(attrs["specialties"])):
            raise serializers.ValidationError("اطلاعات معتبر و تخصص‌های بدون تکرار را وارد کنید.")
        return attrs


def command_response(request, error):
    messages = {"STALE_REVISION": "اطلاعات تغییر کرده است. نسخهٔ تازه را دریافت کنید.",
        "PROFILE_INCOMPLETE": "ابتدا نام نمایشی حساب را تکمیل کنید.",
        "ROLE_FORBIDDEN": "این بخش برای حساب مربی است.",
        "INVALID_DURATION": "مدت دوره در بازهٔ زمانی قابل پشتیبانی نیست.",
        "CAPACITY_BELOW_OCCUPANCY": "ظرفیت نمی‌تواند از تعداد همکاری‌های رزروشده و فعال کمتر باشد.",
        "IDEMPOTENCY_KEY_REUSED": "شناسهٔ درخواست با اطلاعات دیگری استفاده شده است."}
    return Response(error_body(request, error.code, messages.get(error.code, "امکان انجام درخواست وجود ندارد.")), status=error.status)


class QualificationProvenanceSerializer(serializers.Serializer):
    kind = serializers.ChoiceField(choices=["DEMO_CONTROLLED"])
    label = serializers.CharField()


class CoachCardSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    display_name = serializers.CharField()
    specialties = serializers.ListField(child=serializers.ChoiceField(choices=["TRAINING", "NUTRITION"]))
    qualification_provenance = QualificationProvenanceSerializer(allow_null=True)
    available_service_types = serializers.ListField(child=serializers.CharField())


class PackagePublicSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    coach_id = serializers.UUIDField()
    service_type = serializers.ChoiceField(choices=["TRAINING", "NUTRITION"])
    title = serializers.CharField()
    description = serializers.CharField()
    duration_days = serializers.IntegerField()
    price_irr = serializers.CharField()
    price_toman = serializers.CharField()
    currency = serializers.ChoiceField(choices=["IRR"])
    revision_count = serializers.IntegerField()
    revision = serializers.IntegerField()
    is_available = serializers.BooleanField()


class PackageOwnedSerializer(PackagePublicSerializer):
    created_at = serializers.DateTimeField()
    updated_at = serializers.DateTimeField()


class CoachPublicSerializer(CoachCardSerializer):
    introduction = serializers.CharField(allow_blank=True)
    collaboration_conditions = serializers.CharField(allow_blank=True)
    offering_revision = serializers.IntegerField()
    packages = PackagePublicSerializer(many=True)


class CoachOwnedSerializer(CoachPublicSerializer):
    id = serializers.UUIDField(allow_null=True)
    revision = serializers.IntegerField()
    eligibility = serializers.ChoiceField(choices=["UNVERIFIED", "DEMO_ELIGIBLE", "REVOKED"])


class CoachPageSerializer(serializers.Serializer):
    items = CoachCardSerializer(many=True)
    next_cursor = serializers.CharField(allow_null=True)
    server_now = serializers.DateTimeField()


class CoachingAPIView(APIView):
    def handle_exception(self, exc):
        if isinstance(exc, CommandError):
            return command_response(self.request, exc)
        if isinstance(exc, DatabaseError):
            exc = PublicAuthError("SERVICE_UNAVAILABLE", 503)
        return super().handle_exception(exc)


class OwnedCoachingAPIView(CoachingAPIView):
    authentication_classes = [PublicJWTAuthentication]
    parser_classes = [JSONParser]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        require_coach(request.user)


def projected_page(queryset, request, *, salt, project, allowed=()):
    if set(request.query_params) - {"cursor", "limit", *allowed}:
        raise serializers.ValidationError("پارامتر جست‌وجو معتبر نیست.")
    try:
        limit = int(request.query_params.get("limit", 20))
        cursor = signing.loads(request.query_params["cursor"], salt=salt) if request.query_params.get("cursor") else None
        cursor_time = parse_datetime(cursor["created_at"]) if cursor else None
        cursor_id = UUID(cursor["id"]) if cursor else None
        if cursor is not None and (cursor_time is None or cursor_time.utcoffset() is None):
            raise ValueError
    except (ValueError, TypeError, KeyError, signing.BadSignature):
        raise serializers.ValidationError("صفحه‌بندی معتبر نیست.") from None
    if not 1 <= limit <= 50:
        raise serializers.ValidationError("اندازهٔ صفحه باید بین ۱ و ۵۰ باشد.")
    queryset = queryset.order_by("created_at", "pk")
    if cursor:
        queryset = queryset.filter(Q(created_at__gt=cursor_time) | Q(created_at=cursor_time, pk__gt=cursor_id))
    rows = list(queryset[:limit + 1])
    last = rows[limit - 1] if len(rows) > limit else None
    return {"items": [project(row) for row in rows[:limit]],
        "next_cursor": signing.dumps({"created_at": last.created_at.isoformat(), "id": str(last.pk)}, salt=salt) if last else None,
        "server_now": database_now()}


class CoachListView(CoachingAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(responses={200: CoachPageSerializer, 400: ErrorSerializer, 503: ErrorSerializer}, parameters=[
        OpenApiParameter("cursor", str), OpenApiParameter("limit", int),
        OpenApiParameter("service_type", str, enum=["TRAINING", "NUTRITION"])])
    def get(self, request):
        service_type = request.query_params.get("service_type")
        if service_type not in (None, "TRAINING", "NUTRITION"):
            raise serializers.ValidationError("نوع خدمت معتبر نیست.")
        queryset = public_offerings()
        if service_type:
            queryset = queryset.filter(packages__is_available=True, packages__service_type=service_type).distinct()
        card_fields = {"id", "display_name", "specialties", "qualification_provenance", "available_service_types"}
        def card(row):
            return {key: value for key, value in profile_projection(row).items() if key in card_fields}
        return Response(projected_page(queryset, request, salt="phase2.coaches", project=card, allowed={"service_type"}))


class CoachDetailView(CoachingAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(responses={200: CoachPublicSerializer, 404: ErrorSerializer, 503: ErrorSerializer})
    def get(self, request, coach_id):
        offering = public_offerings().filter(pk=coach_id).first()
        if offering is None:
            return command_response(request, CommandError("NOT_FOUND", 404))
        return Response(profile_projection(offering))


@method_decorator(csrf_protect, name="dispatch")
class OwnProfessionalProfileView(OwnedCoachingAPIView):

    @extend_schema(responses={200: CoachOwnedSerializer, 401: ErrorSerializer, 403: ErrorSerializer, 503: ErrorSerializer})
    def get(self, request):
        result = profile_projection(owned_offering(request.user), user=request.user, owned=True)
        return Response(result, headers={"ETag": f'"{result["revision"]}"'})

    @extend_schema(request=ProfessionalUpdateSerializer,
        responses={200: CoachOwnedSerializer, 400: ErrorSerializer, 401: ErrorSerializer,
            403: ErrorSerializer, 409: ErrorSerializer, 428: ErrorSerializer, 503: ErrorSerializer},
        parameters=[*MUTATION_HEADERS, REVISION_HEADER])
    def patch(self, request):
        serializer = ProfessionalUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request_key, expected_revision = mutation_headers(request, updating=True)
        result = update_professional_profile(user=request.user, session_id=request.auth.pk,
            request_key=request_key, expected_revision=expected_revision, changes=serializer.validated_data)
        return Response(result, headers={"ETag": f'"{result["revision"]}"'})


class WholeNumberField(serializers.IntegerField):
    def to_internal_value(self, data):
        if type(data) is not int:
            raise serializers.ValidationError("عدد صحیح وارد کنید.")
        return super().to_internal_value(data)


class TomanField(serializers.CharField):
    def to_internal_value(self, data):
        if not isinstance(data, str):
            raise serializers.ValidationError("مبلغ تومان باید به‌صورت رشتهٔ عدد صحیح ارسال شود.")
        value = super().to_internal_value(data)
        try:
            return str(toman_to_irr(value) // 10)
        except ValueError:
            raise serializers.ValidationError("مبلغ صحیح و مثبت تومان در محدودهٔ مجاز وارد کنید.") from None


class StrictBooleanField(serializers.BooleanField):
    def to_internal_value(self, data):
        if type(data) is not bool:
            raise serializers.ValidationError("مقدار باید درست یا نادرست باشد.")
        return data


class PackageMutationSerializer(StrictSerializer):
    title = PublicTextField(max_length=160)
    description = PublicTextField(max_length=2000)
    service_type = serializers.ChoiceField(choices=["TRAINING", "NUTRITION"])
    duration_days = WholeNumberField(min_value=1, max_value=2147483647)
    price_toman = TomanField(max_length=18)
    revision_count = WholeNumberField(min_value=0, max_value=2147483647, default=0)
    is_available = StrictBooleanField(default=False)

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError("حداقل یک تغییر معتبر وارد کنید.")
        return attrs


class PackagePageSerializer(CoachPageSerializer):
    items = PackagePublicSerializer(many=True)


class OwnedPackagePageSerializer(CoachPageSerializer):
    items = PackageOwnedSerializer(many=True)


def package_filters(queryset, request, *, owned=False):
    kind = request.query_params.get("type")
    if kind not in (None, "TRAINING", "NUTRITION"):
        raise serializers.ValidationError("نوع خدمت معتبر نیست.")
    if kind:
        queryset = queryset.filter(service_type=kind)
    if owned and "availability" in request.query_params:
        availability = request.query_params["availability"]
        if availability not in {"true", "false"}:
            raise serializers.ValidationError("وضعیت موجودبودن بسته معتبر نیست.")
        queryset = queryset.filter(is_available=availability == "true")
    return queryset


def mutation_headers(request, *, updating=False):
    if updating and not request.headers.get("If-Match"):
        raise CommandError("REVISION_REQUIRED", 428)
    try:
        key = UUID(request.headers.get("Idempotency-Key", ""))
        revision = request.headers["If-Match"].strip('"') if updating else None
        if updating and (not revision.isascii() or not revision.isdecimal()):
            raise ValueError
        return key, int(revision) if updating else None
    except ValueError:
        raise serializers.ValidationError("نسخه و شناسهٔ درخواست معتبر الزامی است.") from None


class PublicPackageListView(CoachingAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(responses={200: PackagePageSerializer, 404: ErrorSerializer, 503: ErrorSerializer})
    def get(self, request, coach_id):
        offering = public_offerings().filter(pk=coach_id).first()
        if offering is None:
            raise CommandError("NOT_FOUND", 404)
        queryset = package_filters(offering.packages.filter(is_available=True), request)
        return Response(projected_page(queryset, request, salt=f"phase2.public-packages.{coach_id}",
            project=package_projection, allowed={"type"}))


@method_decorator(csrf_protect, name="dispatch")
class OwnedPackageListView(OwnedCoachingAPIView):
    @extend_schema(responses={200: OwnedPackagePageSerializer, 401: ErrorSerializer, 403: ErrorSerializer})
    def get(self, request):
        queryset = package_filters(owned_packages(request.user), request, owned=True)
        return Response(projected_page(queryset, request, salt=f"phase2.owned-packages.{request.user.pk}",
            project=lambda row: package_projection(row, owned=True), allowed={"type", "availability"}))

    @extend_schema(request=PackageMutationSerializer, responses={201: PackageOwnedSerializer,
        400: ErrorSerializer, 401: ErrorSerializer, 403: ErrorSerializer, 409: ErrorSerializer, 503: ErrorSerializer},
        parameters=MUTATION_HEADERS)
    def post(self, request):
        serializer = PackageMutationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        key, _ = mutation_headers(request)
        result, status = save_package(user=request.user, session_id=request.auth.pk, request_key=key,
            changes=serializer.validated_data)
        return Response(result, status=status, headers={"ETag": f'"{result["revision"]}"'})


@method_decorator(csrf_protect, name="dispatch")
class OwnedPackageDetailView(OwnedCoachingAPIView):
    @extend_schema(responses={200: PackageOwnedSerializer, 404: ErrorSerializer})
    def get(self, request, package_id):
        package = owned_packages(request.user).filter(pk=package_id).first()
        if package is None:
            raise CommandError("NOT_FOUND", 404)
        result = package_projection(package, owned=True)
        return Response(result, headers={"ETag": f'"{result["revision"]}"'})

    @extend_schema(request=PackageMutationSerializer, responses={200: PackageOwnedSerializer,
        400: ErrorSerializer, 401: ErrorSerializer, 403: ErrorSerializer, 404: ErrorSerializer,
        409: ErrorSerializer, 428: ErrorSerializer, 503: ErrorSerializer}, parameters=[*MUTATION_HEADERS, REVISION_HEADER])
    def patch(self, request, package_id):
        serializer = PackageMutationSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        key, revision = mutation_headers(request, updating=True)
        result, status = save_package(user=request.user, session_id=request.auth.pk, request_key=key,
            package_id=package_id, expected_revision=revision, changes=serializer.validated_data)
        return Response(result, status=status, headers={"ETag": f'"{result["revision"]}"'})


class CapacityMutationSerializer(StrictSerializer):
    limit = WholeNumberField(min_value=0, max_value=2147483647)


class CapacitySerializer(serializers.Serializer):
    limit = serializers.IntegerField()
    occupied = serializers.IntegerField()
    effective_available = serializers.IntegerField()
    revision = serializers.IntegerField()
    server_now = serializers.DateTimeField()


@method_decorator(csrf_protect, name="dispatch")
class OwnCapacityView(OwnedCoachingAPIView):
    @extend_schema(responses={200: CapacitySerializer, 401: ErrorSerializer, 403: ErrorSerializer})
    def get(self, request):
        result = capacity_projection(request.user)
        return Response(result, headers={"ETag": f'"{result["revision"]}"'})

    @extend_schema(request=CapacityMutationSerializer, responses={200: CapacitySerializer,
        400: ErrorSerializer, 401: ErrorSerializer, 403: ErrorSerializer, 409: ErrorSerializer,
        428: ErrorSerializer, 503: ErrorSerializer}, parameters=[*MUTATION_HEADERS, REVISION_HEADER])
    def patch(self, request):
        serializer = CapacityMutationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        key, revision = mutation_headers(request, updating=True)
        result = update_capacity(user=request.user, session_id=request.auth.pk, request_key=key,
            expected_revision=revision, limit=serializer.validated_data["limit"])
        return Response(result, headers={"ETag": f'"{result["revision"]}"'})

