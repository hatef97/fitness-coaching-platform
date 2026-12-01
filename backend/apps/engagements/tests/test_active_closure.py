from datetime import timedelta
from uuid import uuid4

import pytest

from .test_requests import request_scenario,assessment_keys,demo_operator,private_verification_configuration


def active_scenario():
    """Verified real Mock/financial fixture; public checkout is P2-013."""
    from apps.engagements.commands import domain_transaction,database_now
    from apps.engagements.models import Engagement
    from apps.finance.models import Invoice,PaymentAttempt
    from apps.finance.mock_gateway import start_charge
    from apps.finance.services import reconcile_mock_charge
    athlete,csrf,headers,coach,coach_headers,body=request_scenario()
    submitted=athlete.post('/api/v1/athlete/engagements/',body,content_type='application/json',
        HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers).json()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
    accepted=coach.post(f'/api/v1/engagements/{submitted["id"]}/accept/',{'expected_revision':0},
        content_type='application/json',HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers)
    assert accepted.status_code==200
    invoice=Invoice.objects.get(engagement_id=submitted['id']);attempt_id=uuid4()
    with domain_transaction():
        attempt=PaymentAttempt.objects.create(id=attempt_id,invoice=invoice,request_key=uuid4(),provider_request_key='charge:'+str(attempt_id))
    charge=start_charge(merchant_request_key=attempt.provider_request_key,invoice_reference=invoice.pk,amount_irr=invoice.amount_irr)
    reconcile_mock_charge(invoice_id=invoice.pk,provider_transaction_id=charge.transaction_id,attempt_id=attempt.pk)
    with domain_transaction():
        engagement=Engagement.objects.select_for_update().get(pk=submitted['id']);now=database_now()
        engagement.state='ACTIVE';engagement.activated_at=now;engagement.ends_at=now+timedelta(days=engagement.duration_days)
        engagement.version+=1
        engagement.save(update_fields=['state','activated_at','ends_at','version'])
    return athlete,csrf,headers,coach,coach_headers,submitted['id']


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('actor',['ATHLETE','COACH'])
def test_active_cancellation_closes_access_and_capacity_before_actual_refund(actor,demo_operator,assessment_keys):
    from apps.finance.models import RefundObligation
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    client,auth=(athlete,headers) if actor=='ATHLETE' else (coach,coach_headers)
    token=client.get('/api/v1/auth/csrf/').json()['csrfToken'];key=str(uuid4())
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=token,HTTP_IDEMPOTENCY_KEY=key,**auth)
    body={'expected_revision':2,'reason_code':'USER_REASON'}
    response=client.post(f'/api/v1/engagements/{engagement_id}/cancel/',body,**args)
    assert response.status_code==200
    result=response.json()
    assert result['effective_state']=='CANCELLED' and result['closure_reason']=='PARTY_CANCELLATION'
    assert result['financial']['held_irr']=='0' and result['financial']['refund_due_irr']=='1000000'
    assert result['financial']['refunded_irr']=='0' and result['financial']['refund_status']=='PENDING'
    assert RefundObligation.objects.get(invoice__engagement_id=engagement_id).state=='PENDING'
    assert coach.get('/api/v1/coach/capacity/',**coach_headers).json()['occupied']==0
    assert coach.get(f'/api/v1/engagements/{engagement_id}/assessment/',**coach_headers).status_code==403
    assert athlete.get(f'/api/v1/engagements/{engagement_id}/assessment/',**headers).status_code==200
    assert client.post(f'/api/v1/engagements/{engagement_id}/cancel/',body,**args).status_code==200
    assert RefundObligation.objects.filter(invoice__engagement_id=engagement_id).count()==1


@pytest.mark.django_db(transaction=True)
def test_paid_domain_closure_records_full_refund_before_commit(demo_operator,assessment_keys):
    from apps.engagements.commands import domain_transaction,database_now
    from apps.engagements.models import Engagement
    from apps.engagements.services import close_engagement
    from apps.finance.services import financial_summary
    *_,engagement_id=active_scenario()
    with domain_transaction():
        engagement=Engagement.objects.select_for_update().get(pk=engagement_id)
        close_engagement(engagement,state='CANCELLED',reason='PARTY_CANCELLATION',closed_at=database_now())
    assert financial_summary(engagement)['refund_due_irr']=='1000000'


