"""Retrieval evaluation: recall@k and MRR on kb/eval/questions.yaml.

A question lists one or more acceptable answers (``expected``: source id + paragraph), because
the same rule often appears in several documents (the 2022 circular, the 2025 directions, the
2026 amendments). A retrieved chunk is relevant when its source matches and its paragraph is the
expected one or a sub-clause of it: expected ``454Z`` accepts ``454Z`` and ``454Z(4)``; expected
``454Z(4)`` accepts only ``454Z(4)``.

- recall@k: share of questions with at least one relevant chunk in the top k (often called hit
  rate or success@k; with one acceptable answer it equals recall@k).
- MRR: mean of 1/rank of the first relevant chunk within ``mrr_depth`` results, else 0.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from sakshi.config import PROJECT_ROOT
from sakshi.kb.chunk import Chunk
from sakshi.kb.retrieve import Retriever

QUESTIONS = PROJECT_ROOT / "kb" / "eval" / "questions.yaml"


@dataclass(frozen=True)
class Expected:
    source_id: str
    para: str


@dataclass(frozen=True)
class Question:
    id: str
    text: str
    language: str
    split: str
    expected: list[Expected] = field(default_factory=list)


def load_questions(path: Path = QUESTIONS) -> list[Question]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    out = []
    for q in data["questions"]:
        exp = [Expected(e["source_id"], str(e["para"])) for e in q["expected"]]
        if not exp:
            raise ValueError(f"question {q['id']} has no expected source")
        out.append(Question(q["id"], q["question"], q["language"], q["split"], exp))
    ids = [q.id for q in out]
    if len(ids) != len(set(ids)):
        raise ValueError("question ids must be unique")
    return out


def questions_version(path: Path = QUESTIONS) -> str:
    """Short hash of the question file: the data version of a retrieval result."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]


def is_relevant(chunk: Chunk, expected: list[Expected]) -> bool:
    return any(
        chunk.source_id == e.source_id
        and (chunk.para == e.para or chunk.para.startswith(f"{e.para}("))
        for e in expected
    )


def evaluate(
    retriever: Retriever, questions: list[Question], k: int = 3, mrr_depth: int = 10
) -> dict:
    """Overall and per-language recall@k and MRR, plus per-question ranks (None = not found)."""
    per_question = []
    for q in questions:
        hits = retriever.search(q.text, k=max(k, mrr_depth))
        rank = next((h.rank for h in hits if is_relevant(h.chunk, q.expected)), None)
        per_question.append(
            {
                "id": q.id,
                "language": q.language,
                "split": q.split,
                "rank": rank,
                "top": [h.chunk.chunk_id for h in hits[:k]],
            }
        )

    def summarise(rows: list[dict]) -> dict:
        n = len(rows)
        if not n:
            return {"n": 0}
        found = sum(1 for r in rows if r["rank"] is not None and r["rank"] <= k)
        rr = sum(1 / r["rank"] for r in rows if r["rank"] is not None and r["rank"] <= mrr_depth)
        return {"n": n, f"recall@{k}": round(found / n, 3), "mrr": round(rr / n, 3)}

    by_language = {
        lang: summarise([r for r in per_question if r["language"] == lang])
        for lang in sorted({r["language"] for r in per_question})
    }
    return {
        "k": k,
        "mrr_depth": mrr_depth,
        "overall": summarise(per_question),
        "by_language": by_language,
        "questions": per_question,
    }
