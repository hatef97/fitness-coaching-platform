from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.response import Response

from apps.coaching.api import mutation_headers,MUTATION_HEADERS
from apps.engagements.api import EngagementAPIView,EngagementDetailSerializer,FinancialSummarySerializer,PaymentAttemptReferenceSerializer
from apps.public_auth.authentication import PublicAuthError
from apps.public_auth.serializers import StrictSerializer,ErrorSerializer
from .checkout import create_attempt,select_mock_outcome,own_attempt,attempt_projection,verify_attempt
from .mock_gateway import MockGatewayError
from .services import FinancialError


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
