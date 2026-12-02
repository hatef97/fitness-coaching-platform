from uuid import uuid4

import pytest

from apps.engagements.tests.test_requests import assessment_keys,demo_operator,private_verification_configuration
from apps.finance.tests.test_checkout import checkout_scenario


def active_scenario():
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    paid=athlete.post(attempt['mock_action_url'],{'scenario':'SUCCESS'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert paid.status_code==200
    return athlete,csrf,headers,coach,coach_headers,engagement_id


@pytest.mark.django_db(transaction=True)
def test_active_owner_saves_private_sensitive_draft_without_sharing_or_changing_money(demo_operator,assessment_keys):
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    base=f'/api/v1/engagements/{engagement_id}/assessment/'
    saved=athlete.put(base+'SENSITIVE/draft/',{'schema_version':1,'payload':{'injuries':'Synthetic private draft'}},
        content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IF_MATCH='"0"',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert saved.status_code==200
    assert saved.json()['draft_payload']=={'injuries':'Synthetic private draft'}
    assert saved.json()['draft_revision']==1 and saved.json()['consent'] is None
    owner=athlete.get(base,**headers).json()
    assert next(s for s in owner['sections'] if s['kind']=='SENSITIVE')['draft_payload']['injuries']=='Synthetic private draft'
    assert all(s['kind']!='SENSITIVE' for s in coach.get(base,**coach_headers).json()['sections'])
    detail=athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()
    assert detail['effective_state']=='ACTIVE' and detail['financial']['held_irr']=='1000000'


@pytest.mark.django_db(transaction=True)
def test_sensitive_sharing_replaces_only_consented_version_and_withdrawal_keeps_active_service(demo_operator,assessment_keys):
    import json
    from apps.assessments.models import ConsentGrant
    from apps.engagements.models import CommandReceipt
    from apps.security_audit.models import Event
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    base=f'/api/v1/engagements/{engagement_id}/assessment/'
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    for revision,text in [(0,'Synthetic first sensitive version'),(1,'Synthetic replacement sensitive version')]:
        saved=athlete.put(base+'SENSITIVE/draft/',{'schema_version':1,'payload':{'medical_limitations':text}},
            HTTP_IF_MATCH=str(revision),HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
        assert saved.status_code==200
        before=coach.get(base,**coach_headers).json()['sections']
        assert text not in json.dumps(before)
        shared=athlete.post(base+'SENSITIVE/share/',{'draft_revision':revision+1,'expected_revision':revision,'attachment_ids':[],
            'consent':{'confirmed':True,'notice_version':1,'scope':'SENSITIVE'}},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
        assert shared.status_code==200
        section=shared.json()
        assert section['shared_revision']==revision+1
        current=next(s for s in coach.get(base,**coach_headers).json()['sections'] if s['kind']=='SENSITIVE')
        assert current['payload']=={'medical_limitations':text}
        assert 'draft_payload' not in current
    grants=ConsentGrant.objects.filter(section_id=section['id']).order_by('shared_revision')
    assert grants.count()==2 and grants.first().revoked_at is not None
    withdrawn=athlete.post(base+'SENSITIVE/withdraw-consent/',{'consent_id':section['consent']['id'],'expected_revision':2},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert withdrawn.status_code==200 and withdrawn.json()['engagement']['effective_state']=='ACTIVE'
    assert all(s['kind']!='SENSITIVE' for s in coach.get(base,**coach_headers).json()['sections'])
    retained=next(s for s in athlete.get(base,**headers).json()['sections'] if s['kind']=='SENSITIVE')
    assert retained['payload']=={'medical_limitations':'Synthetic replacement sensitive version'}
    immutable=json.dumps(list(Event.objects.values('metadata','reason')))+json.dumps(list(CommandReceipt.objects.values('request_hmac','resource_type')))
    assert 'Synthetic first sensitive version' not in immutable and 'Synthetic replacement sensitive version' not in immutable


@pytest.mark.django_db(transaction=True)
def test_initial_draft_is_partial_but_sharing_requires_complete_fresh_explicit_consent(demo_operator,assessment_keys):
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    base=f'/api/v1/engagements/{engagement_id}/assessment/'
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    initial=athlete.get(base,**headers).json()['sections'][0]
    private={'goal':'Synthetic replacement goal'}
    saved=athlete.put(base+'INITIAL/draft/',{'schema_version':1,'payload':private},HTTP_IF_MATCH='0',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert saved.status_code==200
    share={'draft_revision':1,'expected_revision':1,'attachment_ids':[],'consent':{'confirmed':True,'notice_version':1,'scope':'INITIAL'}}
    assert athlete.post(base+'INITIAL/share/',share,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==400
    assert coach.get(base,**coach_headers).json()['sections'][0]['payload']==initial['payload']
    replacement={**initial['payload'],**private}
    assert athlete.put(base+'INITIAL/draft/',{'schema_version':1,'payload':replacement},HTTP_IF_MATCH='1',
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==200
    share['draft_revision']=2
    share['consent']['confirmed']=False
    assert athlete.post(base+'INITIAL/share/',share,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==400
    share['consent']['confirmed']=True
    key=str(uuid4())
    shared=athlete.post(base+'INITIAL/share/',share,HTTP_IDEMPOTENCY_KEY=key,**args)
    assert shared.status_code==200 and shared.json()['shared_revision']==2
    assert athlete.post(base+'INITIAL/share/',share,HTTP_IDEMPOTENCY_KEY=key,**args).json()['shared_revision']==2
    assert coach.get(base,**coach_headers).json()['sections'][0]['payload']==replacement


@pytest.mark.django_db(transaction=True)
def test_draft_commands_enforce_ownership_csrf_revision_schema_and_terminal_state(demo_operator,assessment_keys):
    from apps.coaching.tests.test_profiles import coach_browser
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    base=f'/api/v1/engagements/{engagement_id}/assessment/SENSITIVE/draft/'
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IF_MATCH='0',**headers)
    data={'schema_version':1,'payload':{'injuries':'Synthetic private observation'}}
    assert athlete.put(base,data,content_type='application/json',HTTP_IF_MATCH='0',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code==403
    assert athlete.put(base,data,content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code==428
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    assert coach.put(base,data,content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IF_MATCH='0',
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).status_code==403
    other,other_csrf,other_headers,_=coach_browser()
    assert other.put(base,data,content_type='application/json',HTTP_X_CSRFTOKEN=other_csrf,HTTP_IF_MATCH='0',
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**other_headers).status_code==403
    for payload in [{'food_allergies':'Not a training field'},{'blood_type':'O+'},{'injuries':'bad\x00text'},{'injuries':1}]:
        assert athlete.put(base,{'schema_version':1,'payload':payload},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==400
    key=str(uuid4())
    assert athlete.put(base,data,HTTP_IDEMPOTENCY_KEY=key,**args).status_code==200
    assert athlete.put(base,data,HTTP_IDEMPOTENCY_KEY=key,**args).json()['draft_revision']==1
    assert athlete.put(base,data,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==409
    closed=athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':2,'reason_code':'USER_REASON'},
        content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert closed.status_code==200
    assert athlete.put(base,data,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**{**args,'HTTP_IF_MATCH':'1'}).status_code==409


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('age',[17,17.0,1.7e1])
def test_underage_active_draft_declaration_closes_and_refunds_without_changing_phase1_account(age,demo_operator,assessment_keys):
    from apps.accounts.models import User
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    result=athlete.put(f'/api/v1/engagements/{engagement_id}/assessment/INITIAL/draft/',
        {'schema_version':1,'payload':{'age_years':age}},content_type='application/json',HTTP_X_CSRFTOKEN=csrf,
        HTTP_IF_MATCH='0',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert result.status_code==403 and result.json()['code']=='UNDERAGE_PARTICIPATION'
    detail=athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()
    assert detail['effective_state']=='CANCELLED' and detail['closure_reason']=='UNDERAGE_DISCOVERED'
    assert detail['financial']['held_irr']=='0' and detail['financial']['refund_due_irr']=='1000000'
    owner=athlete.get('/api/v1/me/',**headers)
    assert owner.status_code==200 and User.objects.get(pk=owner.json()['id']).is_active


@pytest.mark.django_db(transaction=True)
def test_current_privacy_metadata_exports_revoked_versions_and_closure_without_content(demo_operator,assessment_keys):
    import json
    from apps.assessments.privacy import current_privacy_metadata
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    snapshot=current_privacy_metadata()
    assert snapshot['environment']=='synthetic-request-test'
    assert any(row['id']==engagement_id and row['state']=='ACTIVE' for row in snapshot['engagements'])
    athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':2,'reason_code':'USER_REASON'},
        content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    snapshot=current_privacy_metadata()
    assert any(row['id']==engagement_id and row['state']=='CANCELLED' for row in snapshot['engagements'])
    assert snapshot['consents'][0]['revoked_at'] is not None
    encoded=json.dumps(snapshot)
    assert 'Synthetic fitness goal' not in encoded and 'ciphertext' not in encoded and 'draft_payload' not in encoded
    assert all(row['access_epoch']>0 for row in snapshot['sections'])


@pytest.mark.django_db(transaction=True)
def test_simultaneous_draft_updates_preserve_one_current_revision(demo_operator,assessment_keys):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from tests.test_security import gateway_client
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    second=gateway_client();second.cookies=athlete.cookies.copy();ready=Barrier(2)
    def save(pair):
        client,text=pair
        try:
            ready.wait(timeout=4)
            return client.put(f'/api/v1/engagements/{engagement_id}/assessment/SENSITIVE/draft/',
                {'schema_version':1,'payload':{'injuries':text}},content_type='application/json',HTTP_X_CSRFTOKEN=csrf,
                HTTP_IF_MATCH='0',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code
        finally:connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses=list(pool.map(save,[(athlete,'Synthetic concurrent A'),(second,'Synthetic concurrent B')]))
    assert sorted(statuses)==[200,409]
    owner=athlete.get(f'/api/v1/engagements/{engagement_id}/assessment/',**headers).json()
    current=next(s for s in owner['sections'] if s['kind']=='SENSITIVE')
    assert current['draft_revision']==1 and current['draft_payload']['injuries'] in ['Synthetic concurrent A','Synthetic concurrent B']
    assert all(s['kind']!='SENSITIVE' for s in coach.get(f'/api/v1/engagements/{engagement_id}/assessment/',**coach_headers).json()['sections'])


@pytest.mark.django_db(transaction=True)
def test_sharing_retained_underage_draft_cannot_publish_or_leave_paid_service_active(demo_operator,assessment_keys):
    # Controlled prior-draft fixture: current saving already detects underage.
    # Sharing must independently revalidate retained data, not trust its origin.
    from apps.assessments.models import AssessmentSection
    from apps.assessments.encryption import configured_cipher,ContentContext
    from apps.assessments.schemas import initial_schema
    from apps.engagements.commands import domain_transaction
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    base=f'/api/v1/engagements/{engagement_id}/assessment/'
    payload=athlete.get(base,**headers).json()['sections'][0]['payload'];payload['age_years']=17.0
    cipher=configured_cipher()
    with domain_transaction():
        section=AssessmentSection.objects.get(engagement_id=engagement_id,kind='INITIAL')
        section.draft_revision=1
        section.draft_payload=cipher.encrypt_json(payload,schema=initial_schema('TRAINING'),
            context=ContentContext(section.engagement_id,section.pk,'INITIAL',1))
        section.save(update_fields=['draft_payload','draft_revision'])
    result=athlete.post(base+'INITIAL/share/',{'draft_revision':1,'expected_revision':1,'attachment_ids':[],
        'consent':{'confirmed':True,'notice_version':1,'scope':'INITIAL'}},content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
    assert result.status_code==403 and result.json()['code']=='UNDERAGE_PARTICIPATION'
    detail=athlete.get(f'/api/v1/engagements/{engagement_id}/',**headers).json()
    assert detail['effective_state']=='CANCELLED' and detail['financial']['refund_due_irr']=='1000000'


@pytest.mark.django_db(transaction=True)
def test_unrelated_athlete_cannot_read_or_mutate_current_sections_or_consent(demo_operator,assessment_keys):
    from apps.engagements.tests.test_requests import request_scenario
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    other,other_csrf,other_headers,_,_,_=request_scenario()
    base=f'/api/v1/engagements/{engagement_id}/assessment/'
    assert other.get(base,**other_headers).status_code==404
    assert other.put(base+'SENSITIVE/draft/',{'schema_version':1,'payload':{}},content_type='application/json',
        HTTP_X_CSRFTOKEN=other_csrf,HTTP_IF_MATCH='0',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**other_headers).status_code==404
    assert other.post(base+'SENSITIVE/share/',{'draft_revision':1,'expected_revision':0,'attachment_ids':[],
        'consent':{'confirmed':True,'notice_version':1,'scope':'SENSITIVE'}},content_type='application/json',
        HTTP_X_CSRFTOKEN=other_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**other_headers).status_code==404
    assert other.post(base+'SENSITIVE/withdraw-consent/',{'consent_id':str(uuid4()),'expected_revision':1},
        content_type='application/json',HTTP_X_CSRFTOKEN=other_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**other_headers).status_code==404


@pytest.mark.django_db(transaction=True)
def test_unpaid_initial_review_is_fixed_and_sensitive_draft_is_unavailable(demo_operator,assessment_keys):
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    base=f'/api/v1/engagements/{engagement_id}/assessment/'
    for kind in ['INITIAL','SENSITIVE']:
        assert athlete.put(base+kind+'/draft/',{'schema_version':1,'payload':{}},content_type='application/json',
            HTTP_X_CSRFTOKEN=csrf,HTTP_IF_MATCH='0',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).status_code==409
    assert coach.get(base,**coach_headers).json()['sections'][0]['payload']['goal']=='Synthetic fitness goal'


@pytest.mark.django_db(transaction=True)
def test_closed_owner_retains_never_shared_sensitive_draft_until_retention_cutoff(demo_operator,assessment_keys):
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    base=f'/api/v1/engagements/{engagement_id}/assessment/'
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    assert athlete.put(base+'SENSITIVE/draft/',{'schema_version':1,'payload':{'injuries':'Synthetic retained private draft'}},
        HTTP_IF_MATCH='0',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==200
    assert athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':2,'reason_code':'USER_REASON'},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==200
    owner=athlete.get(base,**headers)
    assert owner.status_code==200
    retained=next((s for s in owner.json()['sections'] if s['kind']=='SENSITIVE'),None)
    assert retained is not None and retained['draft_payload']=={'injuries':'Synthetic retained private draft'}
    assert retained['consent'] is None
    assert coach.get(base,**coach_headers).status_code==403


@pytest.mark.django_db(transaction=True)
def test_nutrition_allergies_share_and_empty_optional_replacement_preserve_active_service(demo_operator,assessment_keys):
    from apps.engagements.tests.test_requests import request_scenario
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    package=coach.post('/api/v1/coach/packages/',{'title':'Synthetic nutrition package','description':'Synthetic nutrition terms',
        'service_type':'NUTRITION','duration_days':14,'price_toman':'100000','revision_count':1,'is_available':True},
        content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).json()
    offering=coach.get('/api/v1/coach/professional-profile/',**coach_headers).json()
    body.update(package_id=package['id'],package_revision=package['revision'],offering_revision=offering['revision'])
    for field in ['training_location','equipment','available_days']:body['initial_assessment'].pop(field)
    body['initial_assessment']['activity_level']='MODERATE'
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    requested=athlete.post('/api/v1/athlete/engagements/',body,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert requested.status_code==201
    engagement_id=requested.json()['id'];root=f'/api/v1/engagements/{engagement_id}/'
    assert coach.post(root+'accept/',{'expected_revision':0},content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers).status_code==200
    attempt=athlete.post(root+'payment-attempts/',{},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    assert athlete.post(attempt['mock_action_url'],{'scenario':'SUCCESS'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==200
    for revision,payload in [(0,{'food_allergies':'Synthetic non-identifying allergy'}),(1,{})]:
        assert athlete.put(root+'assessment/SENSITIVE/draft/',{'schema_version':1,'payload':payload},HTTP_IF_MATCH=str(revision),
            HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==200
        shared=athlete.post(root+'assessment/SENSITIVE/share/',{'draft_revision':revision+1,'expected_revision':revision,
            'attachment_ids':[],'consent':{'confirmed':True,'notice_version':1,'scope':'SENSITIVE'}},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
        assert shared.status_code==200
        visible=coach.get(root+'assessment/',**coach_headers).json()['sections']
        assert next(s for s in visible if s['kind']=='SENSITIVE')['payload']==payload
    detail=athlete.get(root,**headers).json()
    assert detail['effective_state']=='ACTIVE' and detail['financial']['held_irr']=='1000000'
