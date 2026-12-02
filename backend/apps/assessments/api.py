from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.response import Response

from apps.coaching.api import WholeNumberField,StrictBooleanField,mutation_headers,MUTATION_HEADERS
from apps.engagements.api import EngagementAPIView,SectionViewSerializer,ConsentWithdrawalResultSerializer
from apps.public_auth.serializers import StrictSerializer,ErrorSerializer
from .active import save_draft,share_draft,withdraw_sensitive_consent


class DraftSerializer(StrictSerializer):
    schema_version=WholeNumberField(min_value=1)
    payload=serializers.JSONField()


@method_decorator(csrf_protect,name='dispatch')
class AssessmentDraftView(EngagementAPIView):
    @extend_schema(request=DraftSerializer,responses={200:SectionViewSerializer,400:ErrorSerializer,401:ErrorSerializer,
        403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer,428:ErrorSerializer},parameters=MUTATION_HEADERS)
    def put(self,request,engagement_id,kind):
        serializer=DraftSerializer(data=request.data);serializer.is_valid(raise_exception=True)
        key,revision=mutation_headers(request,updating=True)
        return Response(save_draft(user=request.user,session_id=request.auth.pk,request_key=key,
            engagement_id=engagement_id,kind=kind,expected_revision=revision,**serializer.validated_data))


class SectionConsentSerializer(StrictSerializer):
    confirmed=StrictBooleanField()
    notice_version=WholeNumberField(min_value=1)
    scope=serializers.ChoiceField(choices=['INITIAL','SENSITIVE'])


class ShareSerializer(StrictSerializer):
    draft_revision=WholeNumberField(min_value=1)
    expected_revision=WholeNumberField(min_value=0)
    attachment_ids=serializers.ListField(child=serializers.UUIDField(),max_length=10)
    consent=SectionConsentSerializer()


@method_decorator(csrf_protect,name='dispatch')
class AssessmentShareView(EngagementAPIView):
    @extend_schema(request=ShareSerializer,responses={200:SectionViewSerializer,400:ErrorSerializer,401:ErrorSerializer,
        403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer},parameters=MUTATION_HEADERS)
    def post(self,request,engagement_id,kind):
        serializer=ShareSerializer(data=request.data);serializer.is_valid(raise_exception=True)
        key,_=mutation_headers(request)
        return Response(share_draft(user=request.user,session_id=request.auth.pk,request_key=key,
            engagement_id=engagement_id,kind=kind,**serializer.validated_data))


class SensitiveWithdrawalSerializer(StrictSerializer):
    consent_id=serializers.UUIDField()
    expected_revision=WholeNumberField(min_value=1)


@method_decorator(csrf_protect,name='dispatch')
class SensitiveConsentWithdrawalView(EngagementAPIView):
    @extend_schema(request=SensitiveWithdrawalSerializer,responses={200:ConsentWithdrawalResultSerializer,400:ErrorSerializer,
        401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer},parameters=MUTATION_HEADERS)
    def post(self,request,engagement_id):
        serializer=SensitiveWithdrawalSerializer(data=request.data);serializer.is_valid(raise_exception=True)
        key,_=mutation_headers(request)
        return Response(withdraw_sensitive_consent(user=request.user,session_id=request.auth.pk,request_key=key,
            engagement_id=engagement_id,**serializer.validated_data))
