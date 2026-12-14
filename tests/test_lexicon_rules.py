import pytest
from pydantic import ValidationError

from sakshi.asr.base import Segment, Transcript
from sakshi.config import get_settings
from sakshi.rules import (
    Evidence,
    Lexicon,
    ViolationType,
    check_identification,
    check_lexicon,
    check_text_rules,
    load_lexicon,
)
from sakshi.rules.lexicon_rules import TEXT_RULE_IDS, compile_phrase, find_phrase, normalize

V = ViolationType


@pytest.fixture(scope="module")
def lex() -> Lexicon:
    """The shipped draft lexicon (config/lexicon.yaml)."""
    return load_lexicon(get_settings().lexicon_path)


def one(text, start=1.0, end=4.0) -> Transcript:
    return Transcript(text=text, segments=[Segment(start, end, text)])


def types(violations):
    return {v.type for v in violations}


# --- matching mechanics -------------------------------------------------------------------


def test_normalize_folds_case_and_punctuation():
    assert normalize("Office-e PHONE korbo!!") == "office e phone korbo"
    assert normalize("পুলিশ নিয়ে আসব।") == normalize("পুলিশ নিয়ে আসব")
    assert normalize("a*b", keep_star=True) == "a*b"


def test_suffix_wildcard_and_whole_words():
    assert compile_phrase("pathab*").search("police pathabo")
    assert compile_phrase("sala").search("tui sala") is not None
    assert compile_phrase("sala").search("salaam sir") is None  # no match inside a word
    assert compile_phrase("chor hai").search("chor do bhai") is None


def test_gap_wildcard_spans_one_to_four_words():
    p = compile_phrase("ami * bolchi")
    assert p.search("ami rahul bolchi")
    assert p.search("ami rahul sen sakshi finance bolchi")  # four words: still allowed
    assert p.search("ami rahul sen sakshi finance ltd bolchi") is None  # five: too far
    assert p.search("ami bolchi") is None


def test_bengali_nukta_forms_match_either_way():
    # ড় can be one code point (U+09DC) or ড + nukta; NFC makes them equal.
    assert find_phrase("বাড়িতে লোক পাঠাবো", ["বাড়িতে লোক পাঠা*"])


# --- positive examples, code-mixed --------------------------------------------------------


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Kal police niye aschi apnar barite", V.THREAT_OR_INTIMIDATION),  # Banglish
        ("কাল পুলিশ নিয়ে আসব", V.THREAT_OR_INTIMIDATION),  # Bengali script (Whisper style)
        ("কাল police নিয়ে আসছি", V.THREAT_OR_INTIMIDATION),  # MUCS style, mixed script
        ("Paise nahi diye to jail bhejwa denge", V.THREAT_OR_INTIMIDATION),  # Hinglish
        ("पैसे नहीं दिए तो पुलिस भेज देंगे", V.THREAT_OR_INTIMIDATION),  # Devanagari
        ("Pay today or we will send the police.", V.THREAT_OR_INTIMIDATION),
        ("Tumi ekta chor kothakar", V.ABUSIVE_LANGUAGE),
        ("Besharam aadmi, paise kab doge?", V.ABUSIVE_LANGUAGE),
        ("নির্লজ্জ লোক, টাকা দিচ্ছেন না", V.ABUSIVE_LANGUAGE),
        ("Apnar photo facebook e post kore debo", V.PRIVACY_OR_HUMILIATION),
        ("आपकी photo facebook पर डाल देंगे", V.PRIVACY_OR_HUMILIATION),
        ("Sobar samne apnake lojja dibo", V.PRIVACY_OR_HUMILIATION),
        ("Apnar office-e phone korbo kal", V.THIRD_PARTY_CONTACT),
        ("Aapke boss ko bata denge sab", V.THIRD_PARTY_CONTACT),
        ("আপনার অফিসে ফোন করব", V.THIRD_PARTY_CONTACT),
    ],
)
def test_flags_code_mixed_phrases(lex, text, expected):
    found = check_lexicon(one(text), lex)
    assert expected in types(found)


def test_violation_carries_evidence(lex):
    t = Transcript(
        text="Namaskar. Kal police niye aschi.",
        segments=[Segment(0.0, 1.5, "Namaskar."), Segment(1.5, 4.2, " Kal police niye aschi. ")],
    )
    [v] = check_lexicon(t, lex)
    assert v.type is V.THREAT_OR_INTIMIDATION
    assert v.quote == "Kal police niye aschi."
    assert v.quote in t.text  # verbatim (FR-8)
    assert (v.start_s, v.end_s) == (1.5, 4.2)
    assert v.evidence == [Evidence.TEXT]
    assert v.rule_id == TEXT_RULE_IDS[V.THREAT_OR_INTIMIDATION]
    assert v.source_url.startswith("https://www.rbi.org.in/")
    assert 0 < v.confidence < 1
    assert "police niye as*" in v.reason