def age_synthetic_active_term(engagement_id):
    """Age only a disposable test history; real policy/DB clocks stay unchanged."""
    from django.db import connection,transaction
    from apps.engagements.commands import database_now
    assert connection.settings_dict['NAME']=='test_fcp_identity'
    due=database_now()-timedelta(seconds=1)
    activated=due-timedelta(days=30);accepted=activated-timedelta(hours=1)
    requested=accepted-timedelta(hours=1)
    with transaction.atomic(),connection.cursor() as cursor:
        cursor.execute('ALTER TABLE engagements_engagement DISABLE TRIGGER engagement_guard')
        cursor.execute('ALTER TABLE engagements_engagement DISABLE TRIGGER engagement_history_guard')
        cursor.execute('UPDATE engagements_engagement SET requested_at=%s,response_due_at=%s,accepted_at=%s,payment_due_at=%s,activated_at=%s,ends_at=%s WHERE id=%s',
            [requested,requested+timedelta(hours=72),accepted,accepted+timedelta(hours=48),activated,due,engagement_id])
        cursor.execute('SET CONSTRAINTS ALL IMMEDIATE')
        cursor.execute('ALTER TABLE engagements_engagement ENABLE TRIGGER engagement_history_guard')
        cursor.execute('ALTER TABLE engagements_engagement ENABLE TRIGGER engagement_guard')
    return due


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('trigger',['WORKER','LATE_CANCEL','CAPACITY_UPDATE'])
def test_ended_active_term_is_unfulfilled_with_full_debt_and_no_success(trigger,demo_operator,assessment_keys):
    from apps.engagements.commands import database_now
    from apps.engagements.models import Engagement
    from apps.engagements.services import materialize_expiration
    from apps.finance.services import financial_summary
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    due=age_synthetic_active_term(engagement_id)
    assert coach.get(f'/api/v1/engagements/{engagement_id}/assessment/',**coach_headers).status_code==403
    if trigger=='WORKER':
        assert materialize_expiration(engagement_id) is True
    elif trigger=='LATE_CANCEL':
        reply=athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':2,'reason_code':'USER_REASON'},
            content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert reply.status_code==409
    else:
        capacity=coach.get('/api/v1/coach/capacity/',**coach_headers).json()
        coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken']
        reply=coach.patch('/api/v1/coach/capacity/',{'limit':0},
            content_type='application/json',HTTP_IF_MATCH=f'"{capacity["revision"]}"',
            HTTP_X_CSRFTOKEN=coach_csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**coach_headers)
        assert reply.status_code==200
    engagement=Engagement.objects.get(pk=engagement_id)
    assert engagement.state=='UNFULFILLED' and engagement.closure_reason=='TERM_UNFULFILLED' and engagement.closed_at==due
    assert financial_summary(engagement)['refund_due_irr']=='1000000'
    engagement.offering.refresh_from_db()
    assert engagement.offering.occupied_count==0 and engagement.access_epoch==1
    assert materialize_expiration(engagement_id) is True


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('loss',['ATHLETE_INACTIVE','COACH_INACTIVE','COACH_ELIGIBILITY_REVOKED','UNDERAGE_DISCOVERED'])
def test_active_participation_loss_closes_with_debt_and_never_reopens(loss,demo_operator,assessment_keys):
    from django.core.management import call_command
    from apps.accounts.models import User
    from apps.engagements.models import Engagement
    from apps.finance.models import RefundObligation
    from apps.finance.services import financial_summary
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    engagement=Engagement.objects.select_related('offering','package','athlete_profile').get(pk=engagement_id)
    if loss=='UNDERAGE_DISCOVERED':
        payload=athlete.get(f'/api/v1/engagements/{engagement_id}/assessment/',**headers).json()['sections'][0]['payload']
        payload['age_years']=17
        response=athlete.post('/api/v1/athlete/engagements/',{
            'package_id':str(engagement.package_id),'package_revision':engagement.package.revision,
            'offering_revision':engagement.offering.revision,'initial_assessment':payload,
            'consent':{'confirmed':True,'notice_version':1,'scope':'INITIAL'}},
            content_type='application/json',HTTP_X_CSRFTOKEN=csrf,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**headers)
        assert response.status_code==403 and response.json()['code']=='UNDERAGE_PARTICIPATION'
        assert athlete.get('/api/v1/me/',**headers).status_code==200
    elif loss=='COACH_ELIGIBILITY_REVOKED':
        user_id=coach.get('/api/v1/me/',**coach_headers).json()['id']
        call_command('provision_phase2_demo_coach',user_id=user_id,operator_id='synthetic-operator',confirm_synthetic=True,revoke=True)
    else:
        client,auth=(athlete,headers) if loss=='ATHLETE_INACTIVE' else (coach,coach_headers)
        user_id=client.get('/api/v1/me/',**auth).json()['id']
        User.objects.filter(pk=user_id).update(is_active=False)
        User.objects.filter(pk=user_id).update(is_active=True)
    engagement.refresh_from_db();engagement.offering.refresh_from_db()
    assert engagement.state=='CANCELLED' and engagement.closure_reason==loss
    assert engagement.offering.occupied_count==0
    assert financial_summary(engagement)['refund_due_irr']=='1000000'
    assert RefundObligation.objects.get(invoice__engagement=engagement).state=='PENDING'
    assert coach.get(f'/api/v1/engagements/{engagement_id}/assessment/',**coach_headers).status_code==403
    if loss=='COACH_ELIGIBILITY_REVOKED':
        call_command('provision_phase2_demo_coach',user_id=user_id,operator_id='synthetic-operator',confirm_synthetic=True)
    engagement.refresh_from_db()
    assert engagement.state=='CANCELLED' and engagement.version==3


