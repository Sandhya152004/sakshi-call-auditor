# 7. Manifest hash for data versioning; no DVC or MLflow in v0

Date: 2026-12-14 (recording a decision made 2026-12-09) · Status: accepted · Implementation: done

## Context
Every metric must name its data version. The original plan mentioned DVC and MLflow.

## Decision
Every evaluation reads a manifest CSV (`id,audio_path,text`). `sakshi.data.manifest_hash` gives a
12-character fingerprint of ids and reference texts, recorded in every result JSON. Results are
JSON and CSV files in `results/` (git-ignored) and rows in `docs/eval_report.md`.

## Consequences
No extra service or storage backend. The hash covers transcripts, not audio bytes: an audio change
with the same transcripts is not detected. DVC or MLflow can be added later if the number of runs
makes files unmanageable; that would need a new ADR.
