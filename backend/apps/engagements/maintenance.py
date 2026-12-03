"""Finite local operational projections, without medical or credential content."""
from datetime import timedelta
from django.db.models import Count,F,Q,Min,Sum,Exists,OuterRef,Value,CharField
from django.db.models.functions import Concat,Cast

from apps.coaching.models import CoachOffering
from apps.assessments.models import Attachment
from .commands import domain_transaction,database_now
from .models import WorkItem,Engagement
from .policy import RETENTION_DAYS


def scan_lifecycle_work(*,limit):
    from .work import enqueue_work
    if type(limit) is not int or not 1<=limit<=500:raise ValueError('Invalid scan limit')
    for state,prefix,column in [('REQUESTED','response:','response_due_at'),('ACCEPTED','payment:','payment_due_at'),('ACTIVE','term:','ends_at'),
            (None,'retention:','closed_at')]:
        kind='EXPIRE_RETENTION' if state is None else 'EXPIRE_ENGAGEMENT'
        work=WorkItem.objects.filter(kind=kind,resource_type='engagement',resource_id=OuterRef('pk'),
            dedupe_key=Concat(Value(prefix),Cast(OuterRef('pk'),output_field=CharField())))
        rows=Engagement.objects.filter(state=state) if state else Engagement.objects.filter(closed_at__isnull=False)
        ids=list(rows.alias(has_work=Exists(work)).filter(has_work=False).order_by(column,'pk').values_list('pk',flat=True)[:limit])
        for engagement_id in ids:
            selected=Engagement.objects.select_related('athlete_profile','offering__coach_profile').get(pk=engagement_id)
            with domain_transaction(related_user_ids=[selected.athlete_profile.user_id,selected.offering.coach_profile.user_id]):
                CoachOffering.objects.select_for_update().get(pk=selected.offering_id)
                current=Engagement.objects.select_for_update().get(pk=engagement_id)
                if state and current.state!=state or state is None and current.closed_at is None:continue
                due=getattr(current,column)+(timedelta(days=RETENTION_DAYS) if state is None else timedelta())
                enqueue_work(kind=kind,dedupe_key=prefix+str(current.pk),resource_type='engagement',resource_id=current.pk,due_at=due)


def capacity_mismatch_count():
    return CoachOffering.objects.annotate(actual_count=Count('engagements',
        filter=Q(engagements__state__in=['ACCEPTED','ACTIVE']))).exclude(occupied_count=F('actual_count')).count()


def operational_status(*,environment):
    from apps.assessments.recovery import require_environment
    require_environment(environment)
    with domain_transaction():
        return {'environment':environment,'observed_at':database_now(),'capacity_mismatches':capacity_mismatch_count(),
            'work':list(WorkItem.objects.values('kind','state').annotate(count=Count('id'),oldest_due_at=Min('due_at')).order_by('kind','state')),
            'attachments':list(Attachment.objects.values('state','io_state').annotate(count=Count('id'),reserved_bytes=Sum('reserved_bytes'))
                .order_by('state','io_state'))}
