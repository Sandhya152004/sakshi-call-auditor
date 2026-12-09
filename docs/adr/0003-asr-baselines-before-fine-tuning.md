# 3. Compare several ASR models before fine-tuning one

Date: 2026-12-09 · Status: accepted

## Context
Whisper large-v3 is the default in most tutorials but no longer leads public ASR leaderboards, and
open models trained for Indian languages exist (AI4Bharat IndicConformer 600M, SraVaani-1.0,
Maya Transcribe for Hindi/Hinglish).

## Decision
Run each candidate through the same `sakshi-baseline-wer` command on the same manifests (MUCS
Bengali-English and Hindi-English test sets, then our own calls), and fine-tune only the best one.
Whisper large-v3-turbo is wired first because it loads through the standard transformers pipeline.

## Consequences
Every model gets a backend in `asr/registry.py`. The choice of model for fine-tuning is backed by a
results table, not a default.
