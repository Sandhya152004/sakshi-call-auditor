"""Deterministic time-of-call check. No LLM needed: a rule this simple must never be guessed."""

from __future__ import annotations

from datetime import datetime, time
from zoneinfo import ZoneInfo

from sakshi.rules.models import CallMetadata, Evidence, Violation, ViolationType

CALLING_HOURS_RULE_ID = "rbi-recovery-calling-hours"
CALLING_HOURS_SOURCE = (
    "https://website.rbi.org.in/web/rbi/-/press-releases/"
    "outsourcing-of-financial-services-responsibilities-of-regulated-entities-"
    "employing-recovery-agents-54205"
)


def _to_local(dt: datetime, tz: str) -> datetime:
    """Aware datetimes are converted to the local zone; naive ones are taken as local already."""
    zone = ZoneInfo(tz)
    return dt.astimezone(zone) if dt.tzinfo else dt.replace(tzinfo=zone)


def check_calling_hours(
    meta: CallMetadata,
    window_start: time = time(8, 0),
    window_end: time = time(19, 0),
    tz: str = "Asia/Kolkata",
) -> Violation | None:
    """Flag a call that starts before window_start or after window_end (local time).

    A call starting exactly at window_end is allowed. Only the start time is checked in v0.
    Returns None when the call is inside the window or its start time is unknown.
    """
    if meta.call_start is None:
        return None

    local = _to_local(meta.call_start, tz)
    started = local.time().replace(tzinfo=None)
    if window_start <= started <= window_end:
        return None

    when = "before" if started < window_start else "after"
    limit = window_start if when == "before" else window_end
    return Violation(
        type=ViolationType.CALL_OUTSIDE_HOURS,
        reason=(
            f"The call started at {started.strftime('%H:%M')}, {when} "
            f"{limit.strftime('%H:%M')} local time, outside the permitted calling hours."
        ),
        rule_id=CALLING_HOURS_RULE_ID,
        source_url=CALLING_HOURS_SOURCE,
        evidence=[Evidence.METADATA],
        start_s=0.0,
        confidence=1.0,
    )
