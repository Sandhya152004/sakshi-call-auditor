# Evaluation report

Every number below names its model, data version (manifest hash) and date. Add rows; do not overwrite.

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

## Violation detection (v0, 30 calls)

| Date | Pipeline version | Violation type | Precision | Recall | F1 | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

## Known issues

- Whisper large-v3-turbo with language auto-detect scores WER 1.58 / CER 1.13 on the first 100
  MUCS Bengali-English utterances (2026-12-09). Error rates above 1 mean heavy insertions; check
  the per-utterance CSV for repetition loops and wrong-language output, then rerun with
  `--language bn` before comparing models.
- MUCS references write English words in Latin script; a model that writes them in Bengali
  script is counted wrong by WER even when the word is right.
- The first 100 MUCS utterances come from a single recording, so `--limit 100` numbers are not
  representative; report the full test set before choosing a model to fine-tune.
