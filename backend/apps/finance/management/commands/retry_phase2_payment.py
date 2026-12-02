import json
from uuid import UUID

from django.core.management.base import BaseCommand,CommandError

from apps.finance.models import PaymentAttempt,MockTransaction
from apps.finance.reconciliation import retry_blocked_payment,retry_blocked_independent_charge


class Command(BaseCommand):
    help='Requeue existing blocked payment verification after diagnosis; never mark an invoice paid.'

    def add_arguments(self,parser):
        target=parser.add_mutually_exclusive_group(required=True)
        target.add_argument('--attempt-id')
        target.add_argument('--provider-charge-id')

    def handle(self,*args,**options):
        key='attempt_id' if options['attempt_id'] else 'provider_charge_id'
        try:resource_id=UUID(options[key])
        except (ValueError,TypeError,AttributeError):raise CommandError('Invalid payment verification identifier') from None
        try:scheduled=retry_blocked_payment(resource_id) if key=='attempt_id' else retry_blocked_independent_charge(resource_id)
        except (PaymentAttempt.DoesNotExist,MockTransaction.DoesNotExist):raise CommandError('Payment verification resource not found') from None
        self.stdout.write(json.dumps({key:str(resource_id),'retry_scheduled':scheduled}))
