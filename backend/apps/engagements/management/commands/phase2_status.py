import json
from django.core.management.base import BaseCommand,CommandError
from django.core.serializers.json import DjangoJSONEncoder
from apps.engagements.maintenance import operational_status


class Command(BaseCommand):
    help='Read-only non-sensitive Phase2 work, storage and capacity status; no full financial audit claim.'

    def add_arguments(self,parser):
        parser.add_argument('--environment',required=True)

    def handle(self,*args,**options):
        try:result=operational_status(environment=options['environment'])
        except ValueError:raise CommandError('Exact configured data environment is required') from None
        self.stdout.write(json.dumps(result,cls=DjangoJSONEncoder))
