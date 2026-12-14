"""Script-normalised (romanised) WER and CER for code-mixed transcripts.

MUCS references write English words in Latin script, while an ASR model may write the same word
in Bengali or Devanagari script ("slides" -> "সলাইট"). Plain WER/CER count such a word as wrong.
Here both reference and hypothesis are first mapped into one writing system (lower-case ASCII
Latin) and then scored, in the spirit of transliteration-optimised WER (toWER, Emond et al.,
IEEE SLT 2018). See docs/adr/0014-romanised-wer-cer.md for the method, its limits and sources.

The romaniser is a small rule-based table, not a learned transliterator:
- Devanagari, Bengali and Gujarati share the ISCII-derived Unicode layout, so one table keyed on
  the offset inside each block covers all three (Gujarati matters because Whisper with language
  auto-detect wrote Bengali speech in Gujarati script).
- The inherent vowel of a consonant is not written ("সলাইট" -> "slait"): schwa deletion rules
  differ between Bengali and Hindi, and English loan words rarely have a vowel there.
- A phonetic fold then removes distinctions that English spelling and Indic script do not share
  (aspiration, vowel length, doubled letters, ph/f, z/j, w/v ...). It is applied to both sides.

Romanised scores are lenient by design and are reported next to plain WER/CER, never instead.
"""

from __future__ import annotations

import re

import jiwer

from sakshi.eval.wer import Scores, normalize_text

# Bump when the table or the fold changes: romanised scores from different versions differ.
ROMANIZER_VERSION = "1"

# Unicode blocks with the shared ISCII layout that we romanise.
_BLOCKS = {0x0900: "devanagari", 0x0980: "bengali", 0x0A80: "gujarati"}

# Offset inside the block -> romanisation. Distinctions such as retroflex vs dental, or the
# three sibilants, are kept where ASCII allows and dropped where it does not (t/T both "t").
_SIGNS = {0x01: "", 0x02: "n", 0x03: "h"}  # candrabindu (nasalisation), anusvara, visarga
_VOWELS = {
    0x05: "a", 0x06: "aa", 0x07: "i", 0x08: "ii", 0x09: "u", 0x0A: "uu", 0x0B: "ri",
    0x0C: "li", 0x0D: "e", 0x0E: "e", 0x0F: "e", 0x10: "ai", 0x11: "o", 0x12: "o",
    0x13: "o", 0x14: "au", 0x60: "ri", 0x61: "li",
}  # fmt: skip
_VOWEL_SIGNS = {
    0x3E: "aa", 0x3F: "i", 0x40: "ii", 0x41: "u", 0x42: "uu", 0x43: "ri", 0x44: "ri",
    0x45: "e", 0x46: "e", 0x47: "e", 0x48: "ai", 0x49: "o", 0x4A: "o", 0x4B: "o",
    0x4C: "au", 0x62: "li", 0x63: "li",
}  # fmt: skip
_CONSONANTS = {
    0x15: "k", 0x16: "kh", 0x17: "g", 0x18: "gh", 0x19: "n",
    0x1A: "ch", 0x1B: "chh", 0x1C: "j", 0x1D: "jh", 0x1E: "n",
    0x1F: "t", 0x20: "th", 0x21: "d", 0x22: "dh", 0x23: "n",
    0x24: "t", 0x25: "th", 0x26: "d", 0x27: "dh", 0x28: "n", 0x29: "n",
    0x2A: "p", 0x2B: "ph", 0x2C: "b", 0x2D: "bh", 0x2E: "m",
    0x2F: "y", 0x30: "r", 0x31: "r", 0x32: "l", 0x33: "l", 0x34: "l", 0x35: "v",
    0x36: "sh", 0x37: "sh", 0x38: "s", 0x39: "h",
    # Precomposed nukta letters (Devanagari qa ... yya; Bengali rra, rha, yya).
    0x58: "k", 0x59: "kh", 0x5A: "g", 0x5B: "z", 0x5C: "r", 0x5D: "rh", 0x5E: "f",
    0x5F: "y",
}  # fmt: skip
# Consonant + nukta (U+093C / U+09BC / U+0ABC) written as two code points.
_NUKTA = {
    0x15: "k", 0x16: "kh", 0x17: "g", 0x1C: "z", 0x21: "r", 0x22: "rh", 0x2B: "f", 0x2F: "y",
}  # fmt: skip
_NUKTA_OFFSET, _VIRAMA_OFFSET = 0x3C, 0x4D
# Bengali only: য is pronounced "j" on its own; as ya-phala (virama + য) it mostly marks a vowel
# change or doubling ("ব্যাংক" = bank), so it is dropped there. ৎ (khanda ta) is "t".
_BENGALI_YA, _BENGALI_EXTRA = 0x2F, {0x4E: "t"}  # U+09CE

