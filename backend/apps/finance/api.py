from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from django.db.models import F
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.response import Response

from apps.coaching.api import mutation_headers,MUTATION_HEADERS,projected_page
from apps.engagements.api import EngagementAPIView,EngagementDetailSerializer,FinancialSummarySerializer,PaymentAttemptReferenceSerializer
from apps.public_auth.authentication import PublicAuthError
from apps.public_auth.serializers import StrictSerializer,ErrorSerializer
from .checkout import create_attempt,select_mock_outcome,own_attempt,attempt_projection,verify_attempt
from .mock_gateway import MockGatewayError
from .services import FinancialError
from .models import LedgerPosting,RefundObligation
from apps.engagements.services import own_engagement


class EmptyPaymentSerializer(StrictSerializer):
    pass


class MockOutcomeSerializer(StrictSerializer):
    scenario=serializers.ChoiceField(choices=['SUCCESS','FAILURE','CANCEL','PENDING'])


class PaymentAttemptSerializer(PaymentAttemptReferenceSerializer):
    invoice_id=serializers.UUIDField()
    mock_action_url=serializers.CharField()
    status_url=serializers.CharField()
    next_check_at=serializers.DateTimeField(allow_null=True)
    engagement=EngagementDetailSerializer()
    financial=FinancialSummarySerializer()


class PaymentAPIView(EngagementAPIView):
    def handle_exception(self,exc):
        if isinstance(exc,(MockGatewayError,FinancialError)):exc=PublicAuthError('SERVICE_UNAVAILABLE',503)
        return super().handle_exception(exc)


@method_decorator(csrf_protect,name='dispatch')
class PaymentAttemptCreateView(PaymentAPIView):
    @extend_schema(request=EmptyPaymentSerializer,responses={201:PaymentAttemptSerializer,202:PaymentAttemptSerializer,
        400:ErrorSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer},parameters=MUTATION_HEADERS)
    def post(self,request,engagement_id):
        serializer=EmptyPaymentSerializer(data=request.data);serializer.is_valid(raise_exception=True)
        key,_=mutation_headers(request)
        result,status=create_attempt(user=request.user,session_id=request.auth.pk,request_key=key,engagement_id=engagement_id)
        return Response(result,status=status)


@method_decorator(csrf_protect,name='dispatch')
class MockOutcomeView(PaymentAPIView):
    @extend_schema(request=MockOutcomeSerializer,responses={200:PaymentAttemptSerializer,202:PaymentAttemptSerializer,
        400:ErrorSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer},parameters=MUTATION_HEADERS)
    def post(self,request,attempt_id):
        serializer=MockOutcomeSerializer(data=request.data);serializer.is_valid(raise_exception=True)
        key,_=mutation_headers(request)
        result,status=select_mock_outcome(user=request.user,session_id=request.auth.pk,request_key=key,
            attempt_id=attempt_id,scenario=serializer.validated_data['scenario'])
        return Response(result,status=status)


class PaymentAttemptDetailView(PaymentAPIView):
    @extend_schema(responses={200:PaymentAttemptSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer})
    def get(self,request,attempt_id):
        return Response(attempt_projection(own_attempt(request.user,attempt_id),request.user))


@method_decorator(csrf_protect,name='dispatch')
class PaymentAttemptVerifyView(PaymentAPIView):
    @extend_schema(request=EmptyPaymentSerializer,responses={200:PaymentAttemptSerializer,202:PaymentAttemptSerializer,
        400:ErrorSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer},parameters=MUTATION_HEADERS)
    def post(self,request,attempt_id):
        serializer=EmptyPaymentSerializer(data=request.data);serializer.is_valid(raise_exception=True)
        key,_=mutation_headers(request)
        result,status=verify_attempt(user=request.user,session_id=request.auth.pk,request_key=key,attempt_id=attempt_id)
        return Response(result,status=status)


class FinancialHistoryEntrySerializer(serializers.Serializer):
    id=serializers.UUIDField()
    charge_reference=serializers.UUIDField()
    kind=serializers.ChoiceField(choices=['CAPTURE_HOLD','CAPTURE_REFUND_DUE','HOLD_TO_REFUND_DUE','REFUND_CONFIRMED'])
    amount_irr=serializers.CharField()
    currency=serializers.ChoiceField(choices=['IRR'])
    occurred_at=serializers.DateTimeField()


class RefundHistoryEntrySerializer(serializers.Serializer):
    charge_reference=serializers.UUIDField()
    amount_irr=serializers.CharField()
    currency=serializers.ChoiceField(choices=['IRR'])
    status=serializers.ChoiceField(choices=['PENDING','CONFIRMED'])
    confirmed_at=serializers.DateTimeField(allow_null=True)


class FinancialHistoryPageSerializer(serializers.Serializer):
    items=FinancialHistoryEntrySerializer(many=True)
    next_cursor=serializers.CharField(allow_null=True)
    server_now=serializers.DateTimeField()


class RefundHistoryPageSerializer(FinancialHistoryPageSerializer):
    items=RefundHistoryEntrySerializer(many=True)


class EngagementFinancialHistoryView(PaymentAPIView):
    @extend_schema(responses={200:FinancialHistoryPageSerializer,400:ErrorSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer})
    def get(self,request,engagement_id):
        engagement=own_engagement(request.user,engagement_id)
        rows=LedgerPosting.objects.filter(invoice__engagement=engagement).annotate(created_at=F('occurred_at'))
        return Response(projected_page(rows,request,salt=f'financial-history.{request.user.pk}.{engagement.pk}',
            project=lambda row:{'id':str(row.pk),'charge_reference':str(row.source_charge_event_id),
                'kind':row.kind,'amount_irr':str(row.amount_irr),'currency':'IRR','occurred_at':row.occurred_at}))


class EngagementRefundHistoryView(PaymentAPIView):
    @extend_schema(responses={200:RefundHistoryPageSerializer,400:ErrorSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer})
    def get(self,request,engagement_id):
        engagement=own_engagement(request.user,engagement_id)
        rows=RefundObligation.objects.filter(invoice__engagement=engagement).select_related('confirmed_event')
        return Response(projected_page(rows,request,salt=f'refund-history.{request.user.pk}.{engagement.pk}',
            project=lambda row:{'charge_reference':str(row.charge_event_id),'amount_irr':str(row.amount_irr),
                'currency':'IRR','status':'CONFIRMED' if row.state=='CONFIRMED' else 'PENDING',
                'confirmed_at':row.confirmed_event.provider_confirmed_at if row.confirmed_event_id else None}))
