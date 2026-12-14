"""Deterministic excessive-calling check from call metadata (number of calls to the borrower today).

RBI gives no number. The 2022 circular forbids "persistently calling the borrower" (footnote:
"for example - calling repeatedly") and the 2026 directions forbid "excessively calling", but
neither says how many calls are too many. The threshold here is therefore a PROJECT SETTING
(`SAKSHI_MAX_CALLS_PER_DAY`), not an RBI number. It is off by default (None): the approved label
guide and requirement FR-3 say not to invent a limit. See ADR-0017.

A flag from this check is never more than a hint for human review, so its confidence is kept low.
"""

from __future__ import annotations

from sakshi.rules.models import CallMetadata, Evidence, Violation, ViolationType
from sakshi.rules.sources import RBI_2022_CIRCULAR_URL, RBI_2022_PARA_2

EXCESSIVE_CALLING_RULE_ID = RBI_2022_PARA_2
EXCESSIVE_CALLING_SOURCE = RBI_2022_CIRCULAR_URL
EXCESSIVE_CALLING_CONFIDENCE = 0.5


def check_excessive_calling(meta: CallMetadata, max_calls_per_day: int | None) -> Violation | None:
    """Flag when calls_to_borrower_today is above max_calls_per_day.

    Returns None when the threshold is not set, the call count is unknown, or the count is within
    the threshold (a count equal to the threshold is allowed).
    """
    if max_calls_per_day is None or meta.calls_to_borrower_today is None:
        return None
    if max_calls_per_day < 1:
        raise ValueError("max_calls_per_day must be at least 1")
    count = meta.calls_to_borrower_today
    if count <= max_calls_per_day:
        return None
    return Violation(
        type=ViolationType.EXCESSIVE_CALLING,
        reason=(
            f"The borrower was called {count} times today, more than the {max_calls_per_day} "
            "set in Sakshi's settings. RBI forbids persistent or repeated calling but gives no "
            "number; this limit is a project setting, not an RBI rule. Needs human review."
        ),
        rule_id=EXCESSIVE_CALLING_RULE_ID,
        source_url=EXCESSIVE_CALLING_SOURCE,
        evidence=[Evidence.METADATA],
        start_s=0.0,
        confidence=EXCESSIVE_CALLING_CONFIDENCE,
    )
