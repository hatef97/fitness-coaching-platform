from uuid import uuid4

import pytest
from django.db import IntegrityError, transaction

from apps.accounts.services import create_public_account
from apps.security_audit.models import Event
from apps.security_audit.services import record_business_event


@pytest.mark.django_db(transaction=True)
def test_business_audit_accepts_typed_metadata_but_rejects_payload_and_sql_mutation():
    user = create_public_account("audit@example.test", "COACH")
    event = record_business_event("COACH_PROFILE_UPDATED", actor=user,
        resource_kind="coach_offering", resource_id=uuid4(), metadata={"revision": 2})
    assert event.metadata == {"revision": 2}
    assert event.reason == "Phase2 business outcome"
    with pytest.raises(ValueError):
        record_business_event("COACH_PROFILE_UPDATED", actor=user,
            resource_kind="coach_offering", resource_id=uuid4(), metadata={"medical_text": "synthetic"})
    with pytest.raises(IntegrityError), transaction.atomic():
        Event.objects.filter(pk=event.pk).update(reason="rewritten")
    with pytest.raises(IntegrityError), transaction.atomic():
        Event.objects.filter(pk=event.pk).delete()
    assert Event.objects.filter(pk=event.pk).exists()
