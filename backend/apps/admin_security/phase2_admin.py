"""Explicit Phase2 read-only projections within the existing secured Admin."""
from django.contrib import admin
from django.utils.html import format_html

from apps.engagements.models import Engagement,WorkItem
from apps.finance.models import Invoice,PaymentAttempt,ProviderEvent,LedgerPosting,RefundObligation
from apps.security_audit.models import BusinessAuditEvent
from apps.security_audit.services import BUSINESS_ACTIONS,BUSINESS_RESOURCES


class ReadOnlyPhase2Admin(admin.ModelAdmin):
    actions=None
    permission_name=''
    allowed_lookups=frozenset()
    search_fields=('id',)
    list_per_page=25

    def has_view_permission(self,request,obj=None):
        return (request.user.account_category=='ADMINISTRATOR' and
            request.user.has_perm(self.permission_name))

    def has_module_permission(self,request):
        return self.has_view_permission(request)

    def has_add_permission(self,request):return False
    def has_change_permission(self,request,obj=None):return False
    def has_delete_permission(self,request,obj=None):return False

    def get_readonly_fields(self,request,obj=None):
        return self.fields

    def lookup_allowed(self,lookup,value,request):
        return lookup in self.allowed_lookups

    def to_field_allowed(self,request,to_field):
        return to_field==self.model._meta.pk.name

    @admin.display(description='شناسه')
    def identifier(self,obj):return format_html('<bdi dir="ltr">{}</bdi>',obj.pk)


class EngagementCommercialAdmin(ReadOnlyPhase2Admin):
    permission_name='engagements.view_commercial_engagement'
    fields=('identifier','package_title','athlete_reference','coach_reference','package_reference',
        'service_type','state','closure_reason','price_irr','duration_days','revision_count',
        'requested_at','response_due_at','accepted_at','payment_due_at','activated_at','ends_at','closed_at')
    list_display=('identifier','package_title','service_type','state','closed_at')
    list_filter=('state','service_type')
    allowed_lookups=frozenset({'state__exact','service_type__exact'})
    ordering=('-created_at','id')

    def get_queryset(self,request):
        return super().get_queryset(request).defer('private_reason')

    @admin.display(description='بستهٔ ثبت‌شده')
    def package_title(self,obj):return obj.commercial_snapshot['title']

    @admin.display(description='شناسهٔ پروفایل ورزشکار')
    def athlete_reference(self,obj):return str(obj.athlete_profile_id)

    @admin.display(description='شناسهٔ عرضهٔ مربی')
    def coach_reference(self,obj):return str(obj.offering_id)

    @admin.display(description='شناسهٔ بسته')
    def package_reference(self,obj):return str(obj.package_id)


class FinancialAdmin(ReadOnlyPhase2Admin):
    permission_name='finance.view_financial_records'
    ordering=('-created_at','id')

    @admin.display(description='شناسهٔ صورتحساب')
    def invoice_reference(self,obj):return str(obj.invoice_id)


class InvoiceAdmin(FinancialAdmin):
    fields=('identifier','engagement_reference','amount_irr','currency','primary_charge_reference','created_at')
    list_display=('identifier','engagement_reference','amount_irr','currency','created_at')

    @admin.display(description='شناسهٔ همکاری')
    def engagement_reference(self,obj):return str(obj.engagement_id)

    @admin.display(description='رویداد پرداخت اصلی')
    def primary_charge_reference(self,obj):return str(obj.primary_charge_event_id or '—')


class PaymentAttemptAdmin(FinancialAdmin):
    fields=('identifier','invoice_reference','status','provider_charge_id','last_checked_at','next_check_at','created_at','updated_at')
    list_display=('identifier','invoice_reference','status','last_checked_at')
    list_filter=('status',)
    allowed_lookups=frozenset({'status__exact'})


