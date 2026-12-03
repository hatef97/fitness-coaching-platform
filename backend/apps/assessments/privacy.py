"""Current non-medical export seam for the later operator-controlled manifest.

This is not a signed/fresh restore manifest or a readiness override. P2-021/022
own checkpoint identity, integrity/freshness checks and fail-closed restoration.
"""
import json
import os
import re
from datetime import datetime

from django.core.serializers.json import DjangoJSONEncoder

from apps.accounts.models import User,AthleteProfile
from apps.coaching.models import CoachOffering
from apps.engagements.models import Engagement,WorkItem
from apps.engagements.commands import domain_transaction,database_now
from .models import AssessmentSection,ConsentGrant,Attachment


class PrivacyMetadataEncoder(DjangoJSONEncoder):
    def default(self,value):
        # Recovery deadlines/effective times retain PostgreSQL microseconds;
        # DjangoJSONEncoder otherwise truncates them to milliseconds.
        if isinstance(value,datetime):return value.isoformat(timespec='microseconds')
        return super().default(value)


def current_privacy_metadata():
    environment=os.environ.get('FCP_DATA_ENVIRONMENT_ID','')
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',environment):raise ValueError('Data environment identity is required')
    with domain_transaction():
        value={'version':1,'environment':environment,'captured_at':database_now(),
            'participants':list(User.objects.order_by('pk').values('id','is_active','account_category')),
            'athletes':list(AthleteProfile.objects.order_by('pk').values('id','user_id','participation_status','participation_epoch')),
            'offerings':list(CoachOffering.objects.order_by('pk').values('id','coach_profile_id','coach_profile__user_id','eligibility','revision')),
            'engagements':list(Engagement.objects.order_by('pk').values('id','athlete_profile_id','offering_id','state','closure_reason',
                'version','response_due_at','payment_due_at','ends_at','closed_at')),
            'sections':list(AssessmentSection.objects.order_by('pk').values('id','engagement_id','kind','draft_revision','shared_revision',
                'access_epoch','deletion_effective_at','purge_due_at')),
            'consents':list(ConsentGrant.objects.order_by('pk').values('id','section_id','shared_revision','recipient_offering_id',
                'granted_at','revoked_at','revocation_reason')),
            'attachments':list(Attachment.objects.order_by('pk').values('id','section_id','content_revision','shared_revision',
                'state','io_state','access_epoch','deleted_at','physical_verified_at','object_key','object_generation')),
            'deletion_work':list(WorkItem.objects.filter(kind='DELETE_SCOPE').order_by('pk').values('id','resource_type','resource_id',
                'scope','state','created_at','completed_at'))}
    return json.loads(json.dumps(value,cls=PrivacyMetadataEncoder))
