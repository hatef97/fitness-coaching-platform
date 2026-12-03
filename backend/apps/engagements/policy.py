"""Approved Phase2 product durations; every day is exactly 24 hours."""
RESPONSE_HOURS = 72
PAYMENT_HOURS = 48
DAY_SECONDS = 86400
RETENTION_DAYS = 30
BACKUP_MAX_AGE_AFTER_DELETION_DAYS = 7

OPEN_STATES = ('REQUESTED','ACCEPTED','ACTIVE')


def effective_lifecycle(engagement,now):
    due={'REQUESTED':('RESPONSE_EXPIRED',engagement.response_due_at,'RESPONSE_DEADLINE'),
        'ACCEPTED':('PAYMENT_EXPIRED',engagement.payment_due_at,'PAYMENT_DEADLINE'),
        'ACTIVE':('UNFULFILLED',engagement.ends_at,'TERM_UNFULFILLED')}.get(engagement.state)
    if due and due[1] is not None and now>=due[1]:return due
    return engagement.state,engagement.closed_at,engagement.closure_reason
