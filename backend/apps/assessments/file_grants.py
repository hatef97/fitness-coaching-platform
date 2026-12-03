"""Short-lived application-only links; callers must authorize every request.

A valid signature alone grants no access. Rebuild the context from CURRENT
authorized database state before verification, and recheck after storage IO.
"""
from dataclasses import dataclass
from uuid import UUID

from django.core import signing
from django.views.decorators.debug import sensitive_variables

from apps.engagements.commands import CommandError

FILE_GRANT_SECONDS = 60
SALT = 'hamghadam.assessment-file.v1'


@dataclass(frozen=True)
class FileGrantContext:
    actor_id: UUID
    session_id: UUID
    attachment_id: UUID
    access_epoch: int
    shared_revision: int
    section_epoch: int = 0
    engagement_epoch: int = 0
    lifecycle_state: str = ''

    def claims(self):
        return {'actor':str(UUID(str(self.actor_id))), 'session':str(UUID(str(self.session_id))),
            'attachment':str(UUID(str(self.attachment_id))), 'epoch':self.access_epoch, 'revision':self.shared_revision,
            'section_epoch':self.section_epoch,'engagement_epoch':self.engagement_epoch,'state':self.lifecycle_state}


@sensitive_variables()
def issue_file_grant(current):
    return signing.dumps(current.claims(), salt=SALT)


@sensitive_variables()
def verify_file_grant(ticket, current):
    try:
        if not isinstance(ticket,str) or len(ticket)>2048:
            raise ValueError()
        if signing.loads(ticket, salt=SALT, max_age=FILE_GRANT_SECONDS) != current.claims():
            raise ValueError()
    except (signing.BadSignature, ValueError, TypeError):
        raise CommandError('FILE_ACCESS_ENDED',403) from None
