import pytest

from sakshi.eval.wer import (
    corpus_scores,
    english_share,
    normalize_text,
    script_of,
    utterance_scores,
)


def test_normalize_drops_punctuation_and_danda():
    assert normalize_text("Apnar EMI  baki ache।") == "apnar emi baki ache"
    assert normalize_text("আপনার loan, এখনই!") == "আপনার loan এখনই"


def test_perfect_transcript_scores_zero():
    s = utterance_scores("আপনার EMI বাকি আছে", "আপনার emi বাকি আছে।")
    assert s.wer == 0.0 and s.cer == 0.0 and s.n_ref_words == 4


def test_one_substitution():
    s = utterance_scores("pay the amount today", "pay the money today")
    assert s.wer == pytest.approx(0.25)


def test_corpus_wer_sums_errors_not_averages():
    refs = ["a b c d", "e f"]
    hyps = ["a b c d", "x y"]  # 2 errors over 6 words
    assert corpus_scores(refs, hyps).wer == pytest.approx(2 / 6)


def test_corpus_skips_empty_references():
    assert corpus_scores(["", "a b"], ["zzz", "a b"]).wer == 0.0


def test_empty_reference_raises():
    with pytest.raises(ValueError):
        utterance_scores("।", "anything")


def test_script_detection_and_english_share():
    assert script_of("loan") == "latin"
    assert script_of("আপনার") == "bengali"
    assert script_of("आपका") == "devanagari"
    assert english_share("আপনার loan payment বাকি") == pytest.approx(0.5)