@pytest.mark.django_db(transaction=True)
def test_essential_consent_withdrawal_requires_acknowledgement_and_closes_paid_service(demo_operator,assessment_keys):
    from apps.finance.models import RefundObligation
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    section=athlete.get(f'/api/v1/engagements/{engagement_id}/assessment/',**headers).json()['sections'][0]
    path=f'/api/v1/engagements/{engagement_id}/assessment/INITIAL/withdraw-consent/'
    body={'consent_id':section['consent']['id'],'expected_revision':section['shared_revision'],'acknowledge_closure':False}
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    denied=athlete.post(path,body,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args)
    assert denied.status_code==400
    assert coach.get(f'/api/v1/engagements/{engagement_id}/assessment/',**coach_headers).status_code==200
    body['acknowledge_closure']=True;key=str(uuid4())
    result=athlete.post(path,body,HTTP_IDEMPOTENCY_KEY=key,**args)
    assert result.status_code==200
    assert result.json()['engagement']['closure_reason']=='ESSENTIAL_CONSENT_WITHDRAWN'
    assert result.json()['engagement']['financial']['refund_status']=='PENDING'
    assert coach.get(f'/api/v1/engagements/{engagement_id}/assessment/',**coach_headers).status_code==403
    assert athlete.get(f'/api/v1/engagements/{engagement_id}/assessment/',**headers).json()['sections'][0]['payload']==section['payload']
    assert RefundObligation.objects.get(invoice__engagement_id=engagement_id).state=='PENDING'
    assert athlete.post(path,body,HTTP_IDEMPOTENCY_KEY=key,**args).status_code==200


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('denial',['COACH','OTHER_ATHLETE','NO_CSRF','FOREIGN_CONSENT','STALE_REVISION','FORGED_OWNER'])
def test_initial_consent_withdrawal_denies_unauthorized_or_stale_commands(denial,demo_operator,assessment_keys):
    from apps.engagements.models import Engagement
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    section=athlete.get(f'/api/v1/engagements/{engagement_id}/assessment/',**headers).json()['sections'][0]
    body={'consent_id':section['consent']['id'],'expected_revision':1,'acknowledge_closure':True}
    client,auth=athlete,headers;expected=403
    if denial=='COACH':client,auth=coach,coach_headers
    elif denial=='OTHER_ATHLETE':client,_,auth,*_=request_scenario();expected=404
    elif denial=='FOREIGN_CONSENT':body['consent_id']=str(uuid4());expected=404
    elif denial=='STALE_REVISION':body['expected_revision']=2;expected=409
    elif denial=='FORGED_OWNER':body['owner_id']=str(uuid4());expected=400
    token=client.get('/api/v1/auth/csrf/').json()['csrfToken']
    args=dict(content_type='application/json',HTTP_IDEMPOTENCY_KEY=str(uuid4()),**auth)
    if denial!='NO_CSRF':args['HTTP_X_CSRFTOKEN']=token
    result=client.post(f'/api/v1/engagements/{engagement_id}/assessment/INITIAL/withdraw-consent/',body,**args)
    assert result.status_code==expected
    assert Engagement.objects.get(pk=engagement_id).state=='ACTIVE'
    assert coach.get(f'/api/v1/engagements/{engagement_id}/assessment/',**coach_headers).status_code==200


@pytest.mark.django_db(transaction=True)
def test_simultaneous_party_cancellations_release_and_owe_money_once(demo_operator,assessment_keys):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from apps.finance.models import RefundObligation,LedgerPosting
    from apps.engagements.models import Engagement
    athlete,csrf,headers,coach,coach_headers,engagement_id=active_scenario()
    coach_csrf=coach.get('/api/v1/auth/csrf/').json()['csrfToken'];ready=Barrier(2)
    def cancel(args):
        client,token,auth=args
        try:
            ready.wait(timeout=4)
            return client.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':2,'reason_code':'USER_REASON'},
                content_type='application/json',HTTP_X_CSRFTOKEN=token,HTTP_IDEMPOTENCY_KEY=str(uuid4()),**auth).status_code
        finally:connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses=list(pool.map(cancel,[(athlete,csrf,headers),(coach,coach_csrf,coach_headers)]))
    assert sorted(statuses)==[200,409]
    assert RefundObligation.objects.filter(invoice__engagement_id=engagement_id).count()==1
    assert LedgerPosting.objects.filter(invoice__engagement_id=engagement_id,kind='HOLD_TO_REFUND_DUE').count()==1
    engagement=Engagement.objects.get(pk=engagement_id)
    assert engagement.version==3 and engagement.offering.occupied_count==0


@pytest.mark.django_db(transaction=True)
def test_financial_closure_helper_cannot_refund_an_open_engagement(demo_operator,assessment_keys):
    from django.db import connection,IntegrityError
    from apps.engagements.commands import domain_transaction
    from apps.engagements.models import Engagement
    from apps.finance.services import financial_summary
    *_,engagement_id=active_scenario()
    with pytest.raises(IntegrityError,match='requires terminal'),domain_transaction(),connection.cursor() as cursor:
        cursor.execute('SELECT public.fcp_close_financial_obligations(%s)',[engagement_id])
    assert financial_summary(Engagement.objects.get(pk=engagement_id))['held_irr']=='1000000'
