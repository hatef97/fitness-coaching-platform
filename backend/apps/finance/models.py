import uuid

from django.db import models
from django.db.models.functions import Mod, Now
from django.db.models.lookups import Exact


class Invoice(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    engagement=models.OneToOneField('engagements.Engagement',on_delete=models.PROTECT,related_name='invoice')
    amount_irr=models.BigIntegerField()
    currency=models.CharField(max_length=3,default='IRR',db_default='IRR')
    primary_charge_event=models.OneToOneField('ProviderEvent',null=True,on_delete=models.PROTECT,related_name='primary_invoice')
    created_at=models.DateTimeField(default=Now,db_default=Now())

    class Meta:
        permissions=[('view_financial_records','Can view Phase2 financial records')]
        constraints=[models.CheckConstraint(condition=models.Q(amount_irr__gt=0)&Exact(Mod('amount_irr',10),models.Value(0)),name='invoice_whole_toman_amount'),
            models.CheckConstraint(condition=models.Q(currency='IRR'),name='invoice_currency_irr')]


class MockTransaction(models.Model):
    class Kind(models.TextChoices):
        CHARGE='CHARGE'
        REFUND='REFUND'

    class Status(models.TextChoices):
        PENDING='PENDING'
        SUCCESS='SUCCESS'
        FAILED='FAILED'
        CANCELLED='CANCELLED'

    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    kind=models.CharField(max_length=8,choices=Kind.choices)
    merchant_request_key=models.CharField(max_length=100)
    invoice_reference=models.UUIDField()  # Intentionally no business-transaction FK.
    parent_charge=models.ForeignKey('self',null=True,on_delete=models.PROTECT,related_name='refund_transactions')
    amount_irr=models.BigIntegerField()
    currency=models.CharField(max_length=3,default='IRR',db_default='IRR')
    status=models.CharField(max_length=16,choices=Status.choices,default=Status.PENDING)
    scenario=models.CharField(max_length=32,default='SUCCESS')
    resolve_after=models.DateTimeField(null=True)
    confirmed_at=models.DateTimeField(null=True)
    created_at=models.DateTimeField(default=Now,db_default=Now())
    updated_at=models.DateTimeField(default=Now,db_default=Now())

    class Meta:
        constraints=[
            models.UniqueConstraint(fields=['kind','merchant_request_key'],name='mock_kind_merchant_key_unique'),
            models.UniqueConstraint(fields=['parent_charge'],condition=models.Q(kind='REFUND'),name='mock_one_refund_per_charge'),
            models.CheckConstraint(condition=models.Q(amount_irr__gt=0,currency='IRR'),name='mock_positive_irr_amount'),
            models.CheckConstraint(condition=models.Q(kind__in=['CHARGE','REFUND']),name='mock_kind_valid'),
            models.CheckConstraint(condition=models.Q(status__in=['PENDING','SUCCESS','FAILED','CANCELLED']),name='mock_status_valid'),
            models.CheckConstraint(condition=models.Q(kind='CHARGE',parent_charge__isnull=True)|
                models.Q(kind='REFUND',parent_charge__isnull=False),name='mock_parent_kind_coherent'),
            models.CheckConstraint(condition=models.Q(status='SUCCESS',confirmed_at__isnull=False)|
                (~models.Q(status='SUCCESS')&models.Q(confirmed_at__isnull=True)),name='mock_confirmation_coherent'),
        ]
        indexes=[models.Index(fields=['invoice_reference','created_at','id'],name='mock_invoice_history_idx'),
            models.Index(fields=['status','resolve_after','id'],name='mock_pending_resolution_idx')]


class PaymentAttempt(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    invoice=models.ForeignKey(Invoice,on_delete=models.PROTECT,related_name='payment_attempts')
    request_key=models.UUIDField()
    provider_request_key=models.CharField(max_length=100,unique=True)
    status=models.CharField(max_length=24,default='CREATED',choices=[(s,s) for s in ['CREATED','PENDING','FAILED','CANCELLED','CONFIRMED']])
    provider_charge_id=models.UUIDField(null=True)
    mock_scenario=models.CharField(max_length=16,null=True,choices=[(s,s) for s in ['SUCCESS','FAILURE','CANCEL','PENDING']])
    last_checked_at=models.DateTimeField(null=True)
    next_check_at=models.DateTimeField(null=True)
    created_at=models.DateTimeField(default=Now,db_default=Now())
    updated_at=models.DateTimeField(default=Now,db_default=Now())

    class Meta:
        constraints=[models.UniqueConstraint(fields=['invoice','request_key'],name='attempt_invoice_request_unique'),
            models.UniqueConstraint(fields=['invoice'],condition=models.Q(status__in=['CREATED','PENDING']),name='attempt_one_unresolved_invoice'),
            models.CheckConstraint(condition=models.Q(status__in=['CREATED','PENDING','FAILED','CANCELLED','CONFIRMED']),name='attempt_status_valid')]
        indexes=[models.Index(fields=['status','next_check_at','id'],name='attempt_pending_check_idx'),
            models.Index(fields=['invoice','created_at','id'],name='attempt_invoice_history_idx')]


class ProviderEvent(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    provider_transaction_id=models.UUIDField(unique=True)
    event_kind=models.CharField(max_length=24,choices=[('CHARGE_CONFIRMED','CHARGE_CONFIRMED'),('REFUND_CONFIRMED','REFUND_CONFIRMED')])
    disposition=models.CharField(max_length=16,default='NORMAL',choices=[('NORMAL','NORMAL'),('REFUND_ONLY','REFUND_ONLY')])
    invoice=models.ForeignKey(Invoice,on_delete=models.PROTECT,related_name='provider_events')
    attempt=models.ForeignKey(PaymentAttempt,null=True,on_delete=models.PROTECT,related_name='provider_events')
    charge_event=models.ForeignKey('self',null=True,on_delete=models.PROTECT,related_name='refund_events')
    amount_irr=models.BigIntegerField()
    currency=models.CharField(max_length=3,default='IRR',db_default='IRR')
    provider_confirmed_at=models.DateTimeField()
    observed_at=models.DateTimeField(default=Now,db_default=Now())

    class Meta:
        constraints=[models.CheckConstraint(condition=models.Q(amount_irr__gt=0,currency='IRR'),name='event_positive_irr_amount'),
            models.CheckConstraint(condition=models.Q(disposition__in=['NORMAL','REFUND_ONLY']),name='event_disposition_valid'),
            models.CheckConstraint(condition=models.Q(event_kind='CHARGE_CONFIRMED',charge_event__isnull=True)|
                models.Q(event_kind='REFUND_CONFIRMED',charge_event__isnull=False,disposition='NORMAL'),name='event_kind_origin_valid'),
            models.UniqueConstraint(fields=['charge_event'],condition=models.Q(event_kind='REFUND_CONFIRMED'),name='event_one_refund_per_charge')]
        indexes=[models.Index(fields=['invoice','observed_at','id'],name='event_invoice_observed_idx'),
            models.Index(fields=['charge_event','event_kind'],name='event_charge_kind_idx')]


class LedgerPosting(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    invoice=models.ForeignKey(Invoice,on_delete=models.PROTECT,related_name='postings')
    source_charge_event=models.ForeignKey(ProviderEvent,on_delete=models.PROTECT,related_name='charge_postings')
    provider_event=models.ForeignKey(ProviderEvent,null=True,on_delete=models.PROTECT,related_name='caused_postings')
    business_key=models.CharField(max_length=140,unique=True)
    kind=models.CharField(max_length=32)
    from_bucket=models.CharField(max_length=24)
    to_bucket=models.CharField(max_length=24)
    amount_irr=models.BigIntegerField()
    occurred_at=models.DateTimeField(default=Now,db_default=Now())
    closure_reference=models.UUIDField(null=True)

    class Meta:
        constraints=[models.CheckConstraint(condition=models.Q(amount_irr__gt=0),name='ledger_positive_amount'),
            models.CheckConstraint(condition=(
                models.Q(kind='CAPTURE_HOLD',from_bucket='PROVIDER_CLEARING',to_bucket='ESCROW_HELD')|
                models.Q(kind='CAPTURE_REFUND_DUE',from_bucket='PROVIDER_CLEARING',to_bucket='REFUND_DUE')|
                models.Q(kind='HOLD_TO_REFUND_DUE',from_bucket='ESCROW_HELD',to_bucket='REFUND_DUE')|
                models.Q(kind='REFUND_CONFIRMED',from_bucket='REFUND_DUE',to_bucket='PROVIDER_RETURNED')),name='ledger_allowed_transfer'),
            models.UniqueConstraint(fields=['source_charge_event'],condition=models.Q(kind__in=['CAPTURE_HOLD','CAPTURE_REFUND_DUE']),name='ledger_one_capture_per_charge'),
            models.UniqueConstraint(fields=['source_charge_event'],condition=models.Q(kind='HOLD_TO_REFUND_DUE'),name='ledger_one_move_per_charge')]
        indexes=[models.Index(fields=['invoice','occurred_at','id'],name='ledger_invoice_history_idx'),
            models.Index(fields=['source_charge_event','kind'],name='ledger_charge_kind_idx')]


class RefundObligation(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    charge_event=models.OneToOneField(ProviderEvent,on_delete=models.PROTECT,related_name='refund_obligation')
    invoice=models.ForeignKey(Invoice,on_delete=models.PROTECT,related_name='refund_obligations')
    amount_irr=models.BigIntegerField()
    provider_request_key=models.CharField(max_length=100,unique=True)
    state=models.CharField(max_length=16,default='PENDING',choices=[(s,s) for s in ['PENDING','RUNNING','CONFIRMED']])
    confirmed_event=models.OneToOneField(ProviderEvent,null=True,on_delete=models.PROTECT,related_name='confirmed_obligation')
    last_error_code=models.CharField(max_length=40,blank=True,default='')
    created_at=models.DateTimeField(default=Now,db_default=Now())
    updated_at=models.DateTimeField(default=Now,db_default=Now())

    class Meta:
        constraints=[models.CheckConstraint(condition=models.Q(amount_irr__gt=0),name='refund_positive_amount'),
            models.CheckConstraint(condition=models.Q(state__in=['PENDING','RUNNING','CONFIRMED']),name='refund_state_valid'),
            models.CheckConstraint(condition=models.Q(state='CONFIRMED',confirmed_event__isnull=False)|
                models.Q(state__in=['PENDING','RUNNING'],confirmed_event__isnull=True),name='refund_confirmation_coherent')]
        indexes=[models.Index(fields=['state','updated_at','id'],name='refund_pending_updated_idx')]
