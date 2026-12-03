"""Explicit new synthetic restore fixtures, never a public authentication path."""
import json
import os
from io import BytesIO
from pathlib import Path
import sys
from uuid import uuid4

sys.path.insert(0,'/app')
import django
django.setup()

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from PIL import Image
from apps.accounts.models import User
from apps.accounts.services import create_public_account
from apps.admin_security.operators import VerifiedOperator
from apps.coaching.models import CoachOffering,ServicePackage
from apps.coaching.services import provision_demo_coach
from apps.public_auth.sessions import create_session


def check(condition):
    if not condition:raise ValueError('Synthetic restore fixture operation failed')


def client_for(user):
    issued=create_session(user)
    client=Client(enforce_csrf_checks=True,REMOTE_ADDR='172.29.196.2',HTTP_X_FCP_CLIENT_IP='127.0.0.1',HTTP_X_FORWARDED_PROTO='http',HTTP_HOST='localhost')
    csrf=client.get('/api/v1/auth/csrf/').json()['csrfToken']
    return client,{'HTTP_AUTHORIZATION':'Bearer '+issued.access_token},csrf,issued.access_token


def mutate(client,headers,csrf,method,path,body,revision=None):
    values={'content_type':'application/json','HTTP_X_CSRFTOKEN':csrf,'HTTP_IDEMPOTENCY_KEY':str(uuid4()),**headers}
    if revision is not None:values['HTTP_IF_MATCH']=str(revision)
    response=getattr(client,method)(path,body,**values)
    check(response.status_code in (200,201,202));return response.json()


