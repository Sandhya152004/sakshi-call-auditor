# Sakshi — The Call Auditor

*Sakshi* (साक्षी / সাক্ষী) means **witness**. Sakshi turns a loan-recovery call recording into a
rule-by-rule compliance report: every likely violation of RBI's recovery guidelines, with the
timestamp, the exact words, the tone evidence and the rule it breaks. Built first for
**Bengali-English** and **Hindi-English** code-mixed calls.

> Sakshi flags *possible* issues based on RBI guidelines. It is not an official RBI document and
> not legal advice.

**Status:** v0 in progress. Scope and acceptance criteria: [docs/requirements.md](docs/requirements.md);
current task: [docs/roadmap.md](docs/roadmap.md).

## How it works

```
call audio ─► speech recognition ─► transcript ─┬─► time rules (no LLM)      ─┐
                                                └─► LLM + RBI rules (RAG)     ─┴─► report
```

Every finding is marked as a potential violation, a case needing human review, or a rule that
could not be checked, and shows when the transcription or the speaker is uncertain. Design:
[docs/architecture.md](docs/architecture.md); decisions: [docs/adr/](docs/adr/).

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
docs/           requirements, architecture, roadmap, configuration, privacy, evaluation protocol,
                eval report, rules catalog, data card, label guide, decision records
```

## Results

| Model | Dataset (version) | Utterances | WER | CER |
| --- | --- | --- | --- | --- |
| Whisper large-v3-turbo (auto language) | MUCS 2021 bn-en test, first 100 (`0d029a6f8536`) | 100 | 1.578* | 1.133* |
| Whisper large-v3-turbo (`--language bn`) | MUCS 2021 bn-en test, first 100 (`0d029a6f8536`) | 100 | 1.506* | 0.954 |

\* Above 1 because the model inserts far more words than the reference has (wrong language,
repetition loops); being fixed
(see [docs/eval_report.md](docs/eval_report.md)).
Both rows are exploratory smoke tests on one recording, not final numbers
([evaluation protocol](docs/evaluation_protocol.md)).

## Roadmap

- **v0 (committed):** audit a recorded Bengali-English or Hindi-English recovery call with an
  off-the-shelf ASR model, deterministic rule checks and a local LLM step over official RBI rules;
  a 14-day MVP, evaluated on synthetic transcripts (10 dev, 30 test) and, if available, a few
  role-play recordings.
- **v1 (planned):** diarization, PII redaction, fine-tuned ASR, tone features, 150-call test set.
- **v2 / v3 (later):** tools for real users; real-time alerts.

Details and task sequence: [docs/roadmap.md](docs/roadmap.md).

## Data and privacy

No real borrower data is stored in this repository. Audio, transcripts and datasets live in
git-ignored folders. Role-play recordings are made with written consent.
By default nothing leaves your machine: the LLM step runs on a local model (Ollama). What may be
sent elsewhere, and when, is set out in [docs/privacy.md](docs/privacy.md). *(Enforcement in code
is in progress; until it lands, the default LLM profile can fall back to a cloud provider; see
[docs/configuration.md](docs/configuration.md).)*

## Licence

Code: [Apache-2.0](LICENSE). Datasets keep their own licences (see the data card).
