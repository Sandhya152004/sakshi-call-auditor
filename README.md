# Sakshi — The Call Auditor

*Sakshi* (साक्षी / সাক্ষী) means **witness**. Sakshi turns a loan-recovery call recording into a
rule-by-rule compliance report: every likely violation of RBI's recovery guidelines, with the
timestamp, the exact words, the tone evidence and the rule it breaks. Built first for
**Bengali-English** and **Hindi-English** code-mixed calls.

> Sakshi flags *possible* issues based on RBI guidelines. It is not an official RBI document and
> not legal advice.

**Status:** v0 in progress (see [Roadmap](#roadmap)).

## How it works

```
call audio ─► speech recognition ─► transcript ─┬─► time rules (no LLM)      ─┐
                                                └─► LLM + RBI rules (RAG)     ─┴─► report
```

v1 adds diarization, PII redaction, tone features and a LangGraph agent. The full design lives in
[docs/architecture.md](docs/architecture.md).

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and Git.

```bash
git clone https://github.com/Sandhya152004/sakshi-call-auditor.git
cd sakshi-call-auditor
uv sync --group dev          # core + test tools
uv run pytest                # all tests should pass
uv run pre-commit install    # lint and format on every commit
```

Speech recognition and the demo need extra packages (large download, GPU recommended):

```bash
uv sync --group dev --extra asr --extra llm --extra app
```

## Baseline WER on a dataset

1. Download a dataset into `data/raw/` (see [docs/data_card.md](docs/data_card.md)).
2. Convert it to a manifest (`id,audio_path,text`):
   ```bash
   uv run python scripts/make_manifest.py kaldi data/raw/<dataset>/test data/manifests/<name>.csv
   ```
3. Run a model on the first 100 utterances:
   ```bash
   uv run sakshi-baseline-wer --manifest data/manifests/<name>.csv --limit 100
   ```
   Results (per utterance CSV and a JSON summary with the data version hash) go to
   `results/asr_baselines/`.

## Project layout

```
src/sakshi/     package: asr/, rules/, eval/, llm/, kb/, data.py, cli.py
app/            v0 Gradio demo
config/         LLM gateway profiles (dev / compare / final)
kb/             rule sources (documents are downloaded, not committed)
scripts/        one-off tools (manifests, downloads)
tests/          pytest suite (runs in CI on Linux and Windows)
docs/           architecture, decision records, data card, label guide, eval report
```

## Results

| Model | Dataset (version) | Utterances | WER | CER |
| --- | --- | --- | --- | --- |
| Whisper large-v3-turbo (auto language) | MUCS 2021 bn-en test, first 100 (`0d029a6f8536`) | 100 | 1.578* | 1.133* |
| Whisper large-v3-turbo (`--language bn`) | MUCS 2021 bn-en test, first 100 (`0d029a6f8536`) | 100 | 1.506* | 0.954 |

\* Above 1 because the model inserts far more words than the reference has (wrong language,
repetition loops); being fixed
(see [docs/eval_report.md](docs/eval_report.md)).

## Roadmap

- **v0 — Short MVP:** off-the-shelf ASR, time rules, basic RAG over RBI rules, 30 labelled calls, Gradio demo.
- **v1 — Full system:** fine-tuned ASR, diarization, PII redaction, tone, LangGraph agent, 150-call eval set, web app, CI/CD.
- **v2 — Real users:** know-your-rights chat, complaint drafts, QA dashboard, more languages.
- **v3 — Real-time:** live alerts, voice-agent guardrail, partner pilot.

## Data and privacy

No real borrower data is stored in this repository. Audio, transcripts and datasets live in
git-ignored folders. Role-play recordings are made with written consent.

## Licence

Code: [Apache-2.0](LICENSE). Datasets keep their own licences (see the data card).
