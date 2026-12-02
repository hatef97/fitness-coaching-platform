from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.parsers import MultiPartParser
from rest_framework.parsers import JSONParser
from rest_framework.response import Response

from apps.engagements.api import EngagementAPIView
from apps.engagements.commands import CommandError
from apps.coaching.api import mutation_headers,MUTATION_HEADERS,WholeNumberField
from apps.public_auth.serializers import StrictSerializer,ErrorSerializer
from shared.api import error_body
from .files import upload_file,owner_files,delete_file,file_status
from .media import InvalidAssessmentFile,FileProcessorBusy
from .object_store import PrivateStorageUnavailable


class MultipartRevisionField(serializers.CharField):
    def to_internal_value(self,data):
        import re
        if not isinstance(data,str) or not re.fullmatch(r'[1-9][0-9]{0,18}',data):
            raise serializers.ValidationError('نسخهٔ پیش‌نویس معتبر نیست.')
        return int(data)


class UploadSerializer(StrictSerializer):
    draft_revision=MultipartRevisionField()
    media_type=serializers.ChoiceField(choices=['image/jpeg','image/png','application/pdf'])
    file=serializers.FileField(max_length=255,allow_empty_file=False)


class FileViewSerializer(serializers.Serializer):
    id=serializers.UUIDField()
    media_type=serializers.CharField()
    size_bytes=serializers.IntegerField(allow_null=True)
    section_revision=serializers.IntegerField(allow_null=True)
    state=serializers.CharField()
    revision=serializers.IntegerField()
    created_at=serializers.DateTimeField()


class FileQuotaSerializer(serializers.Serializer):
    retained_count=serializers.IntegerField()
    retained_bytes=serializers.IntegerField()
    reserved_bytes=serializers.IntegerField()
    max_count=serializers.IntegerField()
    max_bytes=serializers.IntegerField()


class FileListSerializer(serializers.Serializer):
    items=FileViewSerializer(many=True)
    quota=FileQuotaSerializer()


class FileStatusSerializer(FileViewSerializer):
    deletion_status=serializers.ChoiceField(choices=['COMPLETE','PENDING','NOT_REQUESTED'])
    physical_verified_at=serializers.DateTimeField(allow_null=True)


@method_decorator(csrf_protect,name='dispatch')
class AttachmentListView(EngagementAPIView):
    parser_classes=[MultiPartParser]

    def handle_exception(self,exc):
        if isinstance(exc,CommandError) and exc.code=='ATTACHMENT_QUOTA_EXCEEDED':
            return Response(error_body(self.request,exc.code,'سهمیهٔ ۱۰ فایل یا مجموع ۵۰ MiB کافی نیست؛ سهمیهٔ حذف‌های در انتظار هنوز آزاد نشده است.'),status=409)
        if isinstance(exc,InvalidAssessmentFile):
            return Response(error_body(self.request,'INVALID_ASSESSMENT_FILE','فایل معتبر تا ۱۰ MiB انتخاب کنید: تصویر ثابت JPEG یا PNG تا ۱۲ مگاپیکسل، یا PDF ساده و بدون رمز.'),status=400)
        if isinstance(exc,(FileProcessorBusy,PrivateStorageUnavailable)):
            return Response(error_body(self.request,'FILE_SERVICE_UNAVAILABLE','پردازش فایل موقتاً در دسترس نیست؛ دوباره تلاش کنید.'),status=503)
        return super().handle_exception(exc)

    @extend_schema(request=UploadSerializer,responses={201:FileViewSerializer,202:FileViewSerializer,
        400:ErrorSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer},parameters=MUTATION_HEADERS)
    def post(self,request,engagement_id):
        incoming=request.data
        try:
            serializer=UploadSerializer(data=incoming);serializer.is_valid(raise_exception=True)
            if len(request.FILES.getlist('file'))!=1:
                raise serializers.ValidationError('هر بار یک فایل انتخاب کنید.')
            key,_=mutation_headers(request)
            data=serializer.validated_data;file=data['file']
            result,status=upload_file(user=request.user,session_id=request.auth.pk,request_key=key,engagement_id=engagement_id,
                draft_revision=data['draft_revision'],media_type=data['media_type'],uploaded_file=file)
        finally:
            # Django also owns request cleanup; close every parsed file eagerly
            # on success/rejection rather than retain plaintext during response IO.
            for _,values in request.FILES.lists():
                for uploaded in values:uploaded.close()
        return Response(result,status=status)

    @extend_schema(responses={200:FileListSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,410:ErrorSerializer})
    def get(self,request,engagement_id):
        return Response(owner_files(user=request.user,session_id=request.auth.pk,engagement_id=engagement_id))


class FileDeleteSerializer(StrictSerializer):
    expected_revision=WholeNumberField(min_value=0)


@method_decorator(csrf_protect,name='dispatch')
class AttachmentDeleteView(EngagementAPIView):
    parser_classes=[JSONParser]

    @extend_schema(request=FileDeleteSerializer,responses={200:FileStatusSerializer,202:FileStatusSerializer,
        400:ErrorSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,409:ErrorSerializer},parameters=MUTATION_HEADERS)
    def delete(self,request,file_id):
        serializer=FileDeleteSerializer(data=request.data);serializer.is_valid(raise_exception=True)
        key,_=mutation_headers(request)
        result,status=delete_file(user=request.user,session_id=request.auth.pk,request_key=key,file_id=file_id,**serializer.validated_data)
        return Response(result,status=status)


class AttachmentStatusView(EngagementAPIView):
    @extend_schema(responses={200:FileStatusSerializer,401:ErrorSerializer,403:ErrorSerializer,404:ErrorSerializer,410:ErrorSerializer})
    def get(self,request,file_id):
        return Response(file_status(user=request.user,session_id=request.auth.pk,file_id=file_id))
