# CLAUDE.md — Sakshi, The Call Auditor

## Goal
Audit Bengali-English and Hindi-English code-mixed loan-recovery calls for RBI compliance:
audio → ASR → transcript → deterministic rules + tone + LLM/RAG over RBI rules → evidence report
(timestamp, exact words, rule id, source link). Final-year AI/ML resume project; free tools only.

> Sakshi flags *possible* issues based on RBI guidelines. It is not an official RBI document and
> not legal advice. Keep this disclaimer on every report, UI and README.

## Versions
- **v0** short MVP: off-the-shelf ASR baselines, time rules, basic RAG, 30 labelled calls, Gradio.
- **v1** fine-tuned ASR, diarization, PII redaction, tone, LangGraph agent, 150-call eval set.
- **v2** real users: rights chat, complaint drafts, QA dashboard. **v3** real-time alerts.

Design: docs/architecture.md and docs/adr/. Do not change the architecture without asking;
record each significant decision as a new ADR.

## Layout
```
src/sakshi/asr/      ASR interface (base.py), registry.py, one wrapper per backend
src/sakshi/rules/    shared models (Violation, CallMetadata) and deterministic rules
src/sakshi/eval/     WER/CER for code-mixed text, English-share indicator
src/sakshi/llm/      provider-independent gateway (profiles in config/llm.yaml)
src/sakshi/kb/       RBI rule sources (kb/sources.yaml) and downloader
src/sakshi/data.py   manifests (id,audio_path,text) and manifest_hash (data version)
src/sakshi/cli.py    sakshi-baseline-wer
scripts/             make_manifest.py and other one-off tools
notebooks/           Colab/Kaggle notebooks for GPU runs
app/                 v0 Gradio demo
docs/                architecture, ADRs, data card, label guide, eval report
data/ results/ kb/raw/ models/   git-ignored
```

## Commands (Windows cmd, uv)
```
uv sync --group dev                 # core + test tools
uv sync --group dev --extra asr     # + torch/transformers (large)
uv run pytest                       # whole suite must pass
uv run ruff check .                 # lint
uv run ruff format .                # format
uv run pre-commit install           # hooks on every commit
uv run python scripts/make_manifest.py kaldi <folder> data\manifests\<name>.csv
uv run sakshi-baseline-wer --manifest data\manifests\<name>.csv --limit 100
```
No local GPU: heavy model runs go to Colab/Kaggle via notebooks/. Ask before installing anything
outside uv, and before any download over 1 GB.

## Coding rules
- Python 3.11, ruff line-length 100 (rules E, F, I, B, UP, SIM); type hints, small modules.
- Every new module gets tests in tests/; CI runs on Linux and Windows.
- Heavy imports (torch, transformers, litellm) go inside functions so the core stays light.
- Deterministic checks before LLM checks; every flag carries evidence.
- Every metric names its model, prompt version and data version (manifest hash).
- eval_report.md: add rows, never overwrite. Record changes in CHANGELOG.md.

## Data and privacy
- Never commit data, audio, transcripts of calls, model weights, RBI PDFs, results or .env.
- Only PII-redacted text may be sent to any free cloud LLM (Groq, Gemini, etc.).
- Datasets keep their own licences (docs/data_card.md); MUCS 2021 is CC BY-SA 4.0.

## Git
- Author email: sandhyaprativa15@gmail.com. Small logical commits; run pytest before each.
- Branch: main; remote: origin (GitHub, Sandhya152004/sakshi-call-auditor).
