import json
import time

from django.core.management.base import BaseCommand, CommandError

from apps.engagements.work import WorkerBusy, process_due_work, singleton_worker


class Command(BaseCommand):
    help = "Process finite Phase2 jobs with one singleton worker; no storage investigation."

    def add_arguments(self, parser):
        parser.add_argument("--once", action="store_true")
        parser.add_argument("--max-items", type=int, default=50)
        parser.add_argument("--idle-seconds", type=float, default=5)

    def handle(self, *args, **options):
        if not 1 <= options["max_items"] <= 500 or not 0.1 <= options["idle_seconds"] <= 30:
            raise CommandError("Invalid worker bounds")
        try:
            with singleton_worker() as worker:
                while True:
                    processed = process_due_work(worker, max_items=options["max_items"])
                    self.stdout.write(json.dumps({"processed": processed}))
                    if options["once"]:
                        break
                    time.sleep(options["idle_seconds"])
        except WorkerBusy as error:
            raise CommandError(str(error)) from None