_FOLDS = [
    (re.compile(r"x"), "ks"),
    (re.compile(r"q"), "k"),
    (re.compile(r"z"), "j"),
    (re.compile(r"w"), "v"),
    (re.compile(r"ph"), "f"),
    (re.compile(r"([kgcjtdpb])h"), r"\1"),  # drop aspiration: "th" -> "t", "ch" -> "c"
    (re.compile(r"(.)\1+"), r"\1"),  # doubled letters and long vowels: "aa" -> "a"
]


def _block(ch: str) -> tuple[int, str] | None:
    cp = ord(ch)
    for start, script in _BLOCKS.items():
        if start <= cp < start + 0x80:
            return cp - start, script
    return None


def romanize_word(word: str) -> str:
    """Romanise one token from Devanagari, Bengali or Gujarati; other characters pass through."""
    out: list[str] = []
    prev_offset: int | None = None  # offset of the previous character if it was a consonant
    after_virama = False
    for ch in word:
        info = _block(ch)
        if info is None:
            out.append(ch)
            prev_offset, after_virama = None, False
            continue
        off, script = info
        if script == "bengali" and off == _BENGALI_YA:
            out.append("" if after_virama else "j")
        elif off == _NUKTA_OFFSET:
            if prev_offset in _NUKTA and out:
                out[-1] = _NUKTA[prev_offset]
        elif off in _CONSONANTS:
            out.append(_CONSONANTS[off])
        elif off in _VOWEL_SIGNS:
            out.append(_VOWEL_SIGNS[off])
        elif off in _VOWELS:
            out.append(_VOWELS[off])
        elif off in _SIGNS:
            out.append(_SIGNS[off])
        elif 0x66 <= off <= 0x6F:  # digits
            out.append(str(off - 0x66))
        elif script == "bengali" and off in _BENGALI_EXTRA:
            out.append(_BENGALI_EXTRA[off])
        # Anything else (virama, avagraha, Bengali au length mark ...) writes nothing.
        prev_offset = off if off in _CONSONANTS else None
        after_virama = off == _VIRAMA_OFFSET
    return "".join(out)


def phonetic_fold(word: str) -> str:
    """Drop spelling distinctions that Latin-script English and romanised Indic text don't share."""
    for pattern, repl in _FOLDS:
        word = pattern.sub(repl, word)
    return word


def romanize(text: str) -> str:
    """Normalise (wer.normalize_text), romanise every word and apply the phonetic fold.

    A word that would romanise to nothing (e.g. a lone virama) is kept as written, so the
    romanised text is empty only when the normalised text is: rWER never fails where WER works.
    """
    return " ".join(phonetic_fold(romanize_word(w)) or w for w in normalize_text(text).split())


def romanized_utterance_scores(reference: str, hypothesis: str) -> Scores:
    """WER/CER after mapping both sides to one script (rWER / rCER)."""
    ref, hyp = romanize(reference), romanize(hypothesis)
    if not ref:
        raise ValueError("Reference transcript is empty after romanisation.")
    return Scores(wer=jiwer.wer(ref, hyp), cer=jiwer.cer(ref, hyp), n_ref_words=len(ref.split()))


def romanized_corpus_scores(references: list[str], hypotheses: list[str]) -> Scores:
    """Corpus-level rWER/rCER (errors summed over utterances); skips empty references."""
    if len(references) != len(hypotheses):
        raise ValueError("references and hypotheses must have the same length")
    pairs = [(romanize(r), romanize(h)) for r, h in zip(references, hypotheses, strict=True)]
    pairs = [(r, h) for r, h in pairs if r]
    if not pairs:
        raise ValueError("No non-empty references to score.")
    refs, hyps = [r for r, _ in pairs], [h for _, h in pairs]
    return Scores(
        wer=jiwer.wer(refs, hyps),
        cer=jiwer.cer(refs, hyps),
        n_ref_words=sum(len(r.split()) for r in refs),
    )
