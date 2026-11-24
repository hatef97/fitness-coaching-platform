"""Explicit account/status projection: no credential or identity mutation surface."""
from django.contrib import admin
from django.utils.html import format_html

class ReadOnlyAccountAdmin(admin.ModelAdmin):
    fields = ("identifier", "registered_phone", "registered_email", "identity_source", "category", "name", "active",
              "email_status", "created", "updated")
    readonly_fields = fields
    list_display = ("registered_phone", "registered_email", "identity_source", "category", "active", "email_status")
    search_fields = ("phone", "email", "display_name")
    list_filter = ("account_category", "is_active")
    actions = None

    def lookup_allowed(self, lookup, value, request):
        # Django ordinarily allows lookups on every local model field. This
        # restricted projection must not become an oracle for hidden hashes,
        # flags or security epochs through crafted query-string filters.
        return lookup in {"account_category__exact", "is_active__exact"}

    def has_view_permission(self, request, obj=None):
        return request.user.has_perm("accounts.view_user")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="شناسه")
    def identifier(self, obj):
        return format_html('<bdi dir="ltr">{}</bdi>', obj.pk)

    @admin.display(description="ایمیل ثبت‌شده", ordering="email")
    def registered_email(self, obj):
        return format_html('<bdi dir="ltr">{}</bdi>', obj.email or "—")

    @admin.display(description="شمارهٔ ثبت‌شده", ordering="phone")
    def registered_phone(self, obj):
        return format_html('<bdi dir="ltr">{}</bdi>', obj.phone or "—")

    @admin.display(description="روش احراز هویت")
    def identity_source(self, obj):
        return ("تست برای نسخه دمو؛ مالکیت شماره تأیید نشده" if obj.identity_kind == "PHONE_DEMO"
                else "ایمیل پیشین یا مدیریت")

    @admin.display(description="نقش", ordering="account_category")
    def category(self, obj):
        return obj.get_account_category_display()

    @admin.display(description="نام نمایشی", ordering="display_name")
    def name(self, obj):
        return obj.display_name

    @admin.display(description="حساب فعال", boolean=True, ordering="is_active")
    def active(self, obj):
        return obj.is_active

    @admin.display(description="ایمیل تأیید شده", boolean=True, ordering="email_verified_at")
    def email_status(self, obj):
        return obj.email_verified_at is not None

    @admin.display(description="زمان ایجاد", ordering="created_at")
    def created(self, obj):
        return obj.created_at

    @admin.display(description="آخرین به‌روزرسانی", ordering="updated_at")
    def updated(self, obj):
        return obj.updated_at
