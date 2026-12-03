import json
from uuid import UUID

from django.core.management.base import BaseCommand,CommandError

from apps.engagements.work import singleton_worker,WorkerBusy
from apps.assessments.models import Attachment
from apps.assessments.recovery import settle_abandoned_upload,require_environment,clean_orphans,retry_storage_work
from apps.assessments.object_store import PrivateStorageUnavailable
from apps.engagements.models import WorkItem


class Command(BaseCommand):
    help='Local controlled storage maintenance; never use against existing data without covering authority.'

    def add_arguments(self,parser):
        parser.add_argument('--environment',required=True)
        action=parser.add_mutually_exclusive_group(required=True)
        action.add_argument('--settle-upload')
        action.add_argument('--clean-orphans',action='store_true')
        action.add_argument('--retry-work')
        parser.add_argument('--engagement-id')
        parser.add_argument('--limit',type=int,default=100)
        parser.add_argument('--after-key')
        parser.add_argument('--confirm-writers-stopped',action='store_true')
        parser.add_argument('--confirm-storage-quiescent',action='store_true')

    def handle(self,*args,**options):
        try:
            require_environment(options['environment'])
            if not options['retry_work'] and (not options['confirm_writers_stopped'] or not options['confirm_storage_quiescent']):
                raise ValueError('Stop all upload writers and establish storage quiescence first')
            retry_id=UUID(options['retry_work']) if options['retry_work'] else None
            file_id=UUID(options['settle_upload']) if options['settle_upload'] else None
            engagement_id=UUID(options['engagement_id']) if options['clean_orphans'] and options['engagement_id'] else None
            if file_id is None and engagement_id is None and retry_id is None:raise ValueError('Exact engagement scope is required')
            if not 1<=options['limit']<=500:raise ValueError('Invalid scan limit')
            if options['after_key']:
                if engagement_id is None or options['after_key']!=f"{options['environment']}/{engagement_id}/{UUID(options['after_key'].rsplit('/',1)[-1])}":
                    raise ValueError('Cursor must belong to the exact environment and engagement')
            with singleton_worker():
                if retry_id is not None:
                    result={'work_id':str(retry_id),'retry_scheduled':retry_storage_work(retry_id)}
                elif file_id is None:
                    result=clean_orphans(environment=options['environment'],engagement_id=engagement_id,
                        limit=options['limit'],after_key=options['after_key'])
                else:
                    verified=settle_abandoned_upload(file_id,environment=options['environment'],
                        writers_stopped=options['confirm_writers_stopped'],storage_quiescent=options['confirm_storage_quiescent'])
                    result={'file_id':str(file_id),'physical_verified':verified,'deletion_status':'VERIFIED' if verified else 'PENDING'}
        except PrivateStorageUnavailable:raise CommandError('Private storage unavailable; cleanup remains pending') from None
        except (ValueError,Attachment.DoesNotExist,WorkItem.DoesNotExist,WorkerBusy) as error:
            # Exceptions above contain only bounded operator guidance, no SDK
            # response, clinical value, usable link or secret.
            if isinstance(error,Attachment.DoesNotExist):raise CommandError('Attachment not found') from None
            if isinstance(error,WorkItem.DoesNotExist):raise CommandError('Storage work not found') from None
            raise CommandError(str(error)) from None
        self.stdout.write(json.dumps(result))
