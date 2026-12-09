# 2. uv, Python 3.11 and Apache-2.0

Date: 2026-12-09 · Status: accepted

## Context
The project mixes ML libraries (PyTorch, transformers) with a web backend, runs on a Windows laptop
for development, and on Linux for CI and GPU work (Colab, Kaggle).

## Decision
- **uv** manages Python versions, the virtual environment and a lockfile (`uv.lock`) in one tool.
- **Python 3.11**: broad support across ML and speech libraries.
- Heavy dependencies are optional extras (`asr`, `llm`, `app`) so tests and CI stay fast.
- Code is licensed **Apache-2.0** (permissive, with a patent grant). Datasets keep their own licences.

## Consequences
`uv sync --group dev` is enough to run tests. Anyone training models installs `--extra asr`.
`uv.lock` is committed so every machine gets the same versions.
