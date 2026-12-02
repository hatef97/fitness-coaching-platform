import pytest

from apps.admin_security.tests.test_gate import admin_context,verified_client,password_login
from apps.engagements.tests.test_requests import assessment_keys,demo_operator,private_verification_configuration
from apps.finance.tests.test_checkout import checkout_scenario


@pytest.mark.django_db(transaction=True)
def test_real_password_totp_admin_can_read_commercial_engagement_without_medical_content(admin_context,settings,demo_operator,assessment_keys):
    settings.ROOT_URLCONF='apps.finance.tests.administration_urls'
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    client,_=verified_client(admin_context)
    response=client.get(f'/admin/engagements/engagement/{engagement_id}/change/')
    assert response.status_code==200
    body=response.content.decode()
    assert engagement_id in body
    assert 'Synthetic training package' in body
    assert 'Synthetic fitness goal' not in body and 'Synthetic beginner' not in body
    assert 'name="_save"' not in body
    assert client.get('/admin/assessments/assessmentsection/').status_code==404
    assert client.get('/admin/security_audit/event/').status_code==404


@pytest.mark.django_db(transaction=True)
def test_commercial_view_requires_its_explicit_permission_after_real_mfa(admin_context,settings,demo_operator,assessment_keys):
    from django.contrib.auth.models import Permission
    settings.ROOT_URLCONF='apps.finance.tests.administration_urls'
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    user=admin_context[0];user.is_superuser=False;user.save(update_fields=['is_superuser'])
    user.user_permissions.add(Permission.objects.get(content_type__app_label='accounts',codename='view_user'))
    client,_=verified_client(admin_context)
    path=f'/admin/engagements/engagement/{engagement_id}/change/'
    assert client.get(path).status_code==403
    user.user_permissions.add(Permission.objects.get(content_type__app_label='engagements',codename='view_commercial_engagement'))
    assert client.get(path).status_code==200


