import pytest

from sakshi.eval.translit import (
    phonetic_fold,
    romanize,
    romanize_word,
    romanized_corpus_scores,
    romanized_utterance_scores,
)
from sakshi.eval.wer import utterance_scores


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("আপনার loan বাকি আছে।", "apnar loan baki ache"),  # Latin words pass through
        ("সলাইট", "slait"),  # inherent vowel not written
        ("ব্যাংক", "bank"),  # Bengali ya-phala dropped, anusvara -> n
        ("প্ল্যান", "plan"),
        ("प्लान", "plan"),  # Devanagari
        ("ভাড়া", "bara"),  # decomposed nukta: ড + ় -> r
        ("নিয়ে", "niye"),  # য + ় -> y
        ("উৎসব", "utsb"),  # khanda ta
        ("০১২", "012"),
        ("લેખા", "leka"),  # Gujarati
        ("Thank   YOU!", "tank you"),
    ],
)
def test_romanize(text, expected):
    assert romanize(text) == expected


def test_romanize_word_keeps_unknown_scripts():
    assert romanize_word("sy'n") == "sy'n"


def test_word_that_romanises_to_nothing_is_kept():
    assert romanize("্ ঁ") == "্ ঁ"  # lone virama and candrabindu


def test_phonetic_fold():
    assert phonetic_fold("phone") == "fone"
    assert phonetic_fold("aapnaar") == "apnar"
    assert phonetic_fold("zarur") == "jarur"


def test_same_word_in_other_script_is_correct_after_romanisation():
    ref, hyp = "bank er plan", "ব্যাংক এর প্ল্যান"
    assert utterance_scores(ref, hyp).wer == 1.0
    s = romanized_utterance_scores(ref, hyp)
    assert s.wer == 0.0 and s.cer == 0.0 and s.n_ref_words == 3


def test_near_miss_english_word_gets_partial_character_credit():
    plain = utterance_scores("slides", "সলাইট")
    roman = romanized_utterance_scores("slides", "সলাইট")
    assert plain.cer == 1.0
    assert roman.wer == 1.0  # still a word error: spellings differ
    assert roman.cer == pytest.approx(4 / 6)  # slides -> slait


def test_wrong_script_same_speech_scores_better():
    # Whisper auto-detect wrote Bengali speech in Gujarati script (eval_report.md).
    ref, hyp = "লেখার রং কালোতে", "લેખા રોં કાલો તે"
    assert romanized_utterance_scores(ref, hyp).cer < utterance_scores(ref, hyp).cer


def test_different_words_stay_wrong():
    assert romanized_utterance_scores("আমার টাকা", "তোমার বাড়ি").wer == 1.0


def test_corpus_sums_errors_and_skips_empty():
    refs = ["", "bank plan", "আমার টাকা"]
    hyps = ["x", "ব্যাংক প্ল্যান", "আমার বাড়ি"]  # 1 error over 4 words
    assert romanized_corpus_scores(refs, hyps).wer == pytest.approx(1 / 4)


def test_errors():
    with pytest.raises(ValueError):
        romanized_utterance_scores("।", "x")
    with pytest.raises(ValueError):
        romanized_corpus_scores(["a"], [])
    with pytest.raises(ValueError):
        romanized_corpus_scores([""], ["x"])
