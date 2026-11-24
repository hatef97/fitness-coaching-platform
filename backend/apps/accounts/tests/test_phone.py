import pytest
from django.core.exceptions import ValidationError

from apps.accounts.validation import canonical_phone


@pytest.mark.parametrize("value", ["09123456789", "+989123456789", " ۰۹۱۲۳۴۵۶۷۸۹ ", "+٩٨٩١٢٣٤٥٦٧٨٩"])
def test_iranian_mobile_representations_have_one_identity(value):
    assert canonical_phone(value) == "+989123456789"


@pytest.mark.parametrize("value", [None, 9123456789, "", "0912345678", "091234567890",
    "+9809123456789", "00989123456789", "+449123456789", "02123456789",
    "0912 3456789", "0912-3456789", "09123456789\n", "\u202e09123456789", "09123456789x1"])
def test_phone_format_rejects_ambiguous_or_unsupported_values(value):
    with pytest.raises(ValidationError):
        canonical_phone(value)
