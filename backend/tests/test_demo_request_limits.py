from config.phone_demo import configure_phone_demo
from tests.test_phone_demo_configuration import demo_environment
import pytest
from django.core.exceptions import ImproperlyConfigured
from config.phone_demo import RequestLimits


def test_guarded_demo_has_the_approved_practical_request_limits(tmp_path):
    limits = configure_phone_demo(demo_environment(tmp_path)).request_limits
    assert (limits.cooldown, limits.phone_15m, limits.phone_day, limits.ip_15m, limits.ip_day) == (
        30, 10, 100, 120, 1000)


def test_non_demo_defaults_remain_original():
    assert configure_phone_demo({}).request_limits == RequestLimits(60, 5, 20, 20, 100)


def test_guarded_demo_accepts_explicit_bounded_overrides(tmp_path):
    environment = demo_environment(tmp_path)
    environment.update(FCP_PHONE_DEMO_OTP_COOLDOWN_SECONDS="45", FCP_PHONE_DEMO_OTP_PHONE_15M="12",
                       FCP_PHONE_DEMO_OTP_PHONE_DAY="120", FCP_PHONE_DEMO_OTP_IP_15M="150",
                       FCP_PHONE_DEMO_OTP_IP_DAY="1500")
    assert configure_phone_demo(environment).request_limits == RequestLimits(45, 12, 120, 150, 1500)


@pytest.mark.parametrize("suffix,value", [("COOLDOWN_SECONDS", "0"), ("COOLDOWN_SECONDS", "121"),
    ("PHONE_15M", "31"), ("PHONE_DAY", "301"), ("IP_15M", "301"), ("IP_DAY", "3001"),
    ("IP_DAY", ""), ("IP_DAY", "unlimited"), ("IP_DAY", "1.5"), ("IP_DAY", "-1"),
    ("IP_DAY", "۱۰۰۰"), ("IP_DAY", "9"), ("UNKNOWN", "1")])
def test_malformed_unbounded_or_inconsistent_demo_limits_fail_closed(tmp_path, suffix, value):
    environment = demo_environment(tmp_path)
    environment["FCP_PHONE_DEMO_OTP_" + suffix] = value
    with pytest.raises(ImproperlyConfigured):
        configure_phone_demo(environment)


@pytest.mark.parametrize("environment", [{}, {"FCP_ENVIRONMENT": "production"},
    {"FCP_ENVIRONMENT": "demo", "FCP_LOCAL_PROFILE": "phone-demo", "FCP_PHONE_DEMO_ENABLED": "0"}])
def test_disabled_or_non_demo_rejects_overrides_even_without_disclosure_flag(environment):
    with pytest.raises(ImproperlyConfigured):
        configure_phone_demo({**environment, "FCP_PHONE_DEMO_OTP_IP_DAY": "1000"})
