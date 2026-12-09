"""Word and character error rates for code-mixed (Bengali/Hindi + English) transcripts."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

import jiwer

# Latin punctuation plus the Bengali/Devanagari danda and double danda.
_PUNCT = re.compile(r"[।॥!\"#$%&'()*+,\-./:;<=>?@\[\\\]^_`{|}~“”‘’…]")
_SPACES = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """Lower-case Latin letters, unify Unicode forms, drop punctuation, collapse spaces.

    Scripts are kept as they are: a Bengali word and its romanised spelling count as
    different words. Report that limitation alongside any WER number.
    """
    text = unicodedata.normalize("NFC", text).lower()
    text = _PUNCT.sub(" ", text)
    return _SPACES.sub(" ", text).strip()


def script_of(token: str) -> str:
    """Rough script label for a token: 'latin', 'bengali', 'devanagari' or 'other'."""
    for ch in token:
        cp = ord(ch)
        if 0x0980 <= cp <= 0x09FF:
            return "bengali"
        if 0x0900 <= cp <= 0x097F:
            return "devanagari"
        if ch.isascii() and ch.isalpha():
            return "latin"
    return "other"


@dataclass(frozen=True)
class Scores:
    wer: float
    cer: float
    n_ref_words: int


def utterance_scores(reference: str, hypothesis: str) -> Scores:
    ref, hyp = normalize_text(reference), normalize_text(hypothesis)
    if not ref:
        raise ValueError("Reference transcript is empty after normalisation.")
    return Scores(
        wer=jiwer.wer(ref, hyp),
        cer=jiwer.cer(ref, hyp),
        n_ref_words=len(ref.split()),
    )


def corpus_scores(references: list[str], hypotheses: list[str]) -> Scores:
    """Corpus-level WER/CER (errors summed over all utterances, not averaged per utterance)."""
    if len(references) != len(hypotheses):
        raise ValueError("references and hypotheses must have the same length")
    refs = [normalize_text(r) for r in references]
    hyps = [normalize_text(h) for h in hypotheses]
    keep = [i for i, r in enumerate(refs) if r]
    refs = [refs[i] for i in keep]
    hyps = [hyps[i] for i in keep]
    if not refs:
        raise ValueError("No non-empty references to score.")
    return Scores(
        wer=jiwer.wer(refs, hyps),
        cer=jiwer.cer(refs, hyps),
        n_ref_words=sum(len(r.split()) for r in refs),
    )


def english_share(text: str) -> float:
    """Share of words written in Latin script: a quick code-mixing indicator for a transcript."""
    tokens = normalize_text(text).split()
    if not tokens:
        return 0.0
    return sum(script_of(t) == "latin" for t in tokens) / len(tokens)
