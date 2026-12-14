import pytest

from sakshi.rules import CallMetadata, Evidence, ViolationType, check_excessive_calling
from sakshi.rules.frequency_rules import EXCESSIVE_CALLING_RULE_ID


def meta(calls):
    return CallMetadata(call_id="t", calls_to_borrower_today=calls)


@pytest.mark.parametrize(
    "calls, limit, flagged",
    [
        (1, 3, False),
        (3, 3, False),  # equal to the limit is allowed
        (4, 3, True),
        (12, 3, True),
        (None, 3, False),  # call count unknown
        (12, None, False),  # check switched off (the default)
    ],
)
def test_threshold(calls, limit, flagged):
    assert (check_excessive_calling(meta(calls), limit) is not None) is flagged


def test_violation_fields_and_honest_reason():
    v = check_excessive_calling(meta(7), 3)
    assert v.type is ViolationType.EXCESSIVE_CALLING
    assert v.evidence == [Evidence.METADATA]
    assert v.rule_id == EXCESSIVE_CALLING_RULE_ID
    assert v.source_url.startswith("https://www.rbi.org.in/")
    assert "7 times" in v.reason and "3" in v.reason
    assert "not an RBI rule" in v.reason  # the limit is a project setting
    assert v.confidence < 1.0
    assert v.quote is None


def test_invalid_threshold():
    with pytest.raises(ValueError):
        check_excessive_calling(meta(2), 0)
