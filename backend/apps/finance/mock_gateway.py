"""Local academic provider facts, committed outside business transactions.

This shares application DB authority (CP2-01); it is not a production trust
boundary. No browser/Admin model CRUD. All Mock rows restore with that DB.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
import re
from uuid import UUID

from django.db import connection, transaction

from apps.engagements.commands import database_now
from .models import MockTransaction


# Synthetic provider latency only; never an engagement/payment deadline.
DEFAULT_PENDING_SECONDS=5
SCENARIO_STATUS={'SUCCESS':'SUCCESS','FAILURE':'FAILED','CANCEL':'CANCELLED','PENDING':'PENDING'}


class MockGatewayError(Exception):
    def __init__(self,code):
        self.code=code
        super().__init__(code)


@dataclass(frozen=True)
class ProviderObservation:
    transaction_id:UUID
    kind:str
    merchant_request_key:str
    invoice_reference:UUID
    amount_irr:int
    currency:str
    status:str
    parent_charge_id:UUID|None
    confirmed_at:datetime|None


def _outside_business_transaction():
    if connection.in_atomic_block:
        raise RuntimeError('Mock adapter must run outside the business transaction')


def _observation(row):
    return ProviderObservation(row.pk,row.kind,row.merchant_request_key,row.invoice_reference,
        row.amount_irr,row.currency,row.status,row.parent_charge_id,row.confirmed_at)


def start_charge(*,merchant_request_key,invoice_reference,amount_irr,scenario='SUCCESS',pending_seconds=DEFAULT_PENDING_SECONDS):
    _outside_business_transaction()
    try:invoice_reference=UUID(str(invoice_reference))
    except (ValueError,TypeError,AttributeError):raise MockGatewayError('INVALID_MOCK_REQUEST') from None
    if (not isinstance(merchant_request_key,str) or not re.fullmatch(r'[A-Za-z0-9:_-]{1,100}',merchant_request_key)
            or type(amount_irr) is not int or not 0<amount_irr<=9223372036854775807):
        raise MockGatewayError('INVALID_MOCK_REQUEST')
    if (not isinstance(scenario,str) or scenario not in SCENARIO_STATUS or
            type(pending_seconds) is not int or not 0<=pending_seconds<=86400):
        raise MockGatewayError('INVALID_MOCK_REQUEST')
    with transaction.atomic():
        now=database_now()
        row,_=MockTransaction.objects.select_for_update().get_or_create(kind='CHARGE',
            merchant_request_key=merchant_request_key,defaults={'invoice_reference':invoice_reference,
                'amount_irr':amount_irr,'status':SCENARIO_STATUS[scenario],'scenario':scenario,
                'confirmed_at':now if scenario=='SUCCESS' else None,
                'resolve_after':now+timedelta(seconds=pending_seconds) if scenario=='PENDING' else None})
        if (row.invoice_reference!=invoice_reference or row.amount_irr!=amount_irr or row.currency!='IRR'
                or row.scenario!=scenario):
            raise MockGatewayError('MOCK_IDEMPOTENCY_CONFLICT')
        return _observation(row)


def _provider_lookup(transaction_id,merchant_request_key):
    if (transaction_id is None)==(merchant_request_key is None):raise MockGatewayError('INVALID_MOCK_REQUEST')
    if merchant_request_key is not None:
        if not isinstance(merchant_request_key,str) or not re.fullmatch(r'[A-Za-z0-9:_-]{1,100}',merchant_request_key):
            raise MockGatewayError('INVALID_MOCK_REQUEST')
        return {'merchant_request_key':merchant_request_key}
    try:return {'pk':UUID(str(transaction_id))}
    except (ValueError,TypeError,AttributeError):raise MockGatewayError('INVALID_MOCK_REQUEST') from None


def _get_transaction(kind,transaction_id,merchant_request_key):
    _outside_business_transaction()
    lookup=_provider_lookup(transaction_id,merchant_request_key)
    with transaction.atomic():
        row=MockTransaction.objects.select_for_update().filter(kind=kind,**lookup).first()
        if row is None:raise MockGatewayError('MOCK_TRANSACTION_NOT_FOUND')
        now=database_now()
        if row.status=='PENDING' and row.resolve_after is not None and now>=row.resolve_after:
            row.status='SUCCESS';row.confirmed_at=now;row.updated_at=now
            row.save(update_fields=['status','confirmed_at','updated_at'])
        return _observation(row)


def get_charge(transaction_id=None,*,merchant_request_key=None):
    return _get_transaction('CHARGE',transaction_id,merchant_request_key)


def start_refund(*,merchant_request_key,charge_transaction_id,scenario='SUCCESS',pending_seconds=DEFAULT_PENDING_SECONDS):
    _outside_business_transaction()
    if not isinstance(merchant_request_key,str) or not re.fullmatch(r'[A-Za-z0-9:_-]{1,100}',merchant_request_key):
        raise MockGatewayError('INVALID_MOCK_REQUEST')
    if (not isinstance(scenario,str) or scenario not in SCENARIO_STATUS or
            type(pending_seconds) is not int or not 0<=pending_seconds<=86400):
        raise MockGatewayError('INVALID_MOCK_REQUEST')
    with transaction.atomic():
        charge=MockTransaction.objects.select_for_update().filter(pk=charge_transaction_id,kind='CHARGE',status='SUCCESS').first()
        if charge is None:raise MockGatewayError('MOCK_CHARGE_NOT_CONFIRMED')
        row=MockTransaction.objects.filter(kind='REFUND',parent_charge=charge).first()
        if row is not None:
            if row.merchant_request_key!=merchant_request_key or row.scenario!=scenario:
                raise MockGatewayError('MOCK_IDEMPOTENCY_CONFLICT')
            return _observation(row)
        now=database_now()
        row=MockTransaction.objects.create(kind='REFUND',merchant_request_key=merchant_request_key,
            parent_charge=charge,invoice_reference=charge.invoice_reference,amount_irr=charge.amount_irr,
            currency=charge.currency,status=SCENARIO_STATUS[scenario],scenario=scenario,
            confirmed_at=now if scenario=='SUCCESS' else None,
            resolve_after=now+timedelta(seconds=pending_seconds) if scenario=='PENDING' else None)
        return _observation(row)


def get_refund(transaction_id=None,*,merchant_request_key=None):
    return _get_transaction('REFUND',transaction_id,merchant_request_key)
