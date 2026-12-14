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

## v0 task sequence

Work happens on `main`; a branch only for risky or experimental changes (ADR-0012). This
sequence is being revised into a 14-day MVP plan.

| # | Branch (if any) | Content | Depends on | Status |
| --- | --- | --- | --- | --- |
| T1 | `docs/restructure` | Documentation structure, requirements, protocol, privacy rules, ADRs 0004-0013 | — | Done |
| T2 | — | Enforce [privacy.md](privacy.md) in code: local-only default, data classes, explicit opt-in for external providers, Gradio analytics and sharing off, tests | T1 | Not started |
| T3 | — | Fetch official RBI texts (owner approves downloads), fill `kb/sources.yaml` and [rules_catalog.md](rules_catalog.md) with paragraph references, rule-id consistency test, calling-hours check reads the catalog and effective dates | T1 | Not started |
| T4 | — | Report and finding schema with statuses, uncertainty fields, disclaimer and versions; JSON output | T3 | Not started |
| T5 | — | Development split from MUCS train (owner approves download, Colab only), loop-guard threshold chosen on dev, full test-set runs, Indic-specific backend, Hindi-English baseline | T1 | Not started |
| T6 | — | Only if T3 finds a measurable limit in the official text | T3, T4 | Not started |
| T7 | — | Local LLM step with strict schema and verbatim-quote check; compare all rules in the prompt with simple keyword (BM25) retrieval | T2, T3, T4 | Not started |
| T8 | (no code) | Call set: scenario cards, consent forms (recording and, separately, cloud processing), recording, labelling, second annotator. Runs in parallel from the start | consent forms | Not started |
| T9 | — | Detection evaluation command; first rows in [eval_report.md](eval_report.md) | T7, T8 | Not started |
| T10 | — | `sakshi-audit` command, Gradio update, README, demo video, `v0` tag | all | Not started |

Before T7: measure what the development laptop can run (Ollama model size, speed) and choose the
local model from measurements. No automatic cloud fallback in any case.

## Already done (before T1)

- Project skeleton, CI on Linux and Windows, pre-commit.
- ASR registry with a Whisper backend; WER/CER for code-mixed text; dataset manifests with a data
  version hash; `sakshi-baseline-wer`.
- Calling-hours check (rule id not yet tied to the catalog; fixed in T3).
- LLM gateway (not yet used by any feature; privacy enforcement in T2).
- Frozen MUCS Bengali-English test manifest and two exploratory Whisper baselines on its first
  100 utterances (see [eval_report.md](eval_report.md)).
