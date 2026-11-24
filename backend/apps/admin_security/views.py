from django.http import HttpResponse
from django.views.decorators.cache import never_cache

import time

from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from django.http import HttpResponseRedirect
from django.db import DatabaseError
from django.views.decorators.csrf import csrf_protect
from django.shortcuts import render
from django.views.decorators.http import require_http_methods, require_POST
from django.views.decorators.debug import sensitive_post_parameters, sensitive_variables
from django_otp import login as otp_login

from apps.accounts.validation import canonical_email
from shared.rate_limits import RateLimited, enforce_limits
from shared.secrets import SecretUnavailable
from .gate import partial_session_valid
from .models import AdminTOTPDevice
from .enrollment import begin_enrollment, pending_presentation, confirm_enrollment
from .authentication import verify_authenticator, verify_recovery_code


@never_cache
@sensitive_post_parameters()
@sensitive_variables()
@require_http_methods(["GET", "POST"])
def administrator_login(request):
    context = {"title": "ورود مدیر", "password_form": True}
    if request.method == "POST":
        try:
            try:
                email = canonical_email(request.POST.get("username", ""))
            except ValidationError:
                email = "invalid-format"
            enforce_limits([("admin-password-account", email, 900, 5),
                            ("admin-password-ip", request.client_ip, 900, 20)])
            form = AuthenticationForm(request, data=request.POST)
            if form.is_valid():
                user = form.get_user()
                # Replace every prior factor/time marker, including on re-login.
                request.session.flush()
                login(request, user)
                request.session["admin_state"] = {
                    "password_at": time.time(),
                    "security_version": user.admin_security_version,
                    "mfa_version": user.mfa_version,
                }
                request.session.set_expiry(300)
                return HttpResponseRedirect("/admin/security/verify/")
            context["error"] = "اطلاعات ورود معتبر نیست."
        except RateLimited:
            context["error"] = "تعداد تلاش‌ها بیش از حد مجاز است."
            return render(request, "admin_security/access.html", context, status=429)
        except (SecretUnavailable, DatabaseError):
            return HttpResponse("سرویس امنیت در دسترس نیست.", status=503)
    return render(request, "admin_security/access.html", context)


@never_cache
@sensitive_post_parameters()
@sensitive_variables()
@require_http_methods(["GET", "POST"])
def verify_second_factor(request):
    if not partial_session_valid(request):
        return administration_unavailable(request)
    factor = request.POST.get("factor", "totp") if request.method == "POST" else request.GET.get("factor", "totp")
    if factor not in {"totp", "recovery"}:
        return administration_unavailable(request)
    context = {"title": "ورود اضطراری مدیر" if factor == "recovery" else "تأیید برنامهٔ رمزساز مدیر",
               "recovery_mode": factor == "recovery"}
    try:
        context["enrollment_available"] = not AdminTOTPDevice.objects.filter(user=request.user, confirmed=True).exists()
        if request.method == "POST":
            enforce_limits([("admin-factor-session", request.session.session_key, 300, 5),
                            ("admin-factor-device", request.user.pk, 300, 5),
                            ("admin-factor-ip", request.client_ip, 900, 20)])
            if set(request.POST) - {"code", "factor", "csrfmiddlewaretoken"}:
                return administration_unavailable(request)
            verify = verify_recovery_code if factor == "recovery" else verify_authenticator
            device = verify(request.user.pk, request.session["admin_state"], request.POST.get("code", ""))
            if device is not None:
                # Re-read current epochs: reset racing with verification must
                # never confer privilege using stale session state.
                request.user.refresh_from_db()
                if not partial_session_valid(request):
                    return administration_unavailable(request)
                request.session.cycle_key()
                otp_login(request, device)
                state = request.session["admin_state"]
                state.update(verified_at=time.time(), last_activity=time.time(), factor=factor)
                request.session["admin_state"] = state
                request.session.set_expiry(28800)
                return HttpResponseRedirect("/admin/")
            context["error"] = "کد تأیید معتبر نیست."
    except RateLimited:
        return render(request, "admin_security/access.html", {**context, "error": "تعداد تلاش‌ها بیش از حد مجاز است."}, status=429)
    except (SecretUnavailable, DatabaseError):
        return HttpResponse("سرویس امنیت در دسترس نیست.", status=503)
    return render(request, "admin_security/access.html", context)


@never_cache
@csrf_protect
@sensitive_post_parameters()
@sensitive_variables()
@require_http_methods(["GET", "POST"])
def enroll_administrator(request):
    if not partial_session_valid(request):
        return administration_unavailable(request)
    state = request.session.get("admin_state", {})
    context = {"title": "راه‌اندازی تأیید دومرحله‌ای مدیر"}
    pending = request.session.get("admin_enrollment")
    try:
        if request.method == "POST":
            if pending is None:
                enforce_limits([("admin-enroll-session", request.session.session_key, 300, 5),
                                ("admin-factor-ip", request.client_ip, 900, 20)])
                if set(request.POST) - {"grant", "csrfmiddlewaretoken"}:
                    return administration_unavailable(request)
                pending = begin_enrollment(request.user.pk, state, request.POST.get("grant", ""))
                if pending is None:
                    return render(request, "admin_security/enroll.html", {**context, "error": "مجوز راه‌اندازی معتبر نیست."}, status=400)
                request.session["admin_enrollment"] = pending
            else:
                enforce_limits([("admin-factor-session", request.session.session_key, 300, 5),
                                ("admin-factor-device", request.user.pk, 300, 5),
                                ("admin-factor-ip", request.client_ip, 900, 20)])
                if set(request.POST) - {"code", "csrfmiddlewaretoken"}:
                    return administration_unavailable(request)
                confirmed = confirm_enrollment(request.user.pk, state, pending, request.POST.get("code", ""))
                if confirmed is not None:
                    request.user.refresh_from_db()
                    if not partial_session_valid(request):
                        return administration_unavailable(request)
                    request.session.cycle_key()
                    otp_login(request, confirmed.device)
                    state.update(verified_at=time.time(), last_activity=time.time(), factor="totp-enrollment")
                    request.session["admin_state"] = state
                    request.session.pop("admin_enrollment", None)
                    request.session.set_expiry(28800)
                    return render(request, "admin_security/recovery_presentation.html",
                                  {"recovery_codes": confirmed.recovery_codes})
                context["error"] = "کد تأیید معتبر نیست یا مجوز راه‌اندازی پایان یافته است."
        if pending is not None:
            presentation = pending_presentation(request.user.pk, state, pending)
            if presentation is None:
                return administration_unavailable(request)
            context.update(manual_secret=presentation.manual_secret, qr_uri=presentation.qr_uri)
        elif AdminTOTPDevice.objects.filter(user=request.user, confirmed=True).exists():
            return administration_unavailable(request)
        return render(request, "admin_security/enroll.html", context)
    except RateLimited:
        return render(request, "admin_security/enroll.html", {"error": "تعداد تلاش‌ها بیش از حد مجاز است."}, status=429)
    except (SecretUnavailable, DatabaseError):
        return HttpResponse("سرویس امنیت در دسترس نیست.", status=503)


@never_cache
@require_POST
def administrator_logout(request):
    logout(request)
    return HttpResponseRedirect("/admin/login/")


@never_cache
def administration_unavailable(request):
    return HttpResponse(
        '<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8">'
        '<title>دسترسی مدیریت</title><main><h1>دسترسی مدیریت فعال نیست</h1>'
        '<p>راه‌اندازی امن حساب مدیریت و تأیید دومرحله‌ای هنوز انجام نشده است.</p></main></html>',
        status=403,
    )
