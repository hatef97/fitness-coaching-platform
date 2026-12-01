from datetime import timedelta

from django.views.decorators.debug import sensitive_variables

from apps.accounts.models import User
from apps.accounts.services import public_account_eligible
from apps.public_auth.models import PublicSession
from apps.coaching.services import public_offerings
from apps.engagements.commands import CommandError, database_now, domain_transaction
from apps.engagements.policy import RETENTION_DAYS
from apps.engagements.services import own_engagement, effective_lifecycle
from apps.security_audit.services import record_business_event
from .encryption import configured_cipher, ContentContext
from .models import ConsentGrant
from .schemas import initial_schema


@sensitive_variables()
def read_assessment(*, user, session_id, engagement_id):
    selected=own_engagement(user,engagement_id)
    cipher=configured_cipher()  # Local file IO stays outside the short domain gate.
    with domain_transaction(related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id]):
        actor=User.objects.get(pk=user.pk)
        now=database_now()
        if not public_account_eligible(actor) or not PublicSession.objects.filter(pk=session_id,user=actor,
                revoked_at__isnull=True,expires_at__gt=now).exists():
            raise CommandError('SESSION_INVALID',401)
        engagement=own_engagement(actor,engagement_id)
        state,closed_at,_=effective_lifecycle(engagement,now)
        owner=actor.account_category=='ATHLETE'
        retention_due=closed_at+timedelta(days=RETENTION_DAYS) if closed_at else None
        if owner and retention_due and now>=retention_due:raise CommandError('RETENTION_EXPIRED',410)
        if not owner and (state not in ('REQUESTED','ACCEPTED','ACTIVE') or
                not public_offerings().filter(pk=engagement.offering_id).exists() or
                not public_account_eligible(engagement.athlete_profile.user) or
                engagement.athlete_profile.participation_status!='ADULT_DECLARED'):
            raise CommandError('ASSESSMENT_ACCESS_ENDED',403)
        values=[]
        for section in engagement.assessment_sections.filter(deletion_effective_at__isnull=True).order_by('kind'):
            if not section.shared_payload:continue
            if not owner and (section.kind=='SENSITIVE' and state!='ACTIVE'):continue
            consent=ConsentGrant.objects.filter(section=section,shared_revision=section.shared_revision,
                recipient_offering=engagement.offering).order_by('-granted_at').first()
            if not owner and (consent is None or consent.revoked_at is not None):continue
            values.append((section,section.shared_payload,consent))
            record_business_event('ASSESSMENT_ACCESS_AUTHORIZED',actor=actor,resource_kind='assessment_section',resource_id=section.pk,
                metadata={'revision':section.shared_revision})
    # The request was authorized under the gate; no streaming or file IO under it.
    sections=[]
    for section,envelope,consent in values:
        if section.kind!='INITIAL':continue  # Active sensitive schemas/projections ship in P2-016.
        payload=cipher.decrypt_json(envelope,schema=initial_schema(engagement.service_type),
            context=ContentContext(engagement.pk,section.pk,section.kind,section.shared_revision))
        value={'id':str(section.pk),'kind':section.kind,'schema_version':section.schema_version,
            'shared_revision':section.shared_revision,'payload':payload,'attachments':[],
            'consent':{'id':str(consent.pk),'purpose':consent.purpose,
                'recipient_display_name':engagement.offering.coach_profile.user.display_name,
                'notice_version':consent.notice_version,'granted_at':consent.granted_at,
                'access_until':engagement.ends_at or engagement.payment_due_at or engagement.response_due_at,
                'revoked_at':consent.revoked_at} if consent else None}
        if owner:value.update(draft_payload=None,draft_revision=section.draft_revision)
        sections.append(value)
    return {'sections':sections,'retention_due_at':retention_due,'server_now':now}
