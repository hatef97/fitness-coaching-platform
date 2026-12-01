"""Owned professional information and explicitly synthetic public qualification."""
from django.conf import settings
from django.db.models import Q, Prefetch
from datetime import timedelta

from apps.accounts.models import User, CoachProfile
from apps.accounts.services import public_account_eligible
from apps.admin_security.operators import VerifiedOperator
from apps.engagements.commands import CommandError, CommandResult, execute_command
from apps.security_audit.services import record_business_event
from .models import CoachOffering, ServicePackage


def require_coach(user):
    if not public_account_eligible(user) or user.account_category != User.Category.COACH:
        raise CommandError("ROLE_FORBIDDEN", 403)
    if not user.display_name:
        raise CommandError("PROFILE_INCOMPLETE", 403)


def owned_offering(user):
    require_coach(user)
    return CoachOffering.objects.filter(coach_profile__user=user).first()


def profile_projection(offering, *, user=None, owned=False):
    user = user if user is not None else offering.coach_profile.user
    packages = (getattr(offering, "public_packages", None) if offering else [])
    if packages is None:
        packages = list(offering.packages.filter(is_available=True).order_by("created_at", "pk"))
    result = {"id": str(offering.pk) if offering else None, "display_name": user.display_name,
        "introduction": offering.introduction if offering else "",
        "specialties": offering.specialties if offering else [],
        "collaboration_conditions": offering.collaboration_conditions if offering else "",
        "qualification_provenance": {"kind": "DEMO_CONTROLLED", "label": "مربی مصنوعی دمو؛ بدون بررسی مدارک حرفه‌ای"}
            if offering and offering.provenance_code == "DEMO_CONTROLLED" else None,
        "offering_revision": offering.revision if offering else 0,
        "available_service_types": [kind for kind in ("TRAINING", "NUTRITION") if any(package.service_type == kind for package in packages)],
        "packages": [package_projection(package) for package in packages]}
    if owned:
        result.update(eligibility=offering.eligibility if offering else "UNVERIFIED", revision=offering.revision if offering else 0)
    return result


def public_offerings():
    # Restrict at the queryset boundary; direct detail uses this same predicate.
    queryset = CoachOffering.objects.select_related("coach_profile__user").filter(
        eligibility=CoachOffering.Eligibility.DEMO_ELIGIBLE,
        coach_profile__user__is_active=True, coach_profile__user__is_staff=False,
        coach_profile__user__is_superuser=False, coach_profile__user__account_category="COACH")
    proof = Q(coach_profile__user__identity_kind="EMAIL", coach_profile__user__email_verified_at__isnull=False)
    if settings.PHONE_DEMO.enabled:
        proof |= Q(coach_profile__user__identity_kind="PHONE_DEMO", coach_profile__user__demo_otp_confirmed_at__isnull=False)
    return queryset.filter(proof, coach_profile__user__display_name__gt="", coach_profile__user__password__startswith="!").prefetch_related(
        Prefetch("packages", queryset=ServicePackage.objects.filter(is_available=True).order_by("created_at", "pk"), to_attr="public_packages"))


def update_professional_profile(*, user, session_id, request_key, expected_revision, changes):
    if not changes or set(changes) - {"introduction", "specialties", "collaboration_conditions"}:
        raise CommandError("INVALID_FIELDS", 400)
    def authorize(context, resource_type, resource_id):
        require_coach(context.actor)
        if not CoachOffering.objects.filter(pk=resource_id, coach_profile__user=context.actor).exists():
            raise CommandError("NOT_FOUND", 404)

    def apply(context):
        require_coach(context.actor)
        profile = CoachProfile.objects.get(user=context.actor)
        offering = CoachOffering.objects.select_for_update().filter(coach_profile=profile).first()
        if (offering.revision if offering else 0) != expected_revision:
            raise CommandError("STALE_REVISION")
        if offering is None:
            offering = CoachOffering.objects.create(coach_profile=profile)
        for key, value in changes.items():
            setattr(offering, key, value)
        offering.revision += 1
        offering.updated_at = context.now
        offering.save(update_fields=[*changes, "revision", "updated_at"])
        record_business_event("COACH_PROFILE_UPDATED", actor=context.actor,
            resource_kind="coach_offering", resource_id=offering.pk, metadata={"revision": offering.revision})
        return CommandResult("coach_offering", offering.pk)

    execute_command(actor_id=user.pk, session_id=session_id, operation="UPDATE_COACH_PROFILE",
        request_key=request_key, payload={"expected_revision": expected_revision, "changes": changes},
        apply=apply, authorize_replay=authorize)
    return profile_projection(owned_offering(user), user=user, owned=True)


