"""Internal pipe for the local operator; capture output is never a public log."""
import base64
import json
from django.core.management.base import BaseCommand,CommandError
from django.db import connection

from apps.assessments.backups import BackupUnavailable,canonical_json
from apps.assessments.backup_capture import capture_checkpoint_state
from apps.assessments.privacy import current_privacy_metadata
from apps.assessments.privacy_manifests import export_current_manifest
from apps.assessments.recovery import require_environment


class Command(BaseCommand):
    help='Internal quiescent checkpoint pipe. Use scripts/phase2-backups.py; do not log/redirect raw output.'

    def add_arguments(self,parser):
        parser.add_argument('--environment',required=True)
        parser.add_argument('--mode',choices=['capture','manifest','witness'],required=True)
        parser.add_argument('--target-environment')
        parser.add_argument('--checkpoint-id')
        parser.add_argument('--checkpoint-digest')

    def handle(self,*args,**options):
        try:
            require_environment(options['environment'])
            # This delivered profile is synthetic and exact, not an invitation
            # to operate on any database selected with an environment override.
            if connection.settings_dict['NAME']!='fcp_phase2_test' or connection.settings_dict['HOST']!='postgres_test':raise BackupUnavailable()
            with connection.cursor() as cursor:
                cursor.execute('SELECT count(*) FROM pg_stat_activity WHERE datname=current_database() AND pid<>pg_backend_pid()')
                if cursor.fetchone()[0]:raise BackupUnavailable()
            if options['mode']=='capture':
                result=capture_checkpoint_state(environment=options['environment'])
                result['objects']={key:base64.b64encode(body).decode('ascii') for key,body in result['objects'].items()}
            elif options['mode']=='manifest':
                result=export_current_manifest(checkpoint_id=options['checkpoint_id'],checkpoint_digest=options['checkpoint_digest'],
                    target_environment=options['target_environment'])
            else:result=current_privacy_metadata()
            self.stdout.write(canonical_json(result).decode('ascii'))
        except (BackupUnavailable,ValueError,KeyError,TypeError):raise CommandError('CHECKPOINT_OBSERVATION_UNAVAILABLE') from None
