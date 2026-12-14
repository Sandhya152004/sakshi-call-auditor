# 9. Cut Kaldi segments into one wav per utterance

Date: 2026-12-14 (recording a decision made 2026-12-10) · Status: accepted · Implementation: done

## Context
MUCS 2021 test data lists whole recordings in `wav.scp` and utterance boundaries in a Kaldi
`segments` file. The evaluation code expects one audio file per manifest row.

## Decision
`sakshi.data.manifest_from_kaldi` cuts each utterance into its own wav file under a
`--segments-dir`, using the standard-library `wave` module, and reuses existing cuts.

## Consequences
No extra audio dependency; works for PCM wav only. Cut files take disk space (in git-ignored
`data/processed/`). MUCS segment boundaries are whole seconds, so clips can include neighbouring
words; this is recorded in `docs/eval_report.md`.
