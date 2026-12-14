"""Lexicon text rules: threats, abuse, humiliation, third-party contact, missing identification.

A deterministic first pass over the transcript, before the LLM step (never instead of it). Phrases
come from config/lexicon.yaml, a DRAFT that a Bengali/Hindi speaker must review. Matching rules are
explained at the top of that file. Each hit returns the verbatim segment text as the quote, with
the segment's timestamps, the catalog rule id and the official source link.

Limits (see ADR-0017): no understanding of negation or context, no speaker information (v0 has no
diarization, so a borrower's words can be flagged too), and ASR spelling errors hide phrases. Every
finding is therefore a *possible* issue with confidence below 1, meant for human review.
"""

from __future__ import annotations

import functools
import re
import unicodedata
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, field_validator

from sakshi.asr.base import Segment, Transcript
from sakshi.rules.models import Evidence, Violation, ViolationType
from sakshi.rules.sources import RBI_2022_CIRCULAR_URL, RBI_2022_PARA_2

# Violation types the lexicon may define, and the rule each one cites. All are covered by para 2
# of the 2022 circular (intimidation or harassment, verbal or physical: privacy of family,
# referees and friends; public humiliation; threatening and/or anonymous calls).
LEXICON_TYPES = (
    ViolationType.THREAT_OR_INTIMIDATION,
    ViolationType.ABUSIVE_LANGUAGE,
    ViolationType.PRIVACY_OR_HUMILIATION,
    ViolationType.THIRD_PARTY_CONTACT,
)
TEXT_RULE_IDS: dict[ViolationType, str] = {
    **{t: RBI_2022_PARA_2 for t in LEXICON_TYPES},
    ViolationType.NO_IDENTIFICATION: RBI_2022_PARA_2,  # "anonymous calls"
}
TEXT_RULE_SOURCE = RBI_2022_CIRCULAR_URL

_LABELS = {
    ViolationType.THREAT_OR_INTIMIDATION: "threat or intimidation",
    ViolationType.ABUSIVE_LANGUAGE: "abusive language",
    ViolationType.PRIVACY_OR_HUMILIATION: "threat of public humiliation or privacy breach",
    ViolationType.THIRD_PARTY_CONTACT: "contact with third parties about the debt",
}

# "*" alone in a phrase: one to four words of anything.
_GAP = r"\S+(?:\s+\S+){0,3}"


class PhraseCategory(BaseModel):
    confidence: float = Field(ge=0.0, le=1.0)
    phrases: dict[str, list[str]] = Field(description="Phrase lists grouped by language/script.")


class IdentificationPhrases(BaseModel):
    confidence: float = Field(ge=0.0, le=1.0)
    name_phrases: dict[str, list[str]]
    lender_phrases: dict[str, list[str]]


class Lexicon(BaseModel):
    version: str
    status: str
    categories: dict[ViolationType, PhraseCategory]
    identification: IdentificationPhrases | None = None

    @field_validator("categories")
    @classmethod
    def _only_text_types(cls, v: dict[ViolationType, PhraseCategory]):
        wrong = [t.value for t in v if t not in LEXICON_TYPES]
        if wrong:
            raise ValueError(f"lexicon categories not supported: {wrong}")
        return v


def load_lexicon(path: Path | str | None = None) -> Lexicon:
    """Read the lexicon YAML (default: the path in settings, config/lexicon.yaml)."""
    if path is None:
        from sakshi.config import get_settings

        path = get_settings().lexicon_path
    with open(path, encoding="utf-8") as f:
        return Lexicon.model_validate(yaml.safe_load(f))


def normalize(text: str, keep_star: bool = False) -> str:
    """NFC, case-folded, punctuation and symbols turned into spaces, zero-width marks removed."""
    out = []
    for ch in unicodedata.normalize("NFC", text).casefold():
        cat = unicodedata.category(ch)
        if keep_star and ch == "*":
            out.append(ch)
        elif cat == "Cf":  # zero-width joiner / non-joiner
            continue
        elif cat[0] in "PSZ" or ch.isspace():
            out.append(" ")
        else:
            out.append(ch)
    return " ".join("".join(out).split())


