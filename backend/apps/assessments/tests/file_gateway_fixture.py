"""Test-only gateway fixture. No production file route exists until017/018."""
import os

from django.http import HttpResponse
from django.urls import include,path

from apps.engagements.api import EngagementAPIView
from apps.engagements.commands import CommandError
from apps.assessments.models import AssessmentSection
from apps.assessments.services import read_assessment
from apps.assessments.file_grants import FileGrantContext,verify_file_grant
from apps.assessments.object_store import configured_object_store


class GatewayFixture(EngagementAPIView):
    def get(self,request,engagement_id,attachment_id):
        def authorize():
            projection=read_assessment(user=request.user,session_id=request.auth.pk,engagement_id=engagement_id)
            shared=next((section for section in projection['sections'] if section['kind']=='SENSITIVE'
                and section['consent'] and section['consent']['revoked_at'] is None),None)
            if shared is None:raise CommandError('FILE_ACCESS_ENDED',403)
            section=AssessmentSection.objects.get(pk=shared['id'])
            verify_file_grant(request.query_params.get('grant'),FileGrantContext(request.user.pk,request.auth.pk,
                attachment_id,section.access_epoch,section.shared_revision))
        authorize()
        # This fixture uses real storage while the product attachment metadata
        # and association rules deliberately remain dependent-ticket work.
        store=configured_object_store({**os.environ,'FCP_DATA_ENVIRONMENT_ID':'fcp-p2-test'})
        content=store.get(store.object_key(engagement_id,attachment_id))
        authorize()
        response=HttpResponse(content,content_type='application/octet-stream')
        response['Content-Disposition']='attachment; filename="synthetic.bin"'
        response['X-Content-Type-Options']='nosniff'
        return response


urlpatterns=[path('api/v1/test-only-gateway/<uuid:engagement_id>/<uuid:attachment_id>/',GatewayFixture.as_view()),
    path('',include('config.urls'))]
