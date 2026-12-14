"""Retrieve RBI rule chunks for a question or a transcript passage.

v0 baseline: Okapi BM25 over the clause-level chunks from ``sakshi.kb.chunk``, implemented here
in plain Python (a few hundred chunks need no index library). Dense or hybrid retrieval can be
added later as another class with the same ``search`` method (the ``Retriever`` protocol), so the
evaluation and the LLM step don't change.

Tokens: lower-cased runs of letters and digits in any script (Indic vowel signs included), a short
English stop-word list removed, and a crude suffix strip ("calls", "calling", "called" -> "call").
Hinglish and Banglish words only match when they are spelled as in the RBI text, so code-mixed
questions are expected to score lower; this is measured, not tuned away.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol

from sakshi.kb.chunk import Chunk

# Word characters plus the Indic blocks U+0900-U+0DFF (Devanagari to Sinhala), so that vowel
# signs and viramas stay inside their word.
_TOKEN_RE = re.compile("[\\w\\u0900-\\u0DFF]+")
_STOP = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have", "i", "in",
        "is", "it", "its", "of", "on", "or", "shall", "that", "the", "this", "to", "was", "were",
        "will", "with", "which", "who", "any", "such", "these", "those", "other", "than",
        "under", "can", "may",
    }
)  # fmt: skip
_SUFFIXES = ("ing", "ed", "es", "s")


def _stem(token: str) -> str:
    for suffix in _SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= 4:
            return token[: -len(suffix)]
    return token


def tokenize(text: str) -> list[str]:
    tokens = (t for t in _TOKEN_RE.findall(text.lower().replace("_", " ")))
    return [_stem(t) for t in tokens if t not in _STOP]


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float
    rank: int  # 1-based


class Retriever(Protocol):
    name: str

    def search(
        self, query: str, k: int = 5, source_ids: Iterable[str] | None = None
    ) -> list[Hit]: ...


class BM25Retriever:
    """Okapi BM25 (Robertson et al.), with the common defaults k1=1.5, b=0.75."""

    name = "bm25"

    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75) -> None:
        if not chunks:
            raise ValueError("BM25Retriever needs at least one chunk")
        self.chunks, self.k1, self.b = chunks, k1, b
        self._tf = [Counter(tokenize(f"{c.section}\n{c.text}")) for c in chunks]
        self._len = [sum(tf.values()) for tf in self._tf]
        self._avg_len = sum(self._len) / len(self._len) or 1.0
        df: Counter[str] = Counter()
        for tf in self._tf:
            df.update(tf.keys())
        n = len(chunks)
        # BM25 idf with +1 inside the log so that very common terms never get a negative weight.
        self._idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}

    @property
    def params(self) -> dict:
        return {"retriever": self.name, "k1": self.k1, "b": self.b}

    def score(self, query: str) -> list[float]:
        q_terms = tokenize(query)
        scores = []
        for tf, length in zip(self._tf, self._len, strict=True):
            norm = self.k1 * (1 - self.b + self.b * length / self._avg_len)
            s = 0.0
            for t in q_terms:
                f = tf.get(t, 0)
                if f:
                    s += self._idf[t] * f * (self.k1 + 1) / (f + norm)
            scores.append(s)
        return scores

    def search(self, query: str, k: int = 5, source_ids: Iterable[str] | None = None) -> list[Hit]:
        allowed = set(source_ids) if source_ids is not None else None
        scored = [
            (s, i)
            for i, s in enumerate(self.score(query))
            if s > 0 and (allowed is None or self.chunks[i].source_id in allowed)
        ]
        scored.sort(key=lambda x: (-x[0], x[1]))  # ties keep document order: deterministic
        return [Hit(self.chunks[i], s, r) for r, (s, i) in enumerate(scored[:k], start=1)]