def test_one_segment_can_break_two_rules(lex):
    found = check_lexicon(one("Besharam, tomar office e phone korbo"), lex)
    assert types(found) == {V.ABUSIVE_LANGUAGE, V.THIRD_PARTY_CONTACT}


def test_transcript_without_segments_uses_full_text(lex):
    [v] = check_lexicon(Transcript(text="Jail bhej denge"), lex)
    assert v.quote == "Jail bhej denge"
    assert v.start_s is None


# --- negative examples: polite or firm-but-lawful calls must not be flagged ---------------

POLITE = [
    "Namaskar, ami Priya bolchi Sakshi Finance theke. Apnar EMI 5 tarikh e due chilo, "
    "please jodi aaj pay korte paren.",
    "নমস্কার, আমি Priya বলছি Sakshi Finance থেকে। আপনার EMI due আছে, please সময়মতো pay করবেন।",
    "Namaste sir, main Rahul bol raha hoon ABC Finance se. Aapki EMI pending hai, "
    "kripya kal tak payment kar dijiye.",
    "नमस्ते, मैं राहुल बोल रहा हूँ ABC Finance से। आपकी EMI pending है, please कल तक payment कर दीजिए।",
    "Good morning, this is Anita calling from XYZ Bank about your overdue EMI. If it stays "
    "unpaid, the bank may start legal proceedings as per your loan agreement.",
    "Payment na hole bank niyom onujayi legal notice pathate pare, ami shudhu janiye rakhchi.",
    "Hum aapke ghar nahi aayenge, aap online pay kar sakte hain. Salaam sir.",
    "Rahul ji ghar par nahi hain? Koi baat nahi, main baad mein call karunga.",
    "Chor do bhai, kal baat karte hain.",
]


@pytest.mark.parametrize("text", POLITE)
def test_polite_reminders_are_not_flagged(lex, text):
    assert check_lexicon(one(text), lex) == []


def test_polite_call_with_identification_has_no_findings(lex):
    t = Transcript(
        text=POLITE[0],
        segments=[Segment(0.0, 6.0, POLITE[0]), Segment(6.0, 8.0, "Dhonnobad.")],
    )
    assert check_text_rules(t, lex) == []


# --- missing identification ---------------------------------------------------------------


@pytest.mark.parametrize("text", POLITE[:5])
def test_identified_callers_pass(lex, text):
    assert check_identification(one(text), lex) is None


def test_anonymous_call_is_flagged(lex):
    t = Transcript(
        text="Paisa kab doge? Kal tak chahiye.",
        segments=[Segment(0.0, 2.0, "Paisa kab doge?"), Segment(2.0, 5.5, "Kal tak chahiye.")],
    )
    v = check_identification(t, lex)
    assert v.type is V.NO_IDENTIFICATION
    assert "a name" in v.reason and "the lender" in v.reason
    assert (v.start_s, v.end_s) == (0.0, 5.5)
    assert v.quote is None
    assert v.confidence <= 0.5


def test_name_without_lender_is_flagged(lex):
    v = check_identification(one("Main Rahul bol raha hoon, EMI kab bharoge?"), lex)
    assert v is not None
    assert "the lender" in v.reason and "a name" not in v.reason


def test_empty_transcript_is_not_flagged(lex):
    assert check_identification(Transcript(text="  "), lex) is None


# --- lexicon file -------------------------------------------------------------------------


def test_shipped_lexicon_is_marked_draft(lex):
    assert "draft" in lex.status.lower() and "review" in lex.status.lower()
    assert set(lex.categories) == {
        V.THREAT_OR_INTIMIDATION,
        V.ABUSIVE_LANGUAGE,
        V.PRIVACY_OR_HUMILIATION,
        V.THIRD_PARTY_CONTACT,
    }
    assert lex.identification is not None


def test_every_shipped_phrase_compiles(lex):
    groups = [c.phrases for c in lex.categories.values()]
    groups += [lex.identification.name_phrases, lex.identification.lender_phrases]
    for g in groups:
        for phrases in g.values():
            for p in phrases:
                compile_phrase(p)


def test_unsupported_category_is_rejected():
    with pytest.raises(ValidationError):
        Lexicon.model_validate(
            {
                "version": "x",
                "status": "draft",
                "categories": {"call_outside_hours": {"confidence": 0.5, "phrases": {}}},
            }
        )


def test_default_lexicon_loads_from_settings():
    assert load_lexicon().version
