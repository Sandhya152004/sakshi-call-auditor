# Architecture

What Sakshi is made of, what exists today and what v0 adds. Requirements:
[requirements.md](requirements.md). Decisions and their reasons: [adr/](adr/). Supplementary
original design (not authoritative): see [roadmap.md](roadmap.md).

## v0 target

```
audio + call metadata
   │
   ▼
ASR backend (registry) ──► transcript with segment timestamps
   │
   ├──► deterministic checks (calling hours; call frequency if measurable) ─┐
   │                                                                        │
   └──► LLM step, local Ollama: candidate findings with quotes ──► quote ───┤
          ▲  rules from the catalog (all in prompt or BM25, decided in T7)  check
          │                                                                 │
   rules catalog + kb/sources.yaml (official RBI texts, versioned)          ▼
                                                    Report (JSON + Gradio)
                                       findings with status, uncertainty, versions, disclaimer
```

Order matters: deterministic checks first; the LLM never decides what a rule can compute. Every
finding must be backed by a verbatim quote or metadata, a catalog rule id and an official source.

## Components

| Component | Responsibility | State |
| --- | --- | --- |
| `asr/base.py`, `asr/registry.py` | One `transcribe(path) -> Transcript` interface; pick a backend by name | Done |
| `asr/hf_whisper.py` | Whisper through Hugging Face transformers; optional language and loop guard | Done |
| `asr/indic_conformer.py`, `asr/sravaani.py` | Indic comparison baselines (IndicConformer 600M, SraVaani-1.0) through Hugging Face remote code; no timestamps | Code and fake-based tests done; not yet run on audio ([ADR-0016](adr/0016-indic-asr-backends-via-remote-code.md), proposed) |
| Maya Transcribe slot | Hindi/Hinglish baseline | Stub: no public model of that name confirmed |
| `rules/models.py` | `CallMetadata`, `Violation`, `ViolationType`, `Evidence` | Done; extended by the report schema in T4 |
| `rules/time_rules.py` | Calling-hours check, no LLM | Done; rule id and window move to the catalog in T3 |
| Call-frequency check | Only if the official text gives a measurable limit | T6, conditional |
| Rules catalog and knowledge base | Official RBI sources, rule-level ids, versions, entity categories | `kb/sources.yaml` and downloader exist; catalog in T3 ([rules_catalog.md](rules_catalog.md)) |
| `llm/gateway.py` | Provider-independent LLM calls by role | Done; privacy enforcement in T2 ([privacy.md](privacy.md)) |
| LLM detection step | Candidate findings for language-based violation types; strict schema; verbatim-quote check | T7 |
| Report | Findings with status (`potential_violation`, `needs_human_review`, `not_checkable`), uncertainty flags, versions, disclaimer | T4 |
| `eval/wer.py` | WER and CER for Bengali/Devanagari/Latin text; English share | Done |
| `data.py`, `scripts/make_manifest.py` | Manifests and data-version hash; Kaldi segments cutting | Done |
| `cli.py` | `sakshi-baseline-wer`; `sakshi-audit` added in T10 | Partial |
| `app/gradio_app.py` | Local demo | Partial: transcript and calling-hours check |
| `notebooks/` | GPU runs on Colab or Kaggle for data allowed there | ASR baseline notebook; full-test comparison notebook (02, not yet run) |

## Data flow and storage (v0)

| Data | Where it lives | Leaves the machine? |
| --- | --- | --- |
| Datasets, manifests, cut audio | `data/` (git-ignored) | Public datasets may be processed on Colab within their terms |
| Role-play calls | `data/calls/` (git-ignored) | Only with explicit cloud-processing consent ([privacy.md](privacy.md)) |
| RBI documents | `kb/raw/` (git-ignored) | Downloaded from rbi.org.in |
| Results | `results/` (git-ignored) | No |
| Reports | Shown in Gradio, written as JSON | No |

No database or other server is needed in v0.

## External dependencies

| Dependency | Use | Required for |
| --- | --- | --- |
| PyTorch, transformers, accelerate, soundfile, librosa | ASR | `asr` extra |
| onnx, onnxruntime (1.20.1; onnxruntime-gpu on Colab) | IndicConformer | `asr-indic` extra |
| ffmpeg (system tool) | Decoding MP3 and other non-WAV uploads | MP3 input only |
| Ollama (local server) | LLM step | v0 LLM step |
| litellm | LLM gateway | `llm` extra |
| Gradio | Demo UI | `app` extra |
| jiwer, pandas, pydantic, pyyaml | Core | Always |
| Colab / Kaggle | Free GPU for allowed data | ASR evaluation |

## Design rules

1. Deterministic checks before LLM checks: never let a model guess what a rule can compute.
2. Every finding carries evidence: verbatim quote or metadata, timestamp, speaker (or `unknown`),
   catalog rule id, official source and paragraph.
3. Uncertainty is shown, not hidden: uncertain transcription, unknown speaker and missing
   information change a finding's status.
4. Every metric names its model, prompt version, knowledge-base version and data version.
5. By default nothing leaves the machine.
6. The simplest implementation that meets the acceptance criteria; new infrastructure needs an ADR.

## v1 (proposed)

Diarization, PII redaction, fine-tuned ASR, tone features and a 150-call evaluation set. The
service and storage design is a proposal in [ADR-0013](adr/0013-simplified-v1-architecture.md).