@pytest.mark.django_db(transaction=True)
def test_financial_admin_reads_actual_records_without_gateway_keys_or_write_controls(admin_context,settings,demo_operator,assessment_keys):
    from uuid import uuid4
    from apps.finance.models import Invoice,PaymentAttempt,ProviderEvent,LedgerPosting,RefundObligation
    settings.ROOT_URLCONF='apps.finance.tests.administration_urls'
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    args=dict(content_type='application/json',HTTP_X_CSRFTOKEN=csrf,**headers)
    attempt=athlete.post(f'/api/v1/engagements/{engagement_id}/payment-attempts/',{},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).json()
    assert athlete.post(attempt['mock_action_url'],{'scenario':'SUCCESS'},HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==200
    assert athlete.post(f'/api/v1/engagements/{engagement_id}/cancel/',{'expected_revision':2,'reason_code':'USER_REASON'},
        HTTP_IDEMPOTENCY_KEY=str(uuid4()),**args).status_code==200
    invoice=Invoice.objects.get(engagement_id=engagement_id)
    client,_=verified_client(admin_context)
    for model in (Invoice,PaymentAttempt,ProviderEvent,LedgerPosting,RefundObligation):
        resource=model.objects.filter(invoice=invoice).first() if model!=Invoice else invoice
        response=client.get(f'/admin/finance/{model._meta.model_name}/{resource.pk}/change/')
        assert response.status_code==200
        body=response.content.decode()
        assert str(resource.pk) in body and 'name="_save"' not in body
        assert 'charge:'+attempt['id'] not in body
        before=model.objects.filter(pk=resource.pk).values().get()
        for suffix in [str(resource.pk)+'/change/',str(resource.pk)+'/delete/','add/']:
            denied=client.post('/admin/finance/'+model._meta.model_name+'/'+suffix,
                {'amount_irr':'1','status':'CONFIRMED','state':'ACTIVE'},HTTP_X_CSRFTOKEN=client.cookies['fcp_csrf'].value)
            assert denied.status_code==403
        assert model.objects.filter(pk=resource.pk).values().get()==before
    assert client.get('/admin/finance/mocktransaction/').status_code==404


@pytest.mark.django_db(transaction=True)
def test_operational_audit_exposes_only_phase2_identifiers_and_status_metadata(admin_context,settings,demo_operator,assessment_keys):
    settings.ROOT_URLCONF='apps.finance.tests.administration_urls'
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    client,_=verified_client(admin_context)
    work=client.get('/admin/engagements/workitem/')
    assert work.status_code==200
    audit=client.get('/admin/security_audit/businessauditevent/')
    assert audit.status_code==200
    assert 'ENGAGEMENT_ACCEPTED' in audit.content.decode()
    assert 'Synthetic fitness goal' not in audit.content.decode()
    assert client.get('/admin/security_audit/event/').status_code==404


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize('permission,allowed',[
    ('engagements.view_commercial_engagement',{'engagements/engagement'}),
    ('finance.view_financial_records',{'finance/invoice','finance/paymentattempt','finance/providerevent','finance/ledgerposting','finance/refundobligation'}),
    ('engagements.view_phase2_operational_audit',{'engagements/workitem','security_audit/businessauditevent'}),
])
def test_three_explicit_view_scopes_do_not_grant_each_other_or_medical_access(permission,allowed,admin_context,settings):
    from django.contrib.auth.models import Permission
    settings.ROOT_URLCONF='apps.finance.tests.administration_urls'
    user=admin_context[0];user.is_superuser=False;user.save(update_fields=['is_superuser'])
    user.user_permissions.add(Permission.objects.get(content_type__app_label='accounts',codename='view_user'),
        Permission.objects.get(content_type__app_label='finance',codename='view_invoice'))
    client,_=verified_client(admin_context)
    routes={'engagements/engagement','finance/invoice','finance/paymentattempt','finance/providerevent',
        'finance/ledgerposting','finance/refundobligation','engagements/workitem','security_audit/businessauditevent'}
    for route in routes:assert client.get('/admin/'+route+'/').status_code==403
    app,codename=permission.split('.')
    user.user_permissions.add(Permission.objects.get(content_type__app_label=app,codename=codename))
    for route in routes:assert client.get('/admin/'+route+'/').status_code==(200 if route in allowed else 403)
    for route in ['assessments/assessmentsection','assessments/consentgrant','finance/mocktransaction','security_audit/event']:
        assert client.get('/admin/'+route+'/').status_code==404


@pytest.mark.django_db(transaction=True)
def test_new_admin_views_keep_password_only_and_public_credentials_out(admin_context,settings,demo_operator,assessment_keys):
    from tests.test_security import gateway_client
    settings.ROOT_URLCONF='apps.finance.tests.administration_urls'
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    password_only=gateway_client();password_login(password_only,admin_context)
    for path in ['/admin/engagements/engagement/','/admin/finance/invoice/','/admin/engagements/workitem/',
            '/admin/security_audit/businessauditevent/',f'/admin/engagements/engagement/{engagement_id}/change/']:
        assert password_only.get(path).status_code==403
        assert athlete.get(path,**headers).status_code==403
        assert coach.get(path,**coach_headers).status_code==403


@pytest.mark.django_db(transaction=True)
def test_even_superuser_cannot_write_or_probe_hidden_private_fields(admin_context,settings,demo_operator,assessment_keys):
    from apps.engagements.models import Engagement
    from apps.finance.models import Invoice
    settings.ROOT_URLCONF='apps.finance.tests.administration_urls'
    athlete,csrf,headers,coach,coach_headers,engagement_id=checkout_scenario()
    client,_=verified_client(admin_context)
    targets=[('engagements/engagement',Engagement.objects.get(pk=engagement_id)),
        ('finance/invoice',Invoice.objects.get(engagement_id=engagement_id))]
    for route,resource in targets:
        before=type(resource).objects.filter(pk=resource.pk).values().get()
        base='/admin/'+route+'/'
        for path in [base+'add/',base+str(resource.pk)+'/change/',base+str(resource.pk)+'/delete/']:
            denied=client.post(path,{'state':'ACTIVE','amount_irr':'1','action':'delete_selected','_selected_action':str(resource.pk)},
                HTTP_X_CSRFTOKEN=client.cookies['fcp_csrf'].value)
            assert denied.status_code==403
        client.post(base,{'action':'delete_selected','_selected_action':str(resource.pk)},HTTP_X_CSRFTOKEN=client.cookies['fcp_csrf'].value)
        assert type(resource).objects.filter(pk=resource.pk).values().get()==before
    for path in ['/admin/engagements/engagement/?private_reason__isnull=False',
            '/admin/engagements/engagement/?athlete_profile__assessments__isnull=False',
            '/admin/engagements/engagement/?_to_field=private_reason',
            '/admin/finance/invoice/?engagement__private_reason__isnull=False',
            '/admin/security_audit/businessauditevent/?metadata__isnull=False',
            '/admin/security_audit/businessauditevent/?reason__isnull=False']:
        assert client.get(path).status_code==400
    assert client.get(f'/api/v1/engagements/{engagement_id}/assessment/').status_code==401
