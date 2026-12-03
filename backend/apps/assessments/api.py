from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.response import Response

from apps.coaching.api import WholeNumberField,StrictBooleanField,mutation_headers,MUTATION_HEADERS
from apps.engagements.api import EngagementAPIView,SectionViewSerializer,ConsentWithdrawalResultSerializer,EngagementDetailSerializer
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


class DeleteSectionSerializer(StrictSerializer):
    current_revision=serializers.RegexField(r'^\d{1,19}:\d{1,19}:\d{1,19}$',max_length=59)
    acknowledge_closure=StrictBooleanField(required=False,default=False)


class AssessmentDeletionResultSerializer(serializers.Serializer):
    deletion_status=serializers.ChoiceField(choices=['PENDING','VERIFIED'])
    scope=serializers.UUIDField()
    status_url=serializers.CharField()
    engagement=EngagementDetailSerializer()


class AssessmentDeletionScopeSerializer(serializers.Serializer):
    id=serializers.UUIDField()
    kind=serializers.ChoiceField(choices=['INITIAL','SENSITIVE'])
    field_code=serializers.CharField(allow_null=True,required=False)
    status=serializers.ChoiceField(choices=['PENDING','VERIFIED'])
    cleanup_state=serializers.ChoiceField(choices=['PENDING','RUNNING','RETRY','DONE','BLOCKED'])
    requested_at=serializers.DateTimeField()
    effective_deletion_at=serializers.DateTimeField(allow_null=True)
    time_basis=serializers.ChoiceField(choices=['EXACT','CONSERVATIVE_LOWER_BOUND','UNKNOWN'])
    physical_verified_at=serializers.DateTimeField(allow_null=True)


class AssessmentDeletionStatusSerializer(serializers.Serializer):
    scopes=AssessmentDeletionScopeSerializer(many=True)
    retention_due_at=serializers.DateTimeField(allow_null=True)
    server_now=serializers.DateTimeField()


@method_decorator(csrf_protect,name='dispatch')
class AssessmentDeleteView(EngagementAPIView):
    @extend_schema(request=DeleteSectionSerializer,responses={200:AssessmentDeletionResultSerializer,202:AssessmentDeletionResultSerializer,
        400:ErrorSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer,410:ErrorSerializer},parameters=MUTATION_HEADERS)
    def delete(self,request,engagement_id,kind):
        from .deletion import delete_section
        serializer=DeleteSectionSerializer(data=request.data);serializer.is_valid(raise_exception=True)
        key,_=mutation_headers(request)
        result,status=delete_section(user=request.user,session_id=request.auth.pk,request_key=key,
            engagement_id=engagement_id,kind=kind,**serializer.validated_data)
        return Response(result,status=status)


class AssessmentDeletionStatusView(EngagementAPIView):
    @extend_schema(responses={200:AssessmentDeletionStatusSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer})
    def get(self,request,engagement_id):
        from .deletion import deletion_status
        return Response(deletion_status(user=request.user,session_id=request.auth.pk,engagement_id=engagement_id))


class DeleteFieldSerializer(StrictSerializer):
    expected_revision=serializers.RegexField(r'^\d{1,19}:\d{1,19}:\d{1,19}$',max_length=59)


@method_decorator(csrf_protect,name='dispatch')
class AssessmentFieldDeleteView(EngagementAPIView):
    @extend_schema(request=DeleteFieldSerializer,responses={200:AssessmentDeletionResultSerializer,400:ErrorSerializer,
        401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer,410:ErrorSerializer,503:ErrorSerializer},parameters=MUTATION_HEADERS)
    def delete(self,request,engagement_id,kind,field):
        from .deletion import delete_optional_field
        serializer=DeleteFieldSerializer(data=request.data);serializer.is_valid(raise_exception=True)
        key,_=mutation_headers(request)
        return Response(delete_optional_field(user=request.user,session_id=request.auth.pk,request_key=key,
            engagement_id=engagement_id,kind=kind,field=field,**serializer.validated_data))
