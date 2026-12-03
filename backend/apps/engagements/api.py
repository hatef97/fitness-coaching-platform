from django.db import DatabaseError
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import serializers
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.assessments.encryption import ContentEncryptionError
from apps.assessments.services import read_assessment,withdraw_initial_consent
from apps.coaching.api import projected_page, mutation_headers, MUTATION_HEADERS, WholeNumberField, StrictBooleanField
from apps.public_auth.authentication import PublicJWTAuthentication, PublicAuthError
from apps.public_auth.serializers import StrictSerializer, ErrorSerializer
from shared.api import error_body
from .commands import CommandError
from .services import require_athlete, associated_engagements, own_engagement, engagement_projection, submit_request, filter_effective_state
from .transitions import accept_request, close_by_party


class InitialConsentSerializer(StrictSerializer):
    confirmed=StrictBooleanField()
    notice_version=WholeNumberField()
    scope=serializers.ChoiceField(choices=['INITIAL'])


class RequestSubmissionSerializer(StrictSerializer):
    package_id=serializers.UUIDField()
    package_revision=WholeNumberField(min_value=0)
    offering_revision=WholeNumberField(min_value=0)
    initial_assessment=serializers.JSONField()
    consent=InitialConsentSerializer()


class OtherPartySerializer(serializers.Serializer):
    id=serializers.UUIDField()
    display_name=serializers.CharField()


class CommercialTermsSerializer(serializers.Serializer):
    package_id=serializers.UUIDField()
    package_revision=serializers.IntegerField()
    title=serializers.CharField()
    description=serializers.CharField()
    collaboration_conditions=serializers.CharField(allow_blank=True)
    duration_days=serializers.IntegerField()
    price_irr=serializers.CharField()
    price_toman=serializers.CharField()
    currency=serializers.ChoiceField(choices=['IRR'])
    revision_count=serializers.IntegerField()


class EngagementSummarySerializer(serializers.Serializer):
    id=serializers.UUIDField()
    other_party=OtherPartySerializer()
    service_type=serializers.ChoiceField(choices=['TRAINING','NUTRITION'])
    package_title=serializers.CharField()
    effective_state=serializers.CharField()
    closure_reason=serializers.CharField(allow_null=True)
    requested_at=serializers.DateTimeField()
    response_due_at=serializers.DateTimeField()
    payment_due_at=serializers.DateTimeField(allow_null=True)
    ends_at=serializers.DateTimeField(allow_null=True)
    server_now=serializers.DateTimeField()


class FinancialSummarySerializer(serializers.Serializer):
    invoice_id=serializers.UUIDField()
    invoice_amount_irr=serializers.CharField()
    currency=serializers.ChoiceField(choices=['IRR'])
    payment_status=serializers.ChoiceField(choices=['UNPAID','PENDING_VERIFICATION','CONFIRMED','FAILED'])
    held_irr=serializers.CharField()
    refund_due_irr=serializers.CharField()
    refunded_irr=serializers.CharField()
    refund_status=serializers.ChoiceField(choices=['NONE','PENDING','CONFIRMED'])
    confirmed_charge_count=serializers.IntegerField()
    server_now=serializers.DateTimeField()


class InvoiceSerializer(serializers.Serializer):
    id=serializers.UUIDField()
    engagement_id=serializers.UUIDField()
    amount_irr=serializers.CharField()
    amount_toman=serializers.CharField()
    currency=serializers.ChoiceField(choices=['IRR'])
    financial=FinancialSummarySerializer()


class PaymentAttemptReferenceSerializer(serializers.Serializer):
    id=serializers.UUIDField()
    state=serializers.ChoiceField(choices=['PENDING_VERIFICATION','FAILED','CANCELLED','CONFIRMED'])
    awaiting_mock_action=serializers.BooleanField()


class EngagementDetailSerializer(EngagementSummarySerializer):
    revision=serializers.IntegerField()
    accepted_at=serializers.DateTimeField(allow_null=True)
    activated_at=serializers.DateTimeField(allow_null=True)
    closed_at=serializers.DateTimeField(allow_null=True)
    available_actions=serializers.ListField(child=serializers.CharField())
    financial=FinancialSummarySerializer(allow_null=True)
    payment_attempt=PaymentAttemptReferenceSerializer(allow_null=True)
    commercial_terms=CommercialTermsSerializer()


class EngagementPageSerializer(serializers.Serializer):
    items=EngagementSummarySerializer(many=True)
    next_cursor=serializers.CharField(allow_null=True)
    server_now=serializers.DateTimeField()


