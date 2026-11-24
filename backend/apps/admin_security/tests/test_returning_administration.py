"""Returning real enrolled identities and the restricted initial Admin surface."""
import base64

import pytest
from django.utils import timezone
from django_otp.oath import totp
from freezegun import freeze_time

from .test_enrollment import bootstrap, operator_context, start_pending
from .test_gate import post_form
from tests.test_security import gateway_client
from .test_gate import admin_context, password_login, confirmed_device, verified_client


@pytest.mark.django_db(transaction=True)
def test_read_only_admin_displays_phone_identity_without_claiming_ownership(admin_context, settings):
    from config.phone_demo import PhoneDemo
    from apps.accounts.services import create_phone_demo_account
    phone = "+989000000001"
    settings.PHONE_DEMO = PhoneDemo(True, frozenset({phone}))
    public = create_phone_demo_account(phone, "COACH")
    client, _ = verified_client(admin_context)
    detail = client.get(f"/admin/accounts/user/{public.pk}/change/")
    assert detail.status_code == 200
    html = detail.content.decode()
    assert phone in html
    assert "نمایش دانشگاهی؛ مالکیت شماره تأیید نشده" in html
    assert "None" not in html
    before = type(public).objects.filter(pk=public.pk).values().get()
    denied = client.post(f"/admin/accounts/user/{public.pk}/change/", {"phone": "+989000000002"},
        HTTP_X_CSRFTOKEN=client.cookies["fcp_csrf"].value)
    assert denied.status_code == 403
    assert type(public).objects.filter(pk=public.pk).values().get() == before


@pytest.mark.django_db(transaction=True)
def test_returning_enrolled_administrator_can_only_read_approved_accounts(bootstrap):
    from apps.accounts.models import User
    client, secret = start_pending(bootstrap)
    with freeze_time(timezone.now()) as clock:
        assert post_form(client, "/admin/security/enroll/", {"code": f"{totp(secret):06d}"}).status_code == 200
        assert client.post("/admin/logout/", {}, HTTP_X_CSRFTOKEN=client.cookies["fcp_csrf"].value).status_code == 302
        assert client.get("/admin/").status_code == 403
        assert post_form(client, "/admin/login/", {"username": "enroll@example.test", "password": bootstrap[0]}).status_code == 302
        assert client.get("/admin/accounts/user/").status_code == 403
        # Enrollment consumed this exact authenticator step; returning login must wait.
        assert post_form(client, "/admin/security/verify/", {"code": f"{totp(secret):06d}"}).status_code == 200
        clock.tick(31)
        assert post_form(client, "/admin/security/verify/", {"code": f"{totp(secret):06d}"}).status_code == 302
        response = client.get("/admin/accounts/user/")
        assert response.status_code == 200
        user = User.objects.get(pk=bootstrap[1]["user_id"])
        detail = client.get(f"/admin/accounts/user/{user.pk}/change/")
        assert detail.status_code == 200
        hidden = user.password not in detail.content.decode()
        assert hidden
        assert "no-store" in detail.headers["Cache-Control"]
        before = list(User.objects.values())
        assert client.post(f"/admin/accounts/user/{user.pk}/change/", {"is_superuser": True},
            HTTP_X_CSRFTOKEN=client.cookies["fcp_csrf"].value).status_code == 403
        assert list(User.objects.values()) == before
        assert client.session["admin_state"]["factor"] == "totp"


@pytest.mark.django_db(transaction=True)
def test_authenticator_login_is_audited_and_audit_failure_does_not_consume_code(admin_context):
    from django.db import connection, DatabaseError
    from apps.security_audit.models import Event
    from apps.admin_security.models import AdminTOTPDevice
    device, secret = confirmed_device(admin_context)
    client = gateway_client()
    password_login(client, admin_context)
    def unavailable_audit(execute, sql, params, many, context):
        if sql.startswith('INSERT INTO "security_audit_event"'):
            raise DatabaseError("Synthetic unavailable audit storage")
        return execute(sql, params, many, context)
    with connection.execute_wrapper(unavailable_audit):
        response = post_form(client, "/admin/security/verify/", {"code": f"{totp(secret):06d}"})
    assert response.status_code == 503
    assert AdminTOTPDevice.objects.get(pk=device.pk).last_accepted_step == -1
    assert client.get("/admin/").status_code == 403
    assert post_form(client, "/admin/security/verify/", {"code": f"{totp(secret):06d}"}).status_code == 302
    event = Event.objects.get(action="ADMIN_TOTP_LOGIN", outcome="SUCCESS")
    assert event.administrator_actor_id == admin_context[0].pk
    assert event.target_id == admin_context[0].pk


