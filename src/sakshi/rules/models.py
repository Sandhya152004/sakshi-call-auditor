"""Data models shared by every stage: what a call is and what a violation looks like."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class ViolationType(StrEnum):
    """Draft violation taxonomy for v0. See docs/label_guide.md for definitions."""

    CALL_OUTSIDE_HOURS = "call_outside_hours"
    THREAT_OR_INTIMIDATION = "threat_or_intimidation"
    ABUSIVE_LANGUAGE = "abusive_language"
    FALSE_OR_MISLEADING_CLAIM = "false_or_misleading_claim"
    THIRD_PARTY_CONTACT = "third_party_contact"
    PRIVACY_OR_HUMILIATION = "privacy_or_humiliation"
    NO_IDENTIFICATION = "no_identification"
    EXCESSIVE_CALLING = "excessive_calling"
    AGGRESSIVE_TONE = "aggressive_tone"
    OTHER = "other"


class Evidence(StrEnum):
    TEXT = "text"
    TONE = "tone"
    METADATA = "metadata"


class CallMetadata(BaseModel):
    call_id: str
    call_start: datetime | None = Field(
        default=None, description="When the call started. Naive times are read as local time."
    )
    duration_s: float | None = None
    calls_to_borrower_today: int | None = None


class Violation(BaseModel):
    type: ViolationType
    reason: str = Field(description="Plain-language explanation shown to the user.")
    rule_id: str = Field(description="Id of the rule in the knowledge base (kb/sources.yaml).")
    source_url: str | None = None
    evidence: list[Evidence] = Field(default_factory=list)
    quote: str | None = Field(default=None, description="Exact transcript words, if any.")
    start_s: float | None = None
    end_s: float | None = None
    speaker: str | None = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
