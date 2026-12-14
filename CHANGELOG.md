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

- Knowledge base (branch `feat/kb-bm25`, ADR-0015 proposed): verified official links and
  paragraphs in `kb/sources.yaml` (2022 recovery-agents circular, 2026 recovery amendment
  directions for commercial banks and NBFCs in force from 2027-01-01, 2025 commercial-bank
  Responsible Business Conduct directions with the Fair Practices Code, Integrated Ombudsman
  Scheme 2026); clause-level chunking (`sakshi.kb.chunk`, adds `pypdf`); BM25 retrieval
  (`sakshi.kb.retrieve`); `sakshi-kb-eval` (recall@k, MRR); draft question set
  `kb/eval/questions.yaml`. The downloader no longer saves CAPTCHA pages.

### Results
- Rule retrieval, BM25 baseline (2026-12-15, KB `cdbf130bf8e6`, questions `b5b3f25f5bfa`,
  preliminary): recall@3 0.65, MRR 0.506 on 20 draft questions; Banglish 0 / 4.
- Whisper large-v3-turbo (whisper-hf, language auto-detect) on the first 100 MUCS
  Bengali-English test utterances, data version `0d029a6f8536`: corpus WER 1.578, CER 1.133,
  English share 0.254 (Colab T4, 2026-12-09). Error rates above 1 point to heavy insertions;
  under investigation. Diagnosis: wrong language detection (53/100 in Gujarati script).
- Same with `--language bn`: WER 1.506, CER 0.954; script fixed, 12 clips loop (WER 0.960
  without them); English words come out in Bengali script.

### Documentation
- Repository made the source of truth for engineering docs (ADR-0004). New: requirements (scope,
  uncertainty statuses, v0 acceptance criteria), roadmap with task sequence T1-T10, configuration,
  privacy (data classes, outbound flows), evaluation protocol (dev/test splits, result labels),
  rules catalog skeleton (official RBI sources only, versioned rules).
- ADRs 0004-0013: source of truth, local-only LLM by default, LLM gateway, manifest-hash
  versioning, Gradio for v0, Kaldi segment cutting, Whisper loop guard and threshold history,
  versioned RBI knowledge base, git workflow (main by default; amends 0001), simplified v1
  (proposed).
- Earlier Whisper results labelled exploratory and test-set-informed (notes appended; rows
  unchanged). `kb/sources.yaml`: 2026 amendment entry renamed `rbi-2026-recovery-amendment`, news
  no longer cited as a source. CLAUDE.md, README, architecture, data card and label guide updated.

- 14-day MVP plan in the roadmap, with deferred items listed. Revised v0 acceptance criteria:
  Whisper on the full MUCS Bengali-English test set; detection evaluated on synthetic transcripts
  (10 dev, 30 test, labelled synthetic and preliminary); role-play recordings optional and local.
  Speaker attribution is `confirmed`, `inferred` or `unknown`, never inferred-as-confirmed.

### Changed
- `whisper-hf` backend: optional loop guard (`--compression-ratio-threshold`, temperature
  fallback, fixed `--seed`); off by default. Summary JSON records `language` and `decoding`.
