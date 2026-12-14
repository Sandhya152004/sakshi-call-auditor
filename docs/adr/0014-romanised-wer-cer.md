# 14. Romanised (script-normalised) WER and CER for code-mixed ASR

Date: 2026-12-15 · Status: **proposed** (written during an unattended run; the owner to accept) · Implementation: done on branch `feat/translit-metric`, not yet run on real results

## Context
MUCS 2021 references write English words in Latin script. Whisper with `--language bn` writes them
in Bengali script ("slides" → "সলাইট"): of 253 Latin-script reference words in the first 100
utterances, the forced-Bengali output has 7 ([eval_report.md](../eval_report.md), Known issues).
Plain WER and CER count a correct word in the other script as fully wrong, so models that write
English in Latin script and models that do not can't be compared fairly.

How others handle it:
- **MUCS 2021** (Diwan et al., Interspeech 2021, [arXiv 2104.00235](https://arxiv.org/abs/2104.00235))
  reports WER and **T-WER**: an English reference word also counts as correct if the hypothesis
  has its native-script transliteration. The mapping list was made with Google's transliteration
  API and edited by hand, and used only on the blind test set. Bengali-English baselines: WER
  32.39-36.97, T-WER 31.42-36.00. The list isn't available to us, so we can't reproduce T-WER.
- **toWER** (Emond et al., "Transliteration based approaches to improve code-switched speech
  recognition performance", IEEE SLT 2018,
  [Google Research](https://research.google/pubs/transliteration-based-approaches-to-improve-code-switched-speech-recognition-performance/))
  maps all text to one writing system (with a weighted finite-state transliterator) and then
  computes WER.

## Decision
Add a toWER-style metric that needs no new dependency and runs on CPU:
`src/sakshi/eval/translit.py`, reported as `rwer` / `rcer` (per utterance) and `corpus_rwer` /
`corpus_rcer` (summary), with `romanizer_version`.

1. Normalise as for plain WER (`normalize_text`).
2. Romanise Devanagari, Bengali and Gujarati with one rule table (the three blocks share the
   ISCII-derived Unicode layout). Latin words pass through. The inherent vowel is not written
   ("সলাইট" → `slait`); Bengali ya-phala is dropped (`ব্যাংক` → `bank`); nukta letters are handled.
   Gujarati is included because the auto-detect Whisper run wrote Bengali speech in Gujarati
   script.
3. Apply a phonetic fold to both sides: x→ks, q→k, z→j, w→v, ph→f, drop the `h` of aspirated
   stops, collapse repeated letters (so long vowels = short vowels).
4. Score with jiwer as before, errors summed over the corpus.

Plain WER and CER stay the main numbers. Romanised numbers are reported **next to** them, never
instead, and carry `romanizer_version` (bump it whenever the table or fold changes).
`scripts/rescore_romanized.py` adds them to existing results without rerunning ASR.

## Limits
- **Lenient on native words.** The fold merges real Bengali/Hindi distinctions (dental vs
  retroflex t/d, three sibilants, vowel length, aspiration), so some genuine spelling errors
  become correct. rWER ≤ WER is expected even for monolingual Bengali. Read the gap between WER
  and rWER as "errors that are only about script or spelling", not as a better model.
- **English words rarely match exactly.** English spelling isn't phonetic: "slides" vs `slait`,
  "phone" (`fone`) vs `fon`, "computer" vs `kmpiutar`. rWER only credits exact matches
  ("plan", "bank"); rCER gives partial credit and is the more useful number for this problem.
- **Rule table, not a learned transliterator.** Bengali and Hindi schwa deletion, Bengali য as
  "j" vs "y", and anusvara before stops are approximated. No other Indic script is covered.
- **Not comparable with MUCS T-WER** or with published toWER numbers: different mapping, so
  never put rWER in the same column as a paper's T-WER.
- Not yet checked on real model outputs: the Whisper results CSVs weren't on the machine where
  this was written.

## Alternatives considered
- **Reproduce MUCS T-WER**: needs the hand-edited English→native mapping list, which isn't
  published with the dataset (as far as could be checked; UNVERIFIED).
- **`indic-transliteration` (ITRANS etc.) or Aksharamukha**: precise scheme conversion, but adds
  a dependency and keeps distinctions (long vowels, retroflex) that English spelling doesn't
  have, so cross-script matches would still fail. The fold would be needed anyway.
- **Neural transliteration (e.g. AI4Bharat IndicXlit) of English words into Bengali script**:
  closest to T-WER, but a model download and slower; reconsider in v1 if rCER proves too crude.

## Consequences
Summary JSON and per-utterance CSV gain extra fields; existing fields are unchanged. When the
owner accepts this ADR, the eval report can show WER, CER, rWER and rCER for each run.
