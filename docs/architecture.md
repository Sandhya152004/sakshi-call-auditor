# Architecture

The full architecture, tech stack, evaluation plan and 12-week build plan are kept in the project
design doc: <https://claude.ai/artifact/UCmAUZB72XVbAk6RSwNAET>.
The version roadmap, competitor analysis and pitch notes:
<https://claude.ai/artifact/SY7dkgZF5hhsuTsUKggiPP>.

This file summarises what is in the code today.

## v0 (current)

```
upload ─► ASR backend (registry) ─► transcript ─┬─► rules/time_rules.py   (deterministic)
                                                └─► llm/gateway.py + RAG   (week 3-4)
                                                         │
                                       rules/models.Violation  ─► report (Gradio)
```

| Module | Responsibility |
| --- | --- |
| `asr/` | One interface (`transcribe(path) -> Transcript`) for every speech model; registry to swap them |
| `rules/models.py` | `CallMetadata`, `Violation`, violation taxonomy shared by every stage |
| `rules/time_rules.py` | Calling-hours check; no LLM because the rule is exact |
| `eval/wer.py` | WER/CER with normalisation for Bengali/Devanagari/Latin text |
| `data.py` | Manifests and data-version hashes |
| `llm/gateway.py` | Provider-independent LLM calls with fallbacks (profiles in `config/llm.yaml`) |
| `kb/` | Rule sources and downloader; chunking and retrieval come in week 3-4 |

## Design rules

1. Deterministic checks before LLM checks: never let a model guess what a rule can compute.
2. Every flag carries evidence: quote, timestamp, rule id and source link.
3. Every metric names its model, prompt version and data version.
4. No personal data in git.
