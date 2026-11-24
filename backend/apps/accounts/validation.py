"""The single Phase 1 email-identity policy; never folds provider aliases."""
import idna
import re
import unicodedata
from django.core.exceptions import ValidationError
from django.core.validators import validate_email


EMAIL_GUIDANCE = "ایمیل معتبر را با حروف انگلیسی و دامنهٔ ASCII یا punycode وارد کنید. فاصلهٔ داخلی مجاز نیست."
NAME_GUIDANCE = "نام نمایشی باید ۲ تا ۸۰ نویسه و شامل دست‌کم یک حرف یا رقم باشد؛ خط جدید، نویسهٔ کنترلی و تغییر جهت مجاز نیست."
PHONE_GUIDANCE = "شمارهٔ همراه ایران را با قالب ۰۹xxxxxxxxx یا ‎+۹۸۹xxxxxxxxx و بدون فاصلهٔ داخلی وارد کنید."


def canonical_phone(value):
    """Bounded Iranian format policy; never claims allocation or ownership."""
    if not isinstance(value, str) or len(value) > 32 or any(
            unicodedata.category(c) in {"Cc", "Cf", "Cs", "Zl", "Zp"} for c in value):
        raise ValidationError(PHONE_GUIDANCE, code="invalid_phone")
    phone = value.strip().translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
    if re.fullmatch(r"09[0-9]{9}", phone):
        return "+98" + phone[1:]
    if re.fullmatch(r"\+989[0-9]{9}", phone):
        return phone
    raise ValidationError(PHONE_GUIDANCE, code="invalid_phone")


def canonical_display_name(value):
    if not isinstance(value, str):
        raise ValidationError(NAME_GUIDANCE, code="invalid_display_name")
    bidi_controls = {"\u061c", "\u200e", "\u200f", "\u202a", "\u202b", "\u202c", "\u202d", "\u202e",
                     "\u2066", "\u2067", "\u2068", "\u2069"}
    if any(unicodedata.category(c) in {"Cc", "Cs", "Zl", "Zp"} or c in bidi_controls for c in value):
        raise ValidationError(NAME_GUIDANCE, code="invalid_display_name")
    name = value.strip()
    if not 2 <= len(name) <= 80 or not any(unicodedata.category(c).startswith("L") or unicodedata.category(c) == "Nd" for c in name):
        raise ValidationError(NAME_GUIDANCE, code="invalid_display_name")
    return name


def canonical_email(value):
    if not isinstance(value, str):
        raise ValidationError(EMAIL_GUIDANCE, code="invalid_email")
    email = value.strip()
    # Match PostgreSQL's visible-ASCII policy before case conversion. This also
    # rejects controls/DEL that are ASCII but are not classified as whitespace.
    if any(not ("!" <= character <= "~") for character in email):
        raise ValidationError(EMAIL_GUIDANCE, code="invalid_email")
    email = email.lower()
    try:
        if len(email) > 254:
            raise ValueError("Unsupported email characters")
        validate_email(email)
        domain = email.rsplit("@", 1)[1]
        if not domain.startswith("["):
            # Validate A-labels without changing the approved stored representation.
            idna.decode(domain)
    except (ValidationError, ValueError, idna.IDNAError) as error:
        raise ValidationError(EMAIL_GUIDANCE, code="invalid_email") from error
    return email
