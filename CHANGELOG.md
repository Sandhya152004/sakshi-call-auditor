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
- CLAUDE.md with project rules and commands.
- Kaldi `segments` support in manifests (utterances cut from long recordings, stdlib only).
- Corpus English share (`english_share_ref`) in the baseline WER summary.
- Frozen MUCS 2021 Bengali-English test manifest: 4,275 utterances, 7.0 h, English share 0.330,
  data version `10cc5154366a` (first 100: `0d029a6f8536`).
- Colab notebook `notebooks/01_asr_baseline_colab.ipynb` for the Whisper large-v3-turbo baseline
  (WER/CER pending the GPU run).

### Results
- Whisper large-v3-turbo (whisper-hf, language auto-detect) on the first 100 MUCS
  Bengali-English test utterances, data version `0d029a6f8536`: corpus WER 1.578, CER 1.133,
  English share 0.254 (Colab T4, 2026-12-09). Error rates above 1 point to heavy insertions;
  under investigation. Diagnosis: wrong language detection (53/100 in Gujarati script).
- Same with `--language bn`: WER 1.506, CER 0.954; script fixed, 12 clips loop (WER 0.960
  without them); English words come out in Bengali script.

### Changed
- `whisper-hf` backend: optional loop guard (`--compression-ratio-threshold`, temperature
  fallback, fixed `--seed`); off by default. Summary JSON records `language` and `decoding`.
