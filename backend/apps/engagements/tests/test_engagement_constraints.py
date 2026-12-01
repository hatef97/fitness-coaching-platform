from datetime import timedelta
from uuid import uuid4

import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone


def accept_with_invoice(request,now):
    """SQL seam fixture: the accepted state and invoice are one transaction."""
    from apps.engagements.models import Engagement
    from apps.finance.models import Invoice
    with transaction.atomic():
        Engagement.objects.filter(pk=request.pk).update(state='ACCEPTED',accepted_at=now,
            payment_due_at=now+timedelta(hours=48),version=1)
        Invoice.objects.create(engagement=request,amount_irr=request.price_irr)


@pytest.mark.django_db(transaction=True)
def test_open_triple_and_snapshots_are_preserved_and_capacity_follows_states():
    from apps.accounts.services import create_public_account
    from apps.coaching.models import CoachOffering, ServicePackage
    from apps.engagements.models import Engagement
    coach = create_public_account('capacity-coach@example.test', 'COACH')
    athlete = create_public_account('capacity-athlete@example.test', 'ATHLETE')
    offering = CoachOffering.objects.create(coach_profile=coach.coach_profile, capacity_limit=1, collaboration_conditions='Synthetic terms')
    package = ServicePackage.objects.create(offering=offering, title='Synthetic training', description='Terms',
        service_type='TRAINING', duration_days=30, price_irr=1000000)
    now = timezone.now()
    values = dict(athlete_profile=athlete.athlete_profile, offering=offering, package=package,
        service_type='TRAINING', commercial_snapshot={'title': 'Synthetic training', 'description': 'Terms',
            'collaboration_conditions': 'Synthetic terms', 'package_revision': 0},
        price_irr=1000000, duration_days=30, revision_count=0, requested_at=now,
        response_due_at=now + timedelta(hours=72))
    request = Engagement.objects.create(**values)
    offering.refresh_from_db()
    assert offering.occupied_count == 0
    with pytest.raises(IntegrityError), transaction.atomic():
        Engagement.objects.create(**values)
    with pytest.raises(IntegrityError), transaction.atomic():
        Engagement.objects.filter(pk=request.pk).update(price_irr=900000)
    accepted = timezone.now()
    accept_with_invoice(request,accepted)
    offering.refresh_from_db()
    assert offering.occupied_count == 1
    with pytest.raises(IntegrityError), transaction.atomic():
        CoachOffering.objects.filter(pk=offering.pk).update(capacity_limit=0)
    activated = timezone.now()
    # P2-010 now requires an actual verified full hold, even at the SQL seam.
    # Positive funded activation/counter coverage is in finance and P2-013.
    with pytest.raises(IntegrityError), transaction.atomic():
        Engagement.objects.filter(pk=request.pk).update(state='ACTIVE', activated_at=activated,
            ends_at=activated+timedelta(days=30), version=2)
    offering.refresh_from_db()
    assert offering.occupied_count == 1
    Engagement.objects.filter(pk=request.pk).update(state='CANCELLED', closed_at=timezone.now(),
        closure_reason='PARTY_CANCELLATION', version=2)
    offering.refresh_from_db()
    assert offering.occupied_count == 0
    with pytest.raises(IntegrityError), transaction.atomic():
        Engagement.objects.filter(pk=request.pk).update(state='REQUESTED', closed_at=None, closure_reason='', version=3)
    renewed = Engagement.objects.create(**values)
    assert renewed.pk != request.pk


def synthetic_requests():
    from apps.accounts.services import create_public_account
    from apps.coaching.models import CoachOffering, ServicePackage
    from apps.engagements.models import Engagement
    coach = create_public_account('coach-'+uuid4().hex+'@example.test', 'COACH')
    athlete = create_public_account('athlete-'+uuid4().hex+'@example.test', 'ATHLETE')
    offering = CoachOffering.objects.create(coach_profile=coach.coach_profile, capacity_limit=1)
    requests = []
    for service in ('TRAINING', 'NUTRITION'):
        package = ServicePackage.objects.create(offering=offering, title='Synthetic '+service, description='Terms',
            service_type=service, duration_days=30, price_irr=1000000)
        now = timezone.now()
        requests.append(Engagement.objects.create(athlete_profile=athlete.athlete_profile, offering=offering,
            package=package, service_type=service, price_irr=1000000, duration_days=30, revision_count=0,
            commercial_snapshot={'title': package.title, 'description': 'Terms', 'collaboration_conditions': '', 'package_revision': 0},
            requested_at=now, response_due_at=now+timedelta(hours=72)))
    return offering, requests


@pytest.mark.django_db(transaction=True)
def test_concurrent_cross_type_acceptance_occupies_only_one_last_slot():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connection, connections
    from apps.engagements.models import Engagement
    offering, requests = synthetic_requests()
    ready = Barrier(2)

    def accept(request):
        try:
            connection.ensure_connection()
            ready.wait(timeout=5)
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute('SELECT pg_advisory_xact_lock(21472,2)')
                    cursor.execute('SELECT clock_timestamp()')
                    now = cursor.fetchone()[0]
                accept_with_invoice(request,now)
            return True
        except IntegrityError:
            return False
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(accept, requests))
    assert sorted(results) == [False, True]
    offering.refresh_from_db()
    assert offering.occupied_count == 1
    assert Engagement.objects.filter(state='ACCEPTED').count() == 1
    assert Engagement.objects.filter(state='REQUESTED').count() == 1


