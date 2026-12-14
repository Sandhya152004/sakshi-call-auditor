# Evaluation protocol

How numbers are produced so they can be trusted and reproduced. Results go in
[eval_report.md](eval_report.md) (append-only).

## 1. Splits

| Split | Use | Rule |
| --- | --- | --- |
| **train** | Fine-tuning (v1) | — |
| **dev** (development) | Choosing models, decoding settings, thresholds, prompts | Use as often as needed |
| **test** | Final numbers | Frozen. Never used to choose anything. Each reported configuration is run on it once |

Splits are made by **recording and speaker**: no recording and, where known, no speaker appears
in two splits.

### ASR

| Name | Source | Status | Data version |
| --- | --- | --- | --- |
| `mucs_bn_test` | MUCS 2021 Bengali-English test, all 40 recordings | **Frozen 2026-12-10, unchanged** | `10cc5154366a` |
| `mucs_bn_dev` | Whole recordings held out from MUCS 2021 Bengali-English **train** | Planned (T5) | — |
| Hindi-English test | MUCS 2021 Hindi-English test | Planned (T5) | — |

`mucs_bn_dev` is built in Colab, never on the development laptop (the train archive is 3.9 GB), and
only after the owner approves the download and the dataset terms are confirmed to allow it.

### Violation detection (own calls)

| Split | Size | Content |
| --- | --- | --- |
| dev | 10 calls | Both language pairs, at least one clean call; used for prompt and threshold tuning |
| test | 30 calls | Both language pairs, at least a third clean calls; frozen before the first detection run |

If 40 calls cannot be produced: 10 dev and 20 test, and every result on that test set is labelled
**preliminary**. Dev and test speakers are kept apart wherever possible.

## 2. What may be tuned, and on what

Everything chosen by looking at results is tuned on **dev only**: ASR model and backend, language
setting, decoding options (including the loop-guard threshold), prompts, retrieval settings,
confidence thresholds, finding-status rules.

Looking at test outputs to understand errors after a final run is fine; changing a setting because
of it makes the next test number **test-set-informed**, and it must be labelled so.

## 3. Result labels

Every result row has one label in its notes:

| Label | Meaning |
| --- | --- |
| `final` | Settings chosen on dev; test run once with them |
| `exploratory` | Smoke test, subset, or settings informed by test-set observations |
| `preliminary` | Final procedure, but on a smaller test set than planned (for example 20 calls) |

### Historical note: the Whisper loop guard

On 2026-12-09 the first 100 utterances of `mucs_bn_test` were used to diagnose Whisper
large-v3-turbo. The forced language (`--language bn`) and the loop-guard threshold (4.0) were
chosen by inspecting those **test** outputs. Those runs and that threshold are therefore
`exploratory` and test-set-informed. The record in [eval_report.md](eval_report.md) is kept as it
is. In T5 the threshold is re-chosen on `mucs_bn_dev`; the test set is then run once.

## 4. Metadata every result must carry

- Date, model id and backend, decoding settings (language, temperature schedule, thresholds, seed).
- Data version: the manifest hash from `sakshi.data.manifest_hash`.
- For LLM stages: prompt version, knowledge-base version and rules-catalog version.
- Hardware (for example Colab T4) and the label from §3.

The summary JSON written by `sakshi-baseline-wer` already records model, backend, language,
decoding and data version. Prompt and knowledge-base versions are added when those stages exist.

## 5. Metrics

| Stage | Metrics | Notes |
| --- | --- | --- |
| ASR | Corpus WER and CER (errors summed, not averaged); English share of references | Script-sensitive: an English word written in Bengali script counts as wrong. A transliteration-aware metric is planned before choosing a model to fine-tune |
| Violation detection | Precision, recall, F1 per violation type; call-level recall; false alarms on clean calls | Recall matters more than precision, but both are reported |
| Annotation | Agreement between two annotators on a sample (Cohen's kappa) | Reported with the number of calls |
| Evidence | Share of findings whose quote is verbatim in the transcript | Should be 100% by construction (FR-8) |

## 6. Keeping results

Per-utterance CSV and summary JSON go to `results/` (git-ignored). Results produced on Colab are
downloaded and kept on the development machine (or another private backup), so every number in
[eval_report.md](eval_report.md) can be traced to its files. Results are never committed.

## 7. How to reproduce a result

1. Rebuild the manifest with the command in [data_card.md](data_card.md) and check its hash.
2. Run the command recorded in the result's notes with the same settings.
3. Compare the new summary JSON with the recorded numbers.
