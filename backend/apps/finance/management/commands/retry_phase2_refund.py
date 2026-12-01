import json
from uuid import UUID

from django.core.management.base import BaseCommand,CommandError

from apps.finance.models import RefundObligation
from apps.finance.refunds import retry_blocked_refund


class Command(BaseCommand):
    help='Requeue a blocked existing full-refund obligation after diagnosis; never initiate discretionary refunds.'

    def add_arguments(self,parser):
        parser.add_argument('--obligation-id',required=True)

    def handle(self,*args,**options):
        try:debt_id=UUID(options['obligation_id'])
        except (ValueError,TypeError,AttributeError):raise CommandError('Invalid refund obligation identifier') from None
        try:scheduled=retry_blocked_refund(debt_id)
        except RefundObligation.DoesNotExist:raise CommandError('Refund obligation not found') from None
        self.stdout.write(json.dumps({'obligation_id':str(debt_id),'retry_scheduled':scheduled}))
