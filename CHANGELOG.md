# Changelog

All notable changes are recorded here. Versions follow the roadmap (v0, v1, ...).

## [Unreleased] — v0

### Added
- Project skeleton with uv, Apache-2.0 licence, pre-commit (ruff) and CI on Linux and Windows.
- Deterministic calling-hours check with tests.
- WER/CER evaluation for code-mixed transcripts, with a script-aware English-share indicator.
- Dataset manifests (Kaldi-style and paired files) with a data-version hash.
- ASR backend registry with a Whisper (Hugging Face) backend; IndicConformer, SraVaani and Maya Transcribe slots.
- `sakshi-baseline-wer` command writing per-utterance results and a JSON summary.
- LLM gateway with dev / compare / final profiles and provider fallbacks.
- Rule-source list (kb/sources.yaml) and a downloader.
- v0 Gradio demo (transcript + calling-hours check).
- Docs: architecture, decision records, data card, label guide, eval report template.