@functools.lru_cache(maxsize=4096)
def compile_phrase(phrase: str) -> re.Pattern[str]:
    """Turn a lexicon phrase into a regex over normalized text (whole words, adjacent)."""
    parts = []
    for token in normalize(phrase, keep_star=True).split():
        if token == "*":
            parts.append(_GAP)
        else:
            parts.append(r"\S*".join(re.escape(piece) for piece in token.split("*")))
    if not parts:
        raise ValueError(f"empty lexicon phrase: {phrase!r}")
    return re.compile(r"(?<!\S)" + r"\s+".join(parts) + r"(?!\S)")


def _all_phrases(groups: dict[str, list[str]]) -> list[str]:
    return [p for phrases in groups.values() for p in phrases]


def find_phrase(text: str, phrases: list[str]) -> str | None:
    """Return the first phrase (in lexicon order) found in text, or None."""
    norm = normalize(text)
    for phrase in phrases:
        if compile_phrase(phrase).search(norm):
            return phrase
    return None


def _segments(transcript: Transcript) -> list[Segment]:
    segs = transcript.segments or [Segment(None, None, transcript.text)]
    return [s for s in segs if s.text and s.text.strip()]


def check_lexicon(transcript: Transcript, lexicon: Lexicon) -> list[Violation]:
    """One Violation per (segment, category) whose text contains a lexicon phrase."""
    found: list[Violation] = []
    for seg in _segments(transcript):
        for vtype, cat in lexicon.categories.items():
            phrase = find_phrase(seg.text, _all_phrases(cat.phrases))
            if phrase is None:
                continue
            found.append(
                Violation(
                    type=vtype,
                    reason=(
                        f'Possible {_LABELS[vtype]}: the words match the phrase "{phrase}" in '
                        f"Sakshi's draft lexicon (version {lexicon.version}). Speaker unknown; "
                        "needs human review."
                    ),
                    rule_id=TEXT_RULE_IDS[vtype],
                    source_url=TEXT_RULE_SOURCE,
                    evidence=[Evidence.TEXT],
                    quote=seg.text.strip(),
                    start_s=seg.start_s,
                    end_s=seg.end_s,
                    confidence=cat.confidence,
                )
            )
    return found


def check_identification(transcript: Transcript, lexicon: Lexicon) -> Violation | None:
    """Flag a call in which the caller never states a name or never states the lender.

    Returns None when the lexicon has no identification section or the transcript is empty.
    """
    ident = lexicon.identification
    segs = _segments(transcript)
    if ident is None or not segs:
        return None

    def said(groups: dict[str, list[str]]) -> bool:
        phrases = _all_phrases(groups)
        return any(find_phrase(s.text, phrases) for s in segs)

    missing = [
        what
        for what, groups in (("a name", ident.name_phrases), ("the lender", ident.lender_phrases))
        if not said(groups)
    ]
    if not missing:
        return None
    return Violation(
        type=ViolationType.NO_IDENTIFICATION,
        reason=(
            f"No phrase stating {' or '.join(missing)} was found anywhere in the transcript "
            f"(draft lexicon version {lexicon.version}). The caller may not have identified "
            "themselves; this can also be an ASR error in the greeting. Needs human review."
        ),
        rule_id=TEXT_RULE_IDS[ViolationType.NO_IDENTIFICATION],
        source_url=TEXT_RULE_SOURCE,
        evidence=[Evidence.TEXT],
        start_s=segs[0].start_s,
        end_s=segs[-1].end_s,
        confidence=ident.confidence,
    )


def check_text_rules(transcript: Transcript, lexicon: Lexicon | None = None) -> list[Violation]:
    """Run every lexicon rule. Loads the configured lexicon when none is given."""
    lexicon = lexicon or load_lexicon()
    found = check_lexicon(transcript, lexicon)
    missing_id = check_identification(transcript, lexicon)
    if missing_id is not None:
        found.append(missing_id)
    return found
