# Evaluation report

Every number below names its model, data version (manifest hash) and date. Add rows; do not overwrite.
How results are produced and labelled (`final`, `exploratory`, `preliminary`):
[evaluation_protocol.md](evaluation_protocol.md).

## ASR baselines

### Test sets

| Name | Source | Data version | Utterances | Audio | Ref. words | English share | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `mucs_bn_test` | MUCS 2021 Bengali-English test (OpenSLR 104, CC BY-SA 4.0) | `10cc5154366a` | 4,275 | 7.0 h, 40 recordings | 38,562 | 0.330 | Frozen 2026-12-10 |
| `mucs_bn_test` first 100 (`--limit 100`) | as above | `0d029a6f8536` | 100 | one recording | | 0.254 | Smoke test only: single speaker and topic |

English share = share of reference words in Latin script. Built with
`scripts/make_manifest.py kaldi ... --segments-dir` (utterances cut from the 40 recordings using
the Kaldi `segments` file).

### Results

| Date | Model | Dataset | Data version | Utterances | WER | CER | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-09 | openai/whisper-large-v3-turbo | mucs_bn_test (first 100) | `0d029a6f8536` | 100 (998 words) | 1.578 | 1.133 | Colab T4, whisper-hf, language auto-detect, English share 0.254. WER > 1: hypotheses much longer than references (suspected repetition loops or wrong language/script); under investigation |
| 2026-12-09 | openai/whisper-large-v3-turbo | mucs_bn_test (first 100) | `0d029a6f8536` | 100 (998 words) | 1.506 | 0.954 | Colab T4, whisper-hf, `--language bn`, greedy. 99/100 in Bengali script; 12 clips loop (WER 0.960 without them) |

#### Status of the results above (note added 2026-12-14)

Both rows above are **exploratory**: they use only the first 100 utterances of the frozen test set
(one recording), and the second run's language setting (`--language bn`) was chosen after
inspecting the first run's test outputs. The figures "without loop clips" (1.047, 0.960) in Known
issues are post-hoc analyses on test data. The loop-guard threshold 4.0 was also chosen from
these test outputs, so any test-set run with it is **test-set-informed** until the threshold is
re-chosen on a development split (ADR-0010, task T5). The rows themselves are kept unchanged.

## Violation detection (v0: synthetic transcripts, 10 dev / 30 test)

Results here are on **synthetic** transcripts and are preliminary (single annotator). They are not
evidence of real-world performance.

| Date | Pipeline version | Prompt version | KB / catalog version | Data version | Violation type | Precision | Recall | F1 | Label | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | | | |

## Rule retrieval (knowledge base)

Question set: `kb/eval/questions.yaml` (draft, single author, not yet reviewed by Sandhya): 20
questions (10 English, 6 Hinglish, 4 Banglish), 12 dev / 8 test, written before the first run.
recall@3 = share of questions with an acceptable paragraph in the top 3; MRR over the top 10.
Command: `uv run sakshi-kb-eval [--split dev|test]`. KB: 6 sources from `kb/sources.yaml`
downloaded 2026-12-15 (the Ombudsman Scheme PDF is missing: CAPTCHA), 935 chunks.

| Date | Retriever | KB version | Data version | Split | Questions | recall@3 | MRR | Label | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-15 | BM25 (k1 1.5, b 0.75), in-memory | `cdbf130bf8e6` | `b5b3f25f5bfa` | dev | 12 | 0.667 | 0.537 | preliminary | Untuned baseline. en 0.833, Hinglish 1.000, Banglish 0.000 (n = 6 / 3 / 3) |
| 2026-12-15 | BM25 (k1 1.5, b 0.75), in-memory | `cdbf130bf8e6` | `b5b3f25f5bfa` | test | 8 | 0.625 | 0.458 | preliminary | Same run settings; en 0.750, Hinglish 0.667, Banglish 0.000 (n = 4 / 3 / 1) |
| 2026-12-15 | BM25 (k1 1.5, b 0.75), in-memory | `cdbf130bf8e6` | `b5b3f25f5bfa` | all | 20 | 0.650 | 0.506 | preliminary | Banglish 0 / 4 in the top 3; misses also on "father died" (rule says "bereavement") and "arrested, jail" (rule says "misleading representations") |

## Known issues

- Whisper large-v3-turbo with language auto-detect scores WER 1.58 / CER 1.13 on the first 100
  MUCS Bengali-English utterances (2026-12-09). Per-utterance diagnosis:
  - **Wrong language detection (main cause):** 53/100 hypotheses are in Gujarati script, 25 in
    Devanagari, 1 in Welsh, none in Bengali. Words are often phonetically right but in the wrong
    script (e.g. "লেখার রং কালোতে" → "લેખા રોં કાલો તે"), so WER is about 1 on most clips.
  - **Repetition loops:** 3 clips (ids ending 0027, 0052, 0053) produce 6-49x the reference
    length ("sy'n sy'n ...", "1-2-1-2 ..."). Without them corpus WER is 1.047.
  - Rerun with `--language bn` (2026-12-09, WER 1.506, CER 0.954): script fixed (99/100 in
    Bengali), but loops rose to 12 clips (e.g. "ক্র ক্র ক্র ...", "করুন করুন করুন ...").
    Without them WER is 0.960.
  - English words: references have 253 Latin-script words; forced-Bengali output has 7. Whisper
    writes English words in Bengali script ("slides" → "সলাইট"), and WER counts them wrong.
    A transliteration-aware metric is needed before comparing models fairly (v1).
  - Loop guard (notebook cell 5c): `--compression-ratio-threshold 4.0`, chosen by tokenizing
    both runs' outputs with the Whisper tokenizer. Correct Bengali references compress at
    most 2.66x, and every forced-Bengali output above 3.0x is a loop (min 6.4x). Whisper's
    usual 1.35 would re-decode nearly every Bengali clip. Caveat: chosen by looking at
    test-set outputs; confirm on a train/dev split before reporting a final number.
- MUCS segment boundaries are whole seconds, so many clips contain words of the neighbouring
  utterance (extra words at the start or end). This affects every model equally but sets a floor
  under WER on this test set.
- MUCS references write English words in Latin script; a model that writes them in Bengali
  script is counted wrong by WER even when the word is right.
- The first 100 MUCS utterances come from a single recording, so `--limit 100` numbers are not
  representative; report the full test set before choosing a model to fine-tune.
- Rule retrieval (BM25, 2026-12-15): Banglish questions written in Bengali words get no keyword
  overlap with the English RBI text (recall@3 0 / 4). Retrieval ignores applicability and dates,
  so the microfinance paragraph 410(2) (9:00–18:00) and paragraphs deleted on 2027-01-01 rank
  next to the current rule (ADR-0015).
