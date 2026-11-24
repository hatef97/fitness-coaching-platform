import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from apps.accounts.validation import canonical_email


@pytest.mark.parametrize("value,expected", [
    ("  First.Last+Tag@EXAMPLE.COM \t", "first.last+tag@example.com"),
    ("Person@XN--MGBH0FB.XN--KGBECHTV", "person@xn--mgbh0fb.xn--kgbechtv"),
    ("first.last@example.com", "first.last@example.com"),
    ("\u00a0Person@example.com\u00a0", "person@example.com"),
])
def test_email_identity_is_canonical_without_provider_alias_folding(value, expected):
    assert canonical_email(value) == expected


@pytest.mark.parametrize("value", [
    "", "missing-at.example.com", "person@", "a b@example.com", "a\nb@example.com",
    "کاربر@example.com", "person@مثال.ir", "person@xn--invalid-.com", "x" * 243 + "@example.com",
    "\u212a@example.com", "person@\u212a.example",
    '"a\x01b"@example.com', '"a\x7fb"@example.com',
])
def test_unsupported_email_is_rejected_with_persian_guidance(value):
    with pytest.raises(ValidationError) as error:
        canonical_email(value)
    assert "ایمیل" in str(error.value)


@pytest.mark.parametrize("email", ['"a\x01b"@example.com', '"a\x7fb"@example.com'])
def test_control_character_email_is_rejected_before_user_persistence(email):
    # Database access is blocked in this pure test. Reaching save SQL would fail
    # with the wrong exception instead of the required validation error.
    user = get_user_model()(email=email, account_category="ATHLETE")
    with pytest.raises(ValidationError) as error:
        user.save()
    assert "ایمیل" in str(error.value)