def provision_demo_coach(*, user_id, operator, request_key, revoke=False):
    if not isinstance(operator, VerifiedOperator) or operator.action != "provision_demo_coach":
        raise CommandError("OPERATOR_REQUIRED", 403)

    def apply(context):
        user = User.objects.get(pk=user_id)
        if user.account_category != "COACH" or (not revoke and (not public_account_eligible(user) or not user.display_name)):
            raise CommandError("COACH_INELIGIBLE", 403)
        profile = CoachProfile.objects.get(user=user)
        offering, _ = CoachOffering.objects.get_or_create(coach_profile=profile)
        offering.eligibility = "REVOKED" if revoke else "DEMO_ELIGIBLE"
        offering.provenance_code = "DEMO_CONTROLLED"
        offering.provisioned_by = operator.id
        offering.provisioned_at = context.now
        offering.revision += 1
        offering.updated_at = context.now
        offering.save(update_fields=["eligibility", "provenance_code", "provisioned_by", "provisioned_at", "revision", "updated_at"])
        record_business_event("COACH_ELIGIBILITY_REVOKED" if revoke else "COACH_PROVISIONED",
            resource_kind="coach_offering", resource_id=offering.pk, metadata={"revision": offering.revision}, operator_id=operator.id)
        return CommandResult("coach_offering", offering.pk)

    return execute_command(operation="REVOKE_COACH" if revoke else "PROVISION_COACH",
        request_key=request_key, payload={"user_id": str(user_id), "operator": operator.id, "revoke": revoke},
        related_user_ids=[user_id], apply=apply, authorize_replay=lambda *args: None)


MAX_IRR = 9223372036854775807


def toman_to_irr(value):
    if not isinstance(value, str) or not value.isascii() or not value.isdecimal() or len(value) > 18:
        raise ValueError("An integer toman string is required")
    amount = int(value) * 10
    if not 0 < amount <= MAX_IRR:
        raise ValueError("Amount outside the supported integer IRR range")
    return amount