@pytest.mark.django_db(transaction=True)
def test_auxiliary_documentation_requires_verified_session_and_permission(admin_context):
    client = gateway_client()
    assert client.get("/admin/api-schema/").status_code == 403
    password_login(client, admin_context)
    assert client.get("/admin/api-schema/").status_code == 403
    # A distinct client performs the established full verification flow.
    client, _ = verified_client(admin_context)
    schema = client.get("/admin/api-schema/")
    assert schema.status_code == 200
    assert "/api/v1/me/" in schema.json()["paths"]
    assert "no-store" in schema.headers["Cache-Control"]
    assert client.get("/admin/api-docs/").status_code == 200
    admin_context[0].is_superuser = False
    admin_context[0].save()
    assert client.get("/admin/api-schema/").status_code in {302, 403}


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("route", ["add/", "{id}/change/", "{id}/delete/", ""])
def test_even_superuser_cannot_mutate_the_initial_read_only_surface(admin_context, route):
    from apps.accounts.models import User
    client, _ = verified_client(admin_context)
    before = list(User.objects.values())
    response = client.post("/admin/accounts/user/" + route.format(id=admin_context[0].pk),
        {"email": "changed@example.test", "is_superuser": False, "action": "delete_selected", "_selected_action": str(admin_context[0].pk)},
        HTTP_X_CSRFTOKEN=client.cookies["fcp_csrf"].value)
    assert response.status_code in {200, 403}
    assert list(User.objects.values()) == before
    assert client.get("/admin/password_change/").status_code == 404
    assert client.get("/admin/admin_security/admintotpdevice/").status_code == 404
    assert client.get("/admin/security_audit/event/").status_code == 404


@pytest.mark.django_db(transaction=True)
def test_real_public_credentials_and_admin_cookies_never_cross_authentication_boundaries(admin_context, tmp_path, monkeypatch, settings):
    import secrets
    from apps.accounts.services import create_public_account
    from apps.public_auth.sessions import create_session
    path = tmp_path / "jwt-key"
    path.write_bytes(secrets.token_bytes(64))
    monkeypatch.setenv("PUBLIC_JWT_KEY_FILE", str(path))
    public = create_public_account("separate-public@example.test", "ATHLETE")
    issued = create_session(public)
    anonymous = gateway_client()
    anonymous.cookies["fcp_refresh"] = issued.refresh
    assert anonymous.get("/admin/", HTTP_AUTHORIZATION="Bearer " + issued.access_token).status_code == 403
    client, _ = verified_client(admin_context)
    settings.ROOT_URLCONF = "config.urls"
    assert client.get("/api/v1/me/").status_code == 401
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer " + issued.access_token).status_code == 200


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("limit", ["normalized_account", "shared_ip"])
def test_real_redis_administrator_password_limits_cover_normalized_and_missing_identities(admin_context, limit):
    client = gateway_client()
    attempts = 5 if limit == "normalized_account" else 20
    for number in range(attempts + 1):
        email = " PRIVATE-ADMIN@EXAMPLE.TEST " if limit == "normalized_account" else f"missing-{number}@example.test"
        response = post_form(client, "/admin/login/", {"username": email, "password": "invalid"})
        assert response.status_code == (200 if number < attempts else 429)
    assert client.get("/admin/").status_code == 403


@pytest.mark.django_db(transaction=True)
def test_factor_device_limit_is_shared_by_independent_partial_sessions(admin_context):
    confirmed_device(admin_context)
    first, second = gateway_client(), gateway_client()
    password_login(first, admin_context)
    password_login(second, admin_context)
    for number in range(6):
        response = post_form(first if number % 2 == 0 else second, "/admin/security/verify/", {"code": "invalid"})
        assert response.status_code == (200 if number < 5 else 429)
    assert first.get("/admin/").status_code == second.get("/admin/").status_code == 403


@pytest.mark.django_db(transaction=True)
def test_database_failure_returns_unavailable_without_granting_administration(admin_context):
    from django.db import connection, DatabaseError
    client, _ = verified_client(admin_context)
    def unavailable_device(execute, sql, params, many, context):
        if sql.startswith("SELECT") and '"admin_security_admintotpdevice"' in sql:
            raise DatabaseError("Synthetic unavailable factor storage")
        return execute(sql, params, many, context)
    with connection.execute_wrapper(unavailable_device):
        assert client.get("/admin/").status_code == 503


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("lookup", ["password__startswith=argon2", "is_superuser__exact=1", "admin_security_version__gte=0"])
def test_hidden_account_fields_cannot_be_probed_through_admin_filter_parameters(admin_context, lookup):
    client, _ = verified_client(admin_context)
    assert client.get("/admin/accounts/user/?" + lookup).status_code in {400, 403}


@pytest.mark.django_db(transaction=True)
def test_actual_password_response_sets_secure_scoped_admin_cookie_in_secure_mode(admin_context, settings):
    import re
    settings.SESSION_COOKIE_SECURE = True
    settings.CSRF_COOKIE_SECURE = True
    client = gateway_client()
    page = client.get("/admin/login/", HTTP_X_FORWARDED_PROTO="https")
    token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page.content.decode()).group(1)
    response = client.post("/admin/login/", {"username": admin_context[0].email, "password": admin_context[1]},
        HTTP_X_CSRFTOKEN=token, HTTP_X_FORWARDED_PROTO="https", HTTP_REFERER="https://localhost:8080/admin/login/")
    assert response.status_code == 302
    cookie = response.cookies["fcp_admin_session"]
    assert cookie["secure"] and cookie["httponly"] and cookie["samesite"] == "Strict"
    assert cookie["path"] == "/admin/"
    assert page.cookies["fcp_csrf"]["secure"] and page.cookies["fcp_csrf"]["httponly"]


@pytest.mark.django_db(transaction=True)
def test_visible_category_activity_and_search_filters_remain_usable(admin_context):
    client, _ = verified_client(admin_context)
    response = client.get("/admin/accounts/user/", {"account_category__exact": "ADMINISTRATOR",
        "is_active__exact": "1", "q": admin_context[0].email})
    assert response.status_code == 200
    assert response.context["cl"].result_count == 1