@pytest.mark.django_db(transaction=True)
def test_unsafe_writer_rejected_without_waiting_for_gate_and_counter_cannot_be_assigned():
    from concurrent.futures import ThreadPoolExecutor
    from django.db import connection, connections, OperationalError
    from apps.coaching.models import CoachOffering
    from apps.engagements.models import Engagement
    offering, requests = synthetic_requests()

    def unsafe_writer():
        try:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute("SET LOCAL statement_timeout='2000ms'")
                now = timezone.now()
                Engagement.objects.filter(pk=requests[0].pk).update(state='ACCEPTED', accepted_at=now,
                    payment_due_at=now+timedelta(hours=48), version=1)
        except OperationalError as failure:
            return failure.__cause__.sqlstate
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=1) as pool:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute('SELECT pg_advisory_xact_lock(21472,2)')
            assert pool.submit(unsafe_writer).result(timeout=4) == '40001'
    with pytest.raises(IntegrityError), transaction.atomic():
        CoachOffering.objects.filter(pk=offering.pk).update(occupied_count=1)


@pytest.mark.django_db(transaction=True)
def test_package_edits_do_not_rewrite_existing_terms_and_restrictive_history_survives():
    from apps.coaching.models import ServicePackage
    from django.db.models.deletion import ProtectedError
    offering, requests = synthetic_requests()
    request = requests[0]
    ServicePackage.objects.filter(pk=request.package_id).update(service_type='NUTRITION', price_irr=2000000, is_available=False)
    request.refresh_from_db()
    assert request.service_type == 'TRAINING' and request.price_irr == 1000000
    with pytest.raises(ProtectedError):
        request.package.delete()
    with pytest.raises(IntegrityError), transaction.atomic():
        request.delete()


@pytest.mark.django_db(transaction=True)
def test_initial_package_association_and_lifecycle_times_cannot_be_forged():
    from apps.engagements.models import Engagement
    offering, requests = synthetic_requests()
    original = requests[0]
    with pytest.raises(IntegrityError), transaction.atomic():
        Engagement.objects.filter(pk=original.pk).update(state='ACTIVE', activated_at=timezone.now(), version=1)
    values = {field.attname: getattr(original, field.attname) for field in original._meta.concrete_fields}
    values.update(id=uuid4(), service_type='NUTRITION', price_irr=3000000)
    with pytest.raises(IntegrityError), transaction.atomic():
        Engagement.objects.create(**values)


@pytest.mark.django_db(transaction=True)
def test_cancellation_cannot_invent_acceptance_or_activation_history():
    from apps.engagements.models import Engagement
    _, requests = synthetic_requests()
    now = timezone.now()
    with pytest.raises(IntegrityError), transaction.atomic():
        Engagement.objects.filter(pk=requests[0].pk).update(state='CANCELLED', closed_at=now,
            closure_reason='ATHLETE_WITHDRAWAL', version=1, accepted_at=now,
            payment_due_at=now+timedelta(hours=48), activated_at=now, ends_at=now+timedelta(days=30))
    accept_with_invoice(requests[0],now)
    with pytest.raises(IntegrityError), transaction.atomic():
        Engagement.objects.filter(pk=requests[0].pk).update(state='CANCELLED', version=2,
            closed_at=requests[0].requested_at, closure_reason='PARTY_CANCELLATION')


@pytest.mark.django_db(transaction=True)
def test_concurrent_duplicate_requests_preserve_one_open_triple():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connection, connections
    from apps.accounts.services import create_public_account
    from apps.engagements.models import Engagement
    offering, requests = synthetic_requests()
    athlete = create_public_account('another-'+uuid4().hex+'@example.test', 'ATHLETE')
    values = {field.attname: getattr(requests[0], field.attname) for field in requests[0]._meta.concrete_fields}
    values['athlete_profile_id'] = athlete.athlete_profile.pk
    ready = Barrier(2)

    def submit(_):
        try:
            connection.ensure_connection()
            ready.wait(timeout=5)
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute('SELECT pg_advisory_xact_lock(21472,2)')
                Engagement.objects.create(**{**values, 'id': uuid4()})
            return True
        except IntegrityError:
            return False
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(submit, range(2))) == [False, True]
    assert Engagement.objects.filter(athlete_profile=athlete.athlete_profile, offering=offering, state='REQUESTED').count() == 1
    offering.refresh_from_db()
    assert offering.occupied_count == 0


@pytest.mark.django_db(transaction=True)
def test_concurrent_capacity_reduction_and_acceptance_cannot_oversubscribe():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connection, connections
    from apps.coaching.models import CoachOffering
    from apps.engagements.models import Engagement
    offering, requests = synthetic_requests()
    ready = Barrier(2)

    def change(operation):
        try:
            connection.ensure_connection()
            ready.wait(timeout=5)
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute('SELECT pg_advisory_xact_lock(21472,2)')
                    cursor.execute('SELECT clock_timestamp()')
                    now = cursor.fetchone()[0]
                if operation == 'accept':
                    accept_with_invoice(requests[0],now)
                else:
                    CoachOffering.objects.filter(pk=offering.pk).update(capacity_limit=0)
            return True
        except IntegrityError:
            return False
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(change, ['accept', 'reduce'])) == [False, True]
    offering.refresh_from_db()
    assert offering.occupied_count <= offering.capacity_limit
    assert offering.occupied_count == Engagement.objects.filter(offering=offering, state__in=['ACCEPTED','ACTIVE']).count()