def package_projection(package, *, owned=False):
    result = {"id": str(package.pk), "coach_id": str(package.offering_id), "service_type": package.service_type,
        "title": package.title, "description": package.description, "duration_days": package.duration_days,
        "price_irr": str(package.price_irr), "price_toman": str(package.price_irr // 10), "currency": "IRR",
        "revision_count": package.revision_count, "revision": package.revision, "is_available": package.is_available}
    if owned:
        result.update(created_at=package.created_at, updated_at=package.updated_at)
    return result


def owned_packages(user):
    require_coach(user)
    return ServicePackage.objects.filter(offering__coach_profile__user=user)


def save_package(*, user, session_id, request_key, changes, package_id=None, expected_revision=None):
    allowed = {"title", "description", "service_type", "duration_days", "price_toman", "revision_count", "is_available"}
    if not changes or set(changes) - allowed:
        raise CommandError("INVALID_FIELDS", 400)

    def authorize(context, resource_type, resource_id):
        if not owned_packages(context.actor).filter(pk=resource_id).exists():
            raise CommandError("NOT_FOUND", 404)

    def apply(context):
        require_coach(context.actor)
        offering, _ = CoachOffering.objects.select_for_update().get_or_create(coach_profile=context.actor.coach_profile)
        package = None
        if package_id:
            package = owned_packages(context.actor).select_for_update().filter(pk=package_id).first()
            if package is None:
                raise CommandError("NOT_FOUND", 404)
            if package.revision != expected_revision:
                raise CommandError("STALE_REVISION")
        values = dict(changes)
        if "price_toman" in values:
            values["price_irr"] = toman_to_irr(values.pop("price_toman"))
        duration = values.get("duration_days", package.duration_days if package else 0)
        if type(duration) is not int or not 1 <= duration <= 2147483647:
            raise CommandError("INVALID_DURATION", 400)
        try:
            context.now + timedelta(days=duration)
        except (OverflowError, ValueError):
            raise CommandError("INVALID_DURATION", 400) from None
        if package is None:
            package = ServicePackage.objects.create(offering=offering, **values)
        else:
            for key, value in values.items():
                setattr(package, key, value)
            package.revision += 1
            package.updated_at = context.now
            package.save(update_fields=[*values, "revision", "updated_at"])
        record_business_event("PACKAGE_UPDATED" if package_id else "PACKAGE_CREATED", actor=context.actor,
            resource_kind="service_package", resource_id=package.pk, metadata={"revision": package.revision})
        return CommandResult("service_package", package.pk, 200 if package_id else 201)

    result = execute_command(actor_id=user.pk, session_id=session_id,
        operation="UPDATE_PACKAGE" if package_id else "CREATE_PACKAGE", request_key=request_key,
        payload={"package_id": str(package_id) if package_id else None, "expected_revision": expected_revision, "changes": changes},
        apply=apply, authorize_replay=authorize)
    package = owned_packages(user).get(pk=result.resource_id)
    return package_projection(package, owned=True), result.status_code


def capacity_projection(user):
    from apps.engagements.commands import database_now
    from apps.engagements.models import Engagement
    from django.db.models import Q
    offering = owned_offering(user)
    now=database_now()
    limit = offering.capacity_limit if offering else 0
    occupied = Engagement.objects.filter(offering=offering).filter(
        Q(state='ACCEPTED',payment_due_at__gt=now)|Q(state='ACTIVE',ends_at__gt=now)).count() if offering else 0
    return {"limit": limit, "occupied": occupied, "effective_available": limit - occupied,
        "revision": offering.revision if offering else 0, "server_now": now}


def update_capacity(*, user, session_id, request_key, expected_revision, limit):
    if type(limit) is not int or not 0 <= limit <= 2147483647:
        raise CommandError("INVALID_CAPACITY", 400)

    def authorize(context, resource_type, resource_id):
        offering = owned_offering(context.actor)
        if offering is None or offering.pk != resource_id:
            raise CommandError("NOT_FOUND", 404)

    def apply(context):
        require_coach(context.actor)
        offering, _ = CoachOffering.objects.select_for_update().get_or_create(coach_profile=context.actor.coach_profile)
        if offering.revision != expected_revision:
            raise CommandError("STALE_REVISION")
        from apps.engagements.services import expire_offering_unpaid
        expire_offering_unpaid(offering)
        if limit < offering.occupied_count:
            raise CommandError("CAPACITY_BELOW_OCCUPANCY")
        old_limit = offering.capacity_limit
        offering.capacity_limit = limit
        offering.revision += 1
        offering.updated_at = context.now
        offering.save(update_fields=["capacity_limit", "revision", "updated_at"])
        record_business_event("CAPACITY_CHANGED", actor=context.actor, resource_kind="coach_offering",
            resource_id=offering.pk, metadata={"revision": offering.revision, "old_limit": old_limit, "new_limit": limit})
        return CommandResult("coach_offering", offering.pk)

    execute_command(actor_id=user.pk, session_id=session_id, operation="UPDATE_CAPACITY", request_key=request_key,
        payload={"limit": limit, "expected_revision": expected_revision}, apply=apply, authorize_replay=authorize)
    return capacity_projection(user)
