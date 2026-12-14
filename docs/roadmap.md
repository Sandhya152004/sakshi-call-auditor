# Roadmap

What gets built, in what order, and where it stands. Scope and acceptance criteria:
[requirements.md](requirements.md).

Supplementary planning documents (market analysis, pitch, original 12-week plan). They are
background reading; where they differ from this repository, this repository wins:

- Architecture & Build Plan: <https://claude.ai/artifact/UCmAUZB72XVbAk6RSwNAET>
- Roadmap, Market & Pitch: <https://claude.ai/artifact/SY7dkgZF5hhsuTsUKggiPP>

## Versions

| Version | Goal | Commitment |
| --- | --- | --- |
| **v0** | Working end-to-end audit of a recorded call with honest numbers | Committed |
| v1 | Diarization, PII redaction, fine-tuned ASR, tone, agent, 150-call evaluation set | Planned, design under review ([ADR-0013](adr/0013-simplified-v1-architecture.md)) |
| v2 | Real users: rights chat, complaint drafts, QA dashboard | When time allows |
| v3 | Real-time alerts | Future |

A version ends when its acceptance criteria are met, not when its weeks run out.

## v0: 14-day MVP plan (approved 2026-12-14)

Goal: one working pipeline, end to end, before optimising any part of it:

```
Audio → ASR → transcript → RBI rule retrieval (BM25) → LLM detection → evidence validation
      → JSON report → Gradio
```

Planning assumptions: about 4 hours a day; Day 1 = 2026-12-15, Day 14 = 2026-12-28. Development
laptop: 4-core CPU, 5.9 GB RAM, no usable GPU, so models run locally on CPU, Whisper and the LLM
one after the other, never loaded together. Work happens on `main` (ADR-0012).

| Day | Task | Output | Status |
| --- | --- | --- | --- |
| 0 | Documentation restructure (T1) | Requirements, privacy, protocol, ADRs 0004-0013 | Done |
| 1 | Measure the laptop: install Ollama, pull **one** small quantized model, time Whisper and the LLM on real clips | Measured speed and memory; model choice recorded | Not started |
| 2 | Privacy guard: `dev` profile local-only, data class + explicit opt-in in the LLM gateway, Gradio analytics and sharing off, tests | Code refuses external sends by default | Not started |
| 3 | Knowledge base 1: locate the official RBI 2022 instructions and 2026 amendment directions (owner approves each download), extract text | `kb/raw/` texts; `kb/sources.yaml` filled | Not started |
| 4 | Knowledge base 2: machine-readable rule catalog (paragraph, effective dates, entity categories); calling-hours check reads it by call date; rule-id consistency test. Owner checks rules against the PDFs | Versioned rules usable by code | Not started |
| 5 | Report schema and pipeline skeleton: findings with status and uncertainty, disclaimer, versions; deterministic checks; `sakshi-audit` writes JSON from a transcript | Transcript → valid JSON report | Not started |
| 6 | ASR for calls: explicit language, long-audio chunking, segment timestamps, WAV/MP3 loading | Audio → timestamped transcript | Not started |
| 7 | Synthetic evaluation set: ~40 labelled transcripts (10 dev, 30 test), labels kept separate, test set frozen by hash. Owner inspects a sample | Frozen dev and test sets | Not started |
| 8 | Retrieval: rule chunks, simple BM25 with violation-type filter; recall@3 measured on dev | Retrieval function + dev number | Not started |
| 9-10 | LLM detection: candidate passages → retrieve rules → verdict citing a retrieved rule → evidence validation (verbatim quote, catalog id, applicability, speaker marked inferred) → finding status. Tuned on dev only; tests with recorded responses | Findings with evidence and statuses | Not started |
| 11 | Evaluation harness: per-type precision/recall/F1, call-level recall, false alarms on clean calls; test set run once | First synthetic detection rows in `eval_report.md` | Not started |
| 12 | Gradio: upload + call details → findings table (time, status, quote, rule link), JSON download, disclaimer; end-to-end on available recordings | Working demo | Not started |
| 13 | Full MUCS Bengali-English test set with Whisper on Colab (public data); fixes; buffer | Full-test ASR number | Not started |
| 14 | README, eval report, CHANGELOG, demo video, local `v0` tag (push only with permission) | MVP | Not started |

In parallel (owner): consent form (drafted on Day 1), 6-10 short role-play recordings if they can
be arranged. They stay on the local machine. The MVP does not wait for them: synthetic transcripts
and available audio are enough to develop and test the pipeline.

**If a task overruns:** name the blocker, explain its impact, propose the smallest acceptable
alternative, and keep the end-to-end pipeline first. The timeline is not extended silently and no
feature is added to fill time.

**LLM execution:** local Ollama is the default. If local inference proves too slow or too weak,
Groq's free tier may be used, by explicit opt-in only, for **synthetic transcripts only**, during
development and evaluation. It is never selected automatically; recorded role-play calls and real
borrower data are never sent to an external provider.

Other documents and ADRs still use the earlier task ids. Mapping:

| Earlier id | Now |
| --- | --- |
| T1 | Day 0 (done) |
| T2 privacy guard | Day 2 |
| T3 knowledge base | Days 3-4 |
| T4 report model | Day 5 |
| T5 ASR evaluation | Full-test run on Day 13; the rest deferred |
| T6 call-frequency rule | Deferred |
| T7 retrieval and LLM detection | Days 8-10 |
| T8 evaluation data | Day 7 (synthetic) and owner recordings in parallel |
| T9 evaluation harness | Day 11 |
| T10 release | Days 12-14 |

## Deferred (not part of the 14-day MVP)

| Item | Why deferred | Earlier task |
| --- | --- | --- |
| MUCS Bengali-English dev split and re-choosing the loop-guard threshold | Needs the 3.9 GB train download; not needed for the pipeline | T5 |
| Indic-specific ASR backend (IndicConformer) | Heavy dependency (NeMo); comparison, not pipeline | T5 |
| Hindi-English MUCS baseline | Evaluation breadth, not pipeline | T5 |
| Second annotator and agreement score | Time; evaluation is single-annotator and preliminary | T8 |
| Call-frequency rule | Only if the official text gives a measurable limit and it is quick | T6 |
| Comparing retrieval with all rules in one prompt | Optimisation after the pipeline works | T7 |
| Diarization, tone features, PII redaction, fine-tuned ASR | v1 | — |
| v1 services and storage ([ADR-0013](adr/0013-simplified-v1-architecture.md)) | v1 | — |

## Already done (before the 14-day plan)

- Project skeleton, CI on Linux and Windows, pre-commit.
- ASR registry with a Whisper backend; WER/CER for code-mixed text; dataset manifests with a data
  version hash; `sakshi-baseline-wer`.
- Calling-hours check (rule id not yet tied to the catalog; fixed on Day 4).
- LLM gateway (not yet used by any feature; privacy enforcement on Day 2).
- Frozen MUCS Bengali-English test manifest and two exploratory Whisper baselines on its first
  100 utterances (see [eval_report.md](eval_report.md)).
