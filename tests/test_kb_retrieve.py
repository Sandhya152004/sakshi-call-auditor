import json

import pytest

from sakshi.config import PROJECT_ROOT
from sakshi.kb.chunk import Chunk
from sakshi.kb.download import looks_valid
from sakshi.kb.evaluate import (
    Expected,
    Question,
    evaluate,
    is_relevant,
    load_questions,
    questions_version,
)
from sakshi.kb.retrieve import BM25Retriever, tokenize


def _chunk(source, para, text, section=""):
    cid = f"{source}/para-{para}"
    return Chunk(cid, source, para, section, text, "https://example.invalid")


FAKE = [
    _chunk("cb", "454Y(4)", "Contact the borrower only between 08:00 hours and 19:00 hours."),
    _chunk("cb", "454Z(1)", "Harsh methods: use of minatory or abusive language."),
    _chunk(
        "cb", "454Z(6)", "Harassing relatives, referees, friends or co-workers of the borrower."
    ),
    _chunk(
        "cb", "454X", "The recovery agent shall carry an identity card and authorisation letter."
    ),
    _chunk("nbfc", "100Y(4)", "Contact the borrower only between 08:00 hours and 19:00 hours."),
    _chunk("fpc", "347", "The Fair Practices Code shall be put on the website."),
]


def test_tokenize_lowercases_strips_stopwords_and_suffixes():
    assert tokenize("The agent is Calling repeatedly") == ["agent", "call", "repeatedly"]
    assert tokenize("calls called") == ["call", "call"]
    assert tokenize("bus") == ["bus"]  # too short to strip
    # Indic scripts keep their vowel signs inside one token.
    assert tokenize("এজেন্ট বলছে") == ["এজেন্ট", "বলছে"]


def test_bm25_ranks_the_matching_clause_first():
    r = BM25Retriever(FAKE)
    hits = r.search("agent used abusive language", k=3)
    assert hits[0].chunk.para == "454Z(1)"
    assert [h.rank for h in hits] == list(range(1, len(hits) + 1))
    assert all(a.score >= b.score for a, b in zip(hits, hits[1:], strict=False))


def test_bm25_returns_only_matching_chunks_and_respects_source_filter():
    r = BM25Retriever(FAKE)
    assert r.search("zzz unknown words") == []
    hits = r.search("contact borrower 19:00 hours", k=5, source_ids=["nbfc"])
    assert [h.chunk.chunk_id for h in hits] == ["nbfc/para-100Y(4)"]


def test_bm25_is_deterministic_on_ties():
    r = BM25Retriever(FAKE)
    hits = r.search("contact borrower between hours", k=2)
    assert [h.chunk.source_id for h in hits] == ["cb", "nbfc"]  # same text: document order


def test_bm25_needs_chunks():
    with pytest.raises(ValueError):
        BM25Retriever([])


def test_relevance_accepts_subclauses_of_expected_paragraph():
    exp = [Expected("cb", "454Z")]
    assert is_relevant(_chunk("cb", "454Z(1)", ""), exp)
    assert is_relevant(_chunk("cb", "454Z", ""), exp)
    assert not is_relevant(_chunk("cb", "454ZA", ""), exp)
    assert not is_relevant(_chunk("nbfc", "454Z(1)", ""), exp)
    assert not is_relevant(_chunk("cb", "454Z", ""), [Expected("cb", "454Z(1)")])


class _FixedRetriever:
    """Returns a fixed ranking, so the metric arithmetic can be checked by hand."""

    name = "fixed"

    def __init__(self, ranking):
        self.ranking = ranking

    def search(self, query, k=5, source_ids=None):
        from sakshi.kb.retrieve import Hit

        return [Hit(c, 1.0, i) for i, c in enumerate(self.ranking[query][:k], start=1)]


def test_evaluate_recall_at_k_and_mrr():
    a, b, c, d = FAKE[0], FAKE[1], FAKE[2], FAKE[3]
    ranking = {
        "q-first": [a, b, c],  # relevant at rank 1
        "q-third": [b, c, a],  # relevant at rank 3
        "q-fifth": [b, c, d, FAKE[5], a],  # rank 5: outside top 3, counts for MRR
        "q-none": [b, c],  # never found
    }
    exp = [Expected("cb", "454Y")]
    qs = [
        Question(qid, qid, "en" if i < 2 else "hinglish", "dev", exp)
        for i, qid in enumerate(ranking)
    ]
    result = evaluate(_FixedRetriever(ranking), qs, k=3, mrr_depth=10)
    assert result["overall"] == {"n": 4, "recall@3": 0.5, "mrr": round((1 + 1 / 3 + 1 / 5) / 4, 3)}
    assert result["by_language"]["en"]["recall@3"] == 1.0
    assert result["by_language"]["hinglish"]["recall@3"] == 0.0
    assert [q["rank"] for q in result["questions"]] == [1, 3, 5, None]


def test_question_file_is_valid_and_points_to_known_sources():
    from sakshi.kb.download import load_sources

    qs = load_questions()
    source_ids = {s["id"] for s in load_sources()}
    assert 15 <= len(qs) <= 30
    assert {q.language for q in qs} == {"en", "hinglish", "banglish"}
    assert {q.split for q in qs} == {"dev", "test"}
    for q in qs:
        assert q.expected
        assert {e.source_id for e in q.expected} <= source_ids
    assert len(questions_version()) == 12


def test_question_file_is_marked_draft():
    text = (PROJECT_ROOT / "kb" / "eval" / "questions.yaml").read_text(encoding="utf-8")
    assert "draft – Sandhya to review" in text


def test_kb_eval_cli_on_fake_documents(tmp_path, capsys, monkeypatch):
    from sakshi import cli
    from sakshi.kb import chunk as chunk_mod

    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "doc-a.html").write_text(
        "<p>1. Contact the borrower only between 08:00 hours and 19:00 hours.</p>"
        "<p>2. No abusive language.</p>",
        encoding="utf-8",
    )
    questions = tmp_path / "q.yaml"
    questions.write_text(
        "questions:\n"
        "  - {id: a, language: en, split: dev, question: 'call at 21:00 hours?',"
        " expected: [{source_id: doc-a, para: '1'}]}\n"
        "  - {id: b, language: en, split: test, question: 'abusive language',"
        " expected: [{source_id: doc-a, para: '2'}]}\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(
        chunk_mod, "load_sources", lambda: [{"id": "doc-a", "url": "https://example.invalid"}]
    )
    out_dir = tmp_path / "out"
    cli.kb_eval_main(
        ["--questions", str(questions), "--raw-dir", str(raw), "--out-dir", str(out_dir)]
    )
    files = list(out_dir.glob("bm25_*.json"))
    assert len(files) == 1
    summary = json.loads(files[0].read_text(encoding="utf-8"))
    assert summary["overall"] == {"n": 2, "recall@3": 1.0, "mrr": 1.0}
    assert summary["retriever"] == "bm25" and len(summary["kb_version"]) == 12
    assert summary["data_version"] == questions_version(questions)
    assert summary["questions_file"] == str(questions)
    assert [q["rank"] for q in summary["questions"]] == [1, 1]
    assert "kb_version" in capsys.readouterr().out


def test_downloader_rejects_captcha_pages_and_fake_pdfs():
    assert looks_valid(b"%PDF-1.7 ...", "x.pdf")
    assert not looks_valid(b"<html>This question is for testing whether you are a human", "x.pdf")
    assert not looks_valid(b"<html>This question is for testing whether you are a human", "x.html")
    assert looks_valid(b"<html><p>1. Rule text</p></html>", "x.html")
    assert not looks_valid(b"", "x.html")
