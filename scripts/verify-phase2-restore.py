"""Read actual restored APIs/storage using fresh synthetic target sessions only."""
import json
import os
from pathlib import Path
import sys
from uuid import uuid4

sys.path.insert(0,'/app')
import django
django.setup()
from django.conf import settings
from django.test import Client
from apps.accounts.models import User
from apps.public_auth.sessions import create_session
from apps.engagements.models import Engagement
from apps.assessments.models import Attachment
from apps.assessments.object_store import configured_object_store
from apps.assessments.restore_readiness import private_restore_ready
from apps.finance.models import MockTransaction,RefundObligation,LedgerPosting,PaymentAttempt
from minio.error import S3Error


def check(condition):
    if not condition:raise ValueError('RESTORE_PROBE_ASSERTION_FAILED')


def client_for(user=None):
    client=Client(enforce_csrf_checks=True,REMOTE_ADDR='172.29.196.2',HTTP_X_FCP_CLIENT_IP='127.0.0.1',HTTP_X_FORWARDED_PROTO='http',HTTP_HOST='localhost')
    if user is None:return client,{},None
    issued=create_session(user)
    headers={'HTTP_AUTHORIZATION':'Bearer '+issued.access_token}
    csrf=client.get('/api/v1/auth/csrf/').json()['csrfToken']
    return client,headers,csrf


def grant(client,headers,csrf,file_id):
    return client.post('/api/v1/assessment-files/'+file_id+'/access-grant/',{},content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)


def main():
    check(settings.SETTINGS_MODULE=='config.settings.phase2_restore')
    if sys.argv[1:]==['--before']:
        check(not private_restore_ready());client,headers,csrf=client_for()
        statuses=[client.get(path).status_code for path in ['/api/v1/me/','/api/v1/engagements/'+str(uuid4())+'/assessment/']]
        check(statuses==[503,503]);return {'ready':False,'actual_api_statuses':statuses}
    check(not sys.argv[1:] and private_restore_ready())
    store=configured_object_store();report={'target':os.environ['FCP_RESTORE_TARGET_ID'],'ready':True}
    fixture=Path('/fixture/fixture.json')
    if fixture.exists():
        data=json.loads(fixture.read_bytes());extra=json.loads(Path('/fixture/post-checkpoint.json').read_bytes())
        check(data['purpose']=='phase2-controlled-restore-fixture')
        coach=User.objects.get(pk=data['coach_id']);client,headers,csrf=client_for(coach)
        cases=[]
        for case in data['cases']:
            base='/api/v1/engagements/'+case['engagement_id']+'/'
            old=client.get(case['old_coach_link'],HTTP_AUTHORIZATION='Bearer '+data['coach_access'])
            check(old.status_code==401)
            old_with_new_session=client.get(case['old_coach_link'],**headers)
            check(old_with_new_session.status_code in (403,410))
            fresh=grant(client,headers,csrf,case['file_id']);check(fresh.status_code in (403,410))
            assessment=client.get(base+'assessment/',**headers)
            if case['label'] in ('closure','eligibility'):check(assessment.status_code==403)
            else:
                check(assessment.status_code==200)
                check(all(row['kind']!='SENSITIVE' for row in assessment.json()['sections']))
            owner=User.objects.get(pk=case['athlete_id']);owner_client,owner_headers,owner_csrf=client_for(owner)
            own=owner_client.get(base+'assessment/',**owner_headers)
            own_file=grant(owner_client,owner_headers,owner_csrf,case['file_id'])
            if case['label']=='eligibility':check(own.status_code==401 and own_file.status_code==401)
            elif case['label'] in ('closure','withdrawal'):
                check(own.status_code==200 and case['baseline_marker'] in own.content.decode())
                check(own_file.status_code==200)
                downloaded=owner_client.get(own_file.json()['download_url'],**owner_headers)
                check(downloaded.status_code==200 and downloaded.content.startswith(b'\x89PNG\r\n\x1a\n'))
                if case['label']=='withdrawal':
                    attempt=PaymentAttempt.objects.get(pk=case['attempt_id'])
                    retried=owner_client.post(base+'payment-attempts/',{},content_type='application/json',
                        HTTP_X_CSRFTOKEN=owner_csrf,HTTP_IDEMPOTENCY_KEY=str(attempt.request_key),**owner_headers)
                    if retried.status_code not in (200,201,202):raise ValueError('RESTORE_IDEMPOTENCY_RETRY_FAILED')
                    check(retried.json()['id']==case['attempt_id'])
                    report['same_key_payment_attempt_replayed']=True
            else:
                check(own.status_code==200 and case['baseline_marker'] not in own.content.decode())
                check(own_file.status_code in (403,410))
                check(store.get(store.object_key(case['engagement_id'],case['file_id'])) is None)
            if case['label'] in ('closure','eligibility'):
                debt=RefundObligation.objects.get(invoice__engagement_id=case['engagement_id'])
                check(debt.state=='PENDING' and debt.confirmed_event_id is None and debt.amount_irr==1000000)
            else:check(Engagement.objects.get(pk=case['engagement_id']).state=='ACTIVE')
            cases.append({'cause':case['label'],'old_source_session':old.status_code,'old_link_fresh_session':old_with_new_session.status_code,
                'fresh_grant':fresh.status_code,'coach_assessment':assessment.status_code,'owner_assessment':own.status_code,'owner_file_grant':own_file.status_code})
        check(not Engagement.objects.filter(pk=extra['engagement_id']).exists())
        check(not MockTransaction.objects.filter(invoice_reference=extra['invoice_id']).exists())
        report.update({'cases':cases,'all_five_current_denials_verified':True,'post_checkpoint_app_and_mock_discarded':True,
            'old_link_clock_controlled':False,'fresh_requests_verify_denial_independently_of_old_link_expiry':True})
    else:
        candidate=Attachment.objects.filter(state__in=['READY','SHARED'],deleted_at__isnull=True,
            section__engagement__athlete_profile__user__is_active=True).select_related('section__engagement__athlete_profile__user').first()
        check(candidate is not None)
        client,headers,csrf=client_for(candidate.section.engagement.athlete_profile.user)
        response=grant(client,headers,csrf,str(candidate.pk));check(response.status_code==200)
        downloaded=client.get(response.json()['download_url'],**headers)
        check(downloaded.status_code==200 and len(downloaded.content)>0)
        report['actual_owner_download_verified']=True
    # Least-privilege restored service identity cannot read the original bucket.
    try:
        response=store.client.get_object('fcp-phase2-private',store.object_key(uuid4(),uuid4()))
    except S3Error as error:check(error.code=='AccessDenied')
    else:
        response.close();response.release_conn();raise ValueError('RESTORE_STORAGE_SCOPE_FAILED')
    report['original_bucket_access_denied']=True
    check(not LedgerPosting.objects.exclude(to_bucket__in=['ESCROW_HELD','REFUND_DUE','PROVIDER_RETURNED']).exists())
    return report


if __name__=='__main__':
    try:print(json.dumps(main()))
    except Exception as error:
        print(json.dumps({'probe':'FAILED','error_type':type(error).__name__,
            'code':str(error) if isinstance(error,ValueError) and str(error) in ('RESTORE_IDEMPOTENCY_RETRY_FAILED','RESTORE_PROBE_ASSERTION_FAILED') else None}));raise SystemExit(1)