def create_case(coach,coach_client,coach_headers,coach_csrf,package,label):
    from apps.engagements.models import Engagement
    athlete=create_public_account('restore-'+uuid4().hex+'@example.test','ATHLETE')
    athlete.display_name='Synthetic restore athlete';athlete.save(update_fields=['display_name'])
    client,headers,csrf,token=client_for(athlete)
    offering=CoachOffering.objects.get(pk=package.offering_id)
    submitted=mutate(client,headers,csrf,'post','/api/v1/athlete/engagements/',{
        'package_id':str(package.pk),'package_revision':package.revision,'offering_revision':offering.revision,
        'initial_assessment':{'age_years':25,'height_cm':'175','weight_kg':'72','goal':'Synthetic restoration assessment',
            'training_level':'BEGINNER','experience_text':'Synthetic beginner','training_location':'Synthetic home',
            'equipment':['Synthetic mat'],'available_days':[0]},'consent':{'confirmed':True,'notice_version':1,'scope':'INITIAL'}})
    engagement_id=submitted['id'];base='/api/v1/engagements/'+engagement_id+'/'
    mutate(coach_client,coach_headers,coach_csrf,'post',base+'accept/',{'expected_revision':0})
    attempt=mutate(client,headers,csrf,'post',base+'payment-attempts/',{})
    mutate(client,headers,csrf,'post',attempt['mock_action_url'],{'scenario':'SUCCESS'})
    draft=mutate(client,headers,csrf,'put',base+'assessment/SENSITIVE/draft/',
        {'schema_version':1,'payload':{'injuries':'Synthetic baseline '+label}},0)
    image=BytesIO();Image.new('RGB',(12,12),(20,100,90)).save(image,format='PNG')
    uploaded=client.post(base+'assessment-files/',{'draft_revision':str(draft['draft_revision']),'media_type':'image/png',
        'file':SimpleUploadedFile('synthetic.png',image.getvalue(),content_type='image/png')},
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    check(uploaded.status_code==201);file=uploaded.json()
    shared=mutate(client,headers,csrf,'post',base+'assessment/SENSITIVE/share/',{'draft_revision':draft['draft_revision'],
        'expected_revision':0,'attachment_ids':[file['id']],'consent':{'confirmed':True,'notice_version':1,'scope':'SENSITIVE'}})
    grant=coach_client.post('/api/v1/assessment-files/'+file['id']+'/access-grant/',{},content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,**coach_headers)
    check(grant.status_code==200)
    return {'label':label,'athlete_id':str(athlete.pk),'athlete_access':token,'engagement_id':engagement_id,
        'invoice_id':attempt['invoice_id'],'attempt_id':attempt['id'],
        'file_id':file['id'],'section_id':shared['id'],'shared_revision':shared['shared_revision'],
        'consent_id':shared['consent']['id'],'old_coach_link':grant.json()['download_url'],
        'baseline_marker':'Synthetic baseline '+label}


def main():
    from django.db import connection
    check(settings.SETTINGS_MODULE=='config.settings.phase2_browser' and os.environ.get('FCP_DATA_ENVIRONMENT_ID')=='fcp-p2-test')
    check(connection.settings_dict['NAME']=='fcp_phase2_test' and connection.settings_dict['HOST']=='postgres_test')
    folder=Path('/restore-fixture');check(folder.is_dir())
    if sys.argv[1:]==['prepare']:
        check(not (folder/'fixture.json').exists())
        coach=create_public_account('restore-coach-'+uuid4().hex+'@example.test','COACH')
        coach.display_name='Synthetic restore Coach';coach.save(update_fields=['display_name'])
        offering=CoachOffering.objects.create(coach_profile=coach.coach_profile,capacity_limit=10,
            introduction='Synthetic restore fixture',collaboration_conditions='Synthetic local demonstration',specialties=['TRAINING'])
        provision_demo_coach(user_id=coach.pk,operator=VerifiedOperator('controlled-restore-fixture','provision_demo_coach'),request_key=uuid4())
        package=ServicePackage.objects.create(offering=offering,title='Synthetic restore package',description='Synthetic terms',
            service_type='TRAINING',duration_days=30,price_irr=1000000,revision_count=1,is_available=True)
        client,headers,csrf,token=client_for(coach)
        cases=[create_case(coach,client,headers,csrf,package,label) for label in ['closure','eligibility','superseded','withdrawal','deletion']]
        data={'purpose':'phase2-controlled-restore-fixture','coach_id':str(coach.pk),'package_id':str(package.pk),'coach_access':token,'cases':cases}
        with (folder/'fixture.json').open('x',encoding='utf-8') as stream:os.chmod(stream.name,0o600);json.dump(data,stream)
        return {'prepared_cases':len(cases),'credential_output':'private ignored fixture only'}
    check(sys.argv[1:]==['revoke'])
    data=json.loads((folder/'fixture.json').read_text());check(data['purpose']=='phase2-controlled-restore-fixture')
    coach=User.objects.get(pk=data['coach_id']);coach_client,coach_headers,coach_csrf,unused=client_for(coach)
    for case in data['cases']:
        athlete=User.objects.get(pk=case['athlete_id']);client,headers,csrf,unused=client_for(athlete)
        base='/api/v1/engagements/'+case['engagement_id']+'/'
        if case['label']=='closure':
            detail=client.get(base,**headers).json()
            mutate(client,headers,csrf,'post',base+'cancel/',{'expected_revision':detail['revision'],'reason_code':'USER_REASON','reason_text':'Synthetic restore cancellation'})
        elif case['label']=='eligibility':athlete.is_active=False;athlete.save(update_fields=['is_active'])
        elif case['label']=='superseded':
            saved=mutate(client,headers,csrf,'put',base+'assessment/SENSITIVE/draft/',{'schema_version':1,'payload':{'injuries':'Synthetic newer missing-from-checkpoint content'}},1)
            mutate(client,headers,csrf,'post',base+'assessment/SENSITIVE/share/',{'draft_revision':saved['draft_revision'],'expected_revision':1,
                'attachment_ids':[],'consent':{'confirmed':True,'notice_version':1,'scope':'SENSITIVE'}})
        elif case['label']=='withdrawal':
            mutate(client,headers,csrf,'post',base+'assessment/SENSITIVE/withdraw-consent/',{'consent_id':case['consent_id'],'expected_revision':1})
        else:
            assessment=client.get(base+'assessment/',**headers).json()
            section=next(row for row in assessment['sections'] if row['kind']=='SENSITIVE')
            mutate(client,headers,csrf,'delete',base+'assessment/SENSITIVE/',{'current_revision':section['current_revision']})
    extra=create_case(coach,coach_client,coach_headers,coach_csrf,ServicePackage.objects.get(pk=data['package_id']),'post-checkpoint')
    with (folder/'post-checkpoint.json').open('x',encoding='utf-8') as stream:os.chmod(stream.name,0o600);json.dump(extra,stream)
    return {'current_revocation_causes':5,'post_checkpoint_engagement':extra['engagement_id'],'credential_output':'private ignored fixture only'}


if __name__=='__main__':
    try:print(json.dumps(main()))
    except Exception as error:
        print(json.dumps({'fixture':'FAILED','error_type':type(error).__name__}));raise SystemExit(1)
