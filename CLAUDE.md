# CLAUDE.md — Sakshi, The Call Auditor

## Goal
Audit Bengali-English and Hindi-English code-mixed loan-recovery calls for RBI compliance:
audio → ASR → transcript → deterministic rules + tone + LLM/RAG over RBI rules → evidence report
(timestamp, exact words, rule id, source link). Tone features arrive in v1. Final-year AI/ML resume
project; v0 needs only free tools.

> Sakshi flags *possible* issues based on RBI guidelines. It is not an official RBI document and
> not legal advice. Keep this disclaimer on every report, UI and README.

## Where things are decided
The repository is the source of truth (ADR-0004). Each topic has one home; link, don't repeat.
- Scope, requirements, v0 acceptance criteria: docs/requirements.md
- Versions, task sequence, **current task**: docs/roadmap.md
- Components and data flow: docs/architecture.md · decisions: docs/adr/
- Settings: docs/configuration.md · privacy rules: docs/privacy.md
- Splits, tuning rules, result labels: docs/evaluation_protocol.md · results: docs/eval_report.md
- RBI rules (official sources, versions, entity categories): docs/rules_catalog.md, kb/sources.yaml

v0 scope: Bengali-English and Hindi-English loan-recovery calls, recorded uploads, RBI recovery
rules. Do not change the architecture without asking; record each significant decision as a new
ADR whose status says whether it is proposed, accepted and implemented.
Current phase: v0, 14-day MVP plan, Day 1 (docs/roadmap.md).

## Layout
```
src/sakshi/asr/      ASR interface (base.py), registry.py, one wrapper per backend
src/sakshi/rules/    shared models (Violation, CallMetadata) and deterministic rules
src/sakshi/eval/     WER/CER for code-mixed text, English-share indicator
src/sakshi/llm/      provider-independent gateway
src/sakshi/kb/       downloader for the sources in kb/sources.yaml
src/sakshi/config.py settings (SAKSHI_* env vars, .env)
src/sakshi/data.py   manifests (id,audio_path,text) and manifest_hash (data version)
src/sakshi/cli.py    sakshi-baseline-wer
config/llm.yaml      LLM profiles
kb/sources.yaml      official RBI source documents (texts go to kb/raw/, git-ignored)
scripts/             make_manifest.py and other one-off tools
notebooks/           Colab/Kaggle notebooks for GPU runs (commit without outputs)
app/                 v0 Gradio demo
docs/                see "Where things are decided"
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
- Every finding carries a catalog rule id and a verbatim quote or metadata, and a status that shows
  uncertainty (docs/requirements.md §5).
- Prefer the simplest implementation that meets the acceptance criteria.
- Every metric names its model, prompt version, KB version and data version (manifest hash).
- Tune thresholds and prompts on development data only; never change the frozen test sets.
- eval_report.md: add rows, never overwrite. Record changes in CHANGELOG.md.

## Data and privacy
- Never commit data, audio, transcripts of calls, model weights, RBI PDFs, results or .env.
- By default nothing leaves the machine. Ollama (local) is the only automatically selected LLM;
  external providers only by explicit opt-in and only for data classes docs/privacy.md allows.
  Never send audio or transcripts out without the owner's explicit approval.
- Recording consent is not cloud-processing consent. Real unredacted calls stay local.
- Until T2 is merged the default LLM profile can still fall back to Groq: do not call the LLM
  gateway with call transcripts.
- Datasets keep their own licences (docs/data_card.md); MUCS 2021 is CC BY-SA 4.0. Check the
  licence before sending any dataset content to an external service.
- Official RBI publications are the only regulatory sources; never news articles.
- v0 needs only free tools. Paid APIs or hosting only as optional extras, with the owner's approval.

## Git
- Author email: sandhyaprativa15@gmail.com. Small logical commits; run pytest before each.
- Branch: main; remote: origin (GitHub, Sandhya152004/sakshi-call-auditor).
- Work directly on main (ADR-0012). A feature branch only for risky or experimental changes.
- Commit completed, working milestones after pytest and ruff pass. **Never push without the
  owner's permission.**
- Before changing existing functionality, inspect what depends on it.

## How to work with the owner
Personal project, ~14-day MVP target, and the owner is learning the technologies while building.
- Before a major task, state: objective, expected output, files likely to change, dependencies,
  estimated complexity. Then do that task only.
- For major tasks: explain the problem and the key concepts first, then the approach and why,
  then the important parts of the implementation, then how it was tested and how to verify it.
  Keep minor changes brief; no tutorials for small edits.
- Simplest working implementation; no future-roadmap features unless the MVP needs them.
- Decide harmless, reversible details yourself. Ask before: installing dependencies, downloads
  over 1 GB, paid APIs, sending data to external services, destructive changes, architecture
  changes.
- Never claim something works unless it was tested; review your own change and report risks.