class ConsentViewSerializer(serializers.Serializer):
    id=serializers.UUIDField()
    purpose=serializers.CharField()
    recipient_display_name=serializers.CharField()
    notice_version=serializers.IntegerField()
    granted_at=serializers.DateTimeField()
    access_until=serializers.DateTimeField(allow_null=True)
    revoked_at=serializers.DateTimeField(allow_null=True)


class SectionViewSerializer(serializers.Serializer):
    current_revision=serializers.CharField(required=False)
    id=serializers.UUIDField()
    kind=serializers.ChoiceField(choices=['INITIAL','SENSITIVE'])
    schema_version=serializers.IntegerField()
    shared_revision=serializers.IntegerField()
    payload=serializers.JSONField()
    consent=ConsentViewSerializer(allow_null=True)
    attachments=serializers.ListField(child=serializers.DictField())
    draft_payload=serializers.JSONField(allow_null=True,required=False)
    draft_revision=serializers.IntegerField(required=False)


class AssessmentViewSerializer(serializers.Serializer):
    sections=SectionViewSerializer(many=True)
    retention_due_at=serializers.DateTimeField(allow_null=True)
    server_now=serializers.DateTimeField()


class EngagementAPIView(APIView):
    authentication_classes=[PublicJWTAuthentication]
    parser_classes=[JSONParser]

    def handle_exception(self,exc):
        if isinstance(exc,CommandError):
            messages={'UNDERAGE_PARTICIPATION':'همکاری مربیگری فقط برای سن اعلامی ۱۸ سال یا بیشتر است. حساب قبلی شما باقی می‌ماند.',
                'INVALID_ASSESSMENT':'اطلاعات ارزیابی اولیه را کامل و معتبر وارد کنید.',
                'CONSENT_REQUIRED':'رضایت آگاهانهٔ اشتراک ارزیابی اولیه لازم است.',
                'INITIAL_ASSESSMENT_FIXED':'ارزیابی اولیه پیش از فعال‌شدن ثابت است. برای تغییر فیلد، درخواست را آگاهانه پس بگیرید یا لغو کنید و درخواست جدید بسازید. حذف کامل ارزیابی با تأیید پیامدها همچنان مجاز است.',
                'OFFER_CHANGED':'شرایط خدمت تغییر کرده است. شرایط تازه را پیش از ارسال دوباره بررسی کنید.',
                'OPEN_ENGAGEMENT_EXISTS':'برای این مربی و نوع خدمت، یک همکاری باز دارید.',
                'CAPACITY_EXHAUSTED':'ظرفیت فعلی مربی تکمیل است.',
                'ASSESSMENT_ACCESS_ENDED':'دسترسی اشتراک ارزیابی پایان یافته است.'}
            return Response(error_body(self.request,exc.code,messages.get(exc.code,'امکان انجام این درخواست وجود ندارد.')),status=exc.status)
        if isinstance(exc,(DatabaseError,ContentEncryptionError)):exc=PublicAuthError('SERVICE_UNAVAILABLE',503)
        return super().handle_exception(exc)


@method_decorator(csrf_protect,name='dispatch')
class AthleteEngagementListView(EngagementAPIView):
    def initial(self,request,*args,**kwargs):
        super().initial(request,*args,**kwargs)
        require_athlete(request.user)

    @extend_schema(responses={200:EngagementPageSerializer,401:ErrorSerializer,403:ErrorSerializer})
    def get(self,request):
        queryset=filter_effective_state(associated_engagements(request.user),request.query_params.get('effective_state'))
        return Response(projected_page(queryset,request,salt=f'engagements.{request.user.pk}',allowed={'effective_state'},
            project=lambda engagement:engagement_projection(engagement,request.user,summary=True)))

    @extend_schema(request=RequestSubmissionSerializer,responses={201:EngagementDetailSerializer,400:ErrorSerializer,
        401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer,503:ErrorSerializer},parameters=MUTATION_HEADERS)
    def post(self,request):
        serializer=RequestSubmissionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        key,_=mutation_headers(request)
        return Response(submit_request(user=request.user,session_id=request.auth.pk,request_key=key,data=serializer.validated_data),status=201)


class CoachEngagementListView(EngagementAPIView):
    @extend_schema(responses={200:EngagementPageSerializer,401:ErrorSerializer,403:ErrorSerializer})
    def get(self,request):
        if request.user.account_category!='COACH':raise CommandError('ROLE_FORBIDDEN',403)
        queryset=filter_effective_state(associated_engagements(request.user),request.query_params.get('effective_state'))
        return Response(projected_page(queryset,request,salt=f'engagements.{request.user.pk}',allowed={'effective_state'},
            project=lambda engagement:engagement_projection(engagement,request.user,summary=True)))


