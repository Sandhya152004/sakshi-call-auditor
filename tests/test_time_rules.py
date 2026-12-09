from datetime import datetime, time
from zoneinfo import ZoneInfo

import pytest

from sakshi.rules import CallMetadata, ViolationType, check_calling_hours


def meta(dt):
    return CallMetadata(call_id="t", call_start=dt)


@pytest.mark.parametrize(
    "hh, mm, flagged",
    [
        (7, 59, True),
        (8, 0, False),
        (12, 30, False),
        (19, 0, False),  # exactly 7 pm is allowed
        (19, 1, True),
        (23, 45, True),
        (0, 5, True),
    ],
)
def test_calling_window_boundaries(hh, mm, flagged):
    result = check_calling_hours(meta(datetime(2026, 12, 9, hh, mm)))
    assert (result is not None) is flagged


def test_violation_fields():
    v = check_calling_hours(meta(datetime(2026, 12, 9, 21, 15)))
    assert v.type is ViolationType.CALL_OUTSIDE_HOURS
    assert "21:15" in v.reason and "after" in v.reason
    assert v.source_url.startswith("https://")
    assert v.confidence == 1.0


def test_unknown_start_time_is_not_flagged():
    assert check_calling_hours(CallMetadata(call_id="t")) is None


def test_aware_utc_time_is_converted_to_ist():
    # 14:00 UTC is 19:30 in India, so it is outside the window.
    utc = datetime(2026, 12, 9, 14, 0, tzinfo=ZoneInfo("UTC"))
    assert check_calling_hours(meta(utc)) is not None
    # 03:00 UTC is 08:30 in India, inside the window.
    assert check_calling_hours(meta(datetime(2026, 12, 9, 3, 0, tzinfo=ZoneInfo("UTC")))) is None


def test_custom_window():
    v = check_calling_hours(meta(datetime(2026, 12, 9, 7, 30)), window_start=time(7, 0))
    assert v is None
