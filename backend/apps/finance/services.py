"""Invoice-only financial projections; provider/ledger authority follows in P2-010."""
from apps.engagements.commands import database_now
from .models import Invoice


def financial_summary(engagement):
    invoice=Invoice.objects.filter(engagement=engagement).first()
    if invoice is None:return None
    # No payment creation/confirmation route exists in this increment. These
    # zero balances describe actual absence of any charge, not provider success.
    return {'invoice_id':str(invoice.pk),'invoice_amount_irr':str(invoice.amount_irr),'currency':'IRR',
        'payment_status':'UNPAID','held_irr':'0','refund_due_irr':'0','refunded_irr':'0',
        'refund_status':'NONE','confirmed_charge_count':0,'server_now':database_now()}


def invoice_projection(invoice):
    return {'id':str(invoice.pk),'engagement_id':str(invoice.engagement_id),'amount_irr':str(invoice.amount_irr),
        'amount_toman':str(invoice.amount_irr//10),'currency':invoice.currency,
        'financial':financial_summary(invoice.engagement)}