class ProviderEventAdmin(FinancialAdmin):
    fields=('identifier','invoice_reference','event_kind','disposition','provider_transaction_id','attempt_reference',
        'charge_reference','amount_irr','currency','provider_confirmed_at','observed_at')
    list_display=('identifier','event_kind','disposition','amount_irr','currency','provider_confirmed_at')
    list_filter=('event_kind','disposition')
    allowed_lookups=frozenset({'event_kind__exact','disposition__exact'})
    ordering=('-observed_at','id')

    @admin.display(description='شناسهٔ تلاش پرداخت')
    def attempt_reference(self,obj):return str(obj.attempt_id or '—')

    @admin.display(description='رویداد پرداخت مبنا')
    def charge_reference(self,obj):return str(obj.charge_event_id or '—')


class LedgerPostingAdmin(FinancialAdmin):
    fields=('identifier','invoice_reference','charge_reference','provider_event_reference','kind',
        'from_bucket','to_bucket','amount_irr','occurred_at','closure_reference')
    list_display=('identifier','kind','amount_irr','from_bucket','to_bucket','occurred_at')
    list_filter=('kind',)
    allowed_lookups=frozenset({'kind__exact'})
    ordering=('-occurred_at','id')

    @admin.display(description='رویداد پرداخت مبنا')
    def charge_reference(self,obj):return str(obj.source_charge_event_id)

    @admin.display(description='رویداد تأییدشدهٔ درگاه')
    def provider_event_reference(self,obj):return str(obj.provider_event_id or '—')


class RefundStatusAdmin(FinancialAdmin):
    fields=('identifier','invoice_reference','charge_reference','amount_irr','state','confirmation_reference',
        'last_error_code','created_at','updated_at')
    list_display=('identifier','invoice_reference','amount_irr','state','updated_at')
    list_filter=('state',)
    allowed_lookups=frozenset({'state__exact'})

    @admin.display(description='رویداد پرداخت مبنا')
    def charge_reference(self,obj):return str(obj.charge_event_id)

    @admin.display(description='رویداد بازپرداخت تأییدشده')
    def confirmation_reference(self,obj):return str(obj.confirmed_event_id or '—')


class WorkStatusAdmin(ReadOnlyPhase2Admin):
    permission_name='engagements.view_phase2_operational_audit'
    fields=('identifier','kind','resource_type','resource_id','state','due_at','attempts','last_error_code',
        'created_at','updated_at','completed_at')
    list_display=('identifier','kind','state','attempts','last_error_code','due_at')
    list_filter=('kind','state')
    allowed_lookups=frozenset({'kind__exact','state__exact'})
    ordering=('-created_at','id')

    def get_queryset(self,request):
        return super().get_queryset(request).defer('scope','dedupe_key')


class BusinessAuditAdmin(ReadOnlyPhase2Admin):
    permission_name='engagements.view_phase2_operational_audit'
    fields=('identifier','action','outcome','actor_reference','resource_kind','resource_reference','occurred_at','correlation_id')
    list_display=('identifier','action','outcome','resource_kind','resource_reference','occurred_at')
    list_filter=('resource_kind',)
    allowed_lookups=frozenset({'resource_kind__exact'})
    search_fields=('id','action','resource_kind','resource_reference')
    ordering=('-occurred_at','id')

    def get_queryset(self,request):
        return super().get_queryset(request).filter(action__in=['P2_'+action for action in BUSINESS_ACTIONS],
            resource_kind__in=BUSINESS_RESOURCES).defer('metadata','reason','operator_id','unverified_operator_claim')

    @admin.display(description='شناسهٔ عامل')
    def actor_reference(self,obj):return str(obj.actor_user_id or '—')


def register_phase2_admin(site):
    for model,projection in ((Engagement,EngagementCommercialAdmin),(Invoice,InvoiceAdmin),
            (PaymentAttempt,PaymentAttemptAdmin),(ProviderEvent,ProviderEventAdmin),
            (LedgerPosting,LedgerPostingAdmin),(RefundObligation,RefundStatusAdmin),
            (WorkItem,WorkStatusAdmin),(BusinessAuditEvent,BusinessAuditAdmin)):
        site.register(model,projection)
