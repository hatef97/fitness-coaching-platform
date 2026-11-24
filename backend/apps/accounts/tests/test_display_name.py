import json
from pathlib import Path

import pytest
from django.core.exceptions import ValidationError

from apps.accounts.validation import canonical_display_name

CASES = json.loads((Path(__file__).resolve().parents[3] / "tests/fixtures/display-names.json").read_text())
for case in CASES:
    if case["code_points"] is not None:
        case["input"] = "".join(chr(code_point) for code_point in case["code_points"])


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["case"])
def test_approved_shared_unicode_name_policy(case):
    if case["expected"] is None:
        with pytest.raises(ValidationError):
            canonical_display_name(case["input"])
    else:
        assert canonical_display_name(case["input"]) == case["expected"]