class EngagementDetailView(EngagementAPIView):
    @extend_schema(responses={200:EngagementDetailSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer})
    def get(self,request,engagement_id):
        return Response(engagement_projection(own_engagement(request.user,engagement_id),request.user))


class AssessmentView(EngagementAPIView):
    @extend_schema(responses={200:AssessmentViewSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,410:ErrorSerializer})
    def get(self,request,engagement_id):
        return Response(read_assessment(user=request.user,session_id=request.auth.pk,engagement_id=engagement_id))


class TransitionSerializer(StrictSerializer):
    expected_revision=WholeNumberField(min_value=0)


class InitialConsentWithdrawalSerializer(StrictSerializer):
    consent_id=serializers.UUIDField()
    expected_revision=WholeNumberField(min_value=1)
    acknowledge_closure=StrictBooleanField()


class ConsentWithdrawalResultSerializer(serializers.Serializer):
    engagement=EngagementDetailSerializer()
    consent_id=serializers.UUIDField()
    revoked=serializers.BooleanField()


@method_decorator(csrf_protect,name='dispatch')
class InitialConsentWithdrawalView(EngagementAPIView):
    @extend_schema(request=InitialConsentWithdrawalSerializer,responses={200:ConsentWithdrawalResultSerializer,
        400:ErrorSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer},parameters=MUTATION_HEADERS)
    def post(self,request,engagement_id):
        serializer=InitialConsentWithdrawalSerializer(data=request.data);serializer.is_valid(raise_exception=True)
        key,_=mutation_headers(request)
        return Response(withdraw_initial_consent(user=request.user,session_id=request.auth.pk,request_key=key,
            engagement_id=engagement_id,**serializer.validated_data))


@method_decorator(csrf_protect,name='dispatch')
class AcceptEngagementView(EngagementAPIView):
    @extend_schema(request=TransitionSerializer,responses={200:EngagementDetailSerializer,400:ErrorSerializer,
        401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer},parameters=MUTATION_HEADERS)
    def post(self,request,engagement_id):
        serializer=TransitionSerializer(data=request.data);serializer.is_valid(raise_exception=True)
        key,_=mutation_headers(request)
        return Response(accept_request(user=request.user,session_id=request.auth.pk,request_key=key,
            engagement_id=engagement_id,expected_revision=serializer.validated_data['expected_revision']))


class ReasonedTransitionSerializer(TransitionSerializer):
    reason_code=serializers.ChoiceField(choices=['USER_REASON'])
    reason_text=serializers.CharField(max_length=2000,required=False,allow_blank=True)


@method_decorator(csrf_protect,name='dispatch')
class CloseEngagementView(EngagementAPIView):
    action=None

    @extend_schema(request=ReasonedTransitionSerializer,responses={200:EngagementDetailSerializer,
        400:ErrorSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer},
        parameters=MUTATION_HEADERS)
    def post(self,request,engagement_id):
        serializer_class=TransitionSerializer if self.action=='withdraw' else ReasonedTransitionSerializer
        serializer=serializer_class(data=request.data);serializer.is_valid(raise_exception=True)
        key,_=mutation_headers(request)
        return Response(close_by_party(user=request.user,session_id=request.auth.pk,request_key=key,
            engagement_id=engagement_id,action=self.action,**serializer.validated_data))


@extend_schema_view(post=extend_schema(request=TransitionSerializer))
class WithdrawEngagementView(CloseEngagementView):
    action='withdraw'


class EngagementFinancialView(EngagementAPIView):
    @extend_schema(responses={200:FinancialSummarySerializer(allow_null=True),401:ErrorSerializer,404:ErrorSerializer})
    def get(self,request,engagement_id):
        from apps.finance.services import financial_summary
        engagement=own_engagement(request.user,engagement_id)
        return Response(financial_summary(engagement))


class EngagementInvoiceView(EngagementAPIView):
    @extend_schema(responses={200:InvoiceSerializer,401:ErrorSerializer,404:ErrorSerializer})
    def get(self,request,engagement_id):
        from apps.finance.models import Invoice
        from apps.finance.services import invoice_projection
        engagement=own_engagement(request.user,engagement_id)
        invoice=Invoice.objects.filter(engagement=engagement).first()
        if invoice is None:raise CommandError('NOT_FOUND',404)
        return Response(invoice_projection(invoice))
