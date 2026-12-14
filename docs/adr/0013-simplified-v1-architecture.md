# 13. Simplified v1 architecture

Date: 2026-12-14 · Status: **proposed** (direction approved; each item confirmed when v1 starts) · Implementation: not started

## Context
The original plan for v1 listed more than fifteen services and tools for one developer working
about 12 hours a week for 8 weeks. The owner approved simplifying it: no infrastructure without a
clear technical requirement, and every major technology states its purpose and a simpler option.

## Proposal

| Technology in the original plan | Purpose | Simpler alternative | Proposal |
| --- | --- | --- | --- |
| Next.js, TypeScript, Tailwind | Web UI with a clickable waveform | Gradio with an audio or waveform component | Gradio first; a separate front end only if a requirement needs it |
| FastAPI | HTTP API | Gradio's own API, or a command line | Only if another program must call Sakshi |
| Celery + Redis | Background jobs for long calls | FastAPI background tasks, or RQ | Simplest option that keeps the UI responsive |
| PostgreSQL + MinIO | Store results and audio | SQLite + local files | SQLite + local files |
| Qdrant, hybrid search, reranker | Rule retrieval | All rules in the prompt, or BM25 in memory | Decide from the T7 comparison |
| LangGraph | Multi-step agent with retries and human review | Plain Python functions in sequence | Only if the pipeline needs branching state |
| MLflow | Track runs | Result JSON + `eval_report.md` (ADR-0007) | Defer |
| Langfuse, Sentry | Tracing and error reporting | Structured logs | Defer |
| Docker Compose | One-command start of several services | `uv sync` | Only once there is more than one service |
| Playwright, Locust, schemathesis | Browser, load and API-contract tests | pytest + Pydantic schemas | Pydantic contract tests only |
| pyannote (diarization), LoRA fine-tuning, tone model | The core ML of v1 | — | Keep: the project's main ML contribution |

## Consequences
v1 stays runnable on a laptop with free GPU time. Each item above becomes accepted, changed or
rejected in its own ADR when v1 work on it starts.
