# 10. Whisper loop guard, and choosing its threshold on development data

Date: 2026-12-14 · Status: accepted · Implementation: loop guard done (off by default); threshold re-evaluation not started (T5)

## Context
On the first 100 utterances of the frozen `mucs_bn_test` set, Whisper large-v3-turbo with forced
Bengali got stuck repeating itself on 12 clips. An optional loop guard was added to the
`whisper-hf` backend (`--compression-ratio-threshold`, temperature fallback, fixed seed). The
threshold 4.0 was chosen by inspecting those **test-set** outputs, which the evaluation protocol
does not allow for a final number.

## Decision
- Keep the loop guard, off by default.
- Keep the history as recorded: the 2026-12-09 runs and the 4.0 threshold are labelled
  exploratory and test-set-informed (`docs/evaluation_protocol.md`). Nothing in
  `docs/eval_report.md` is overwritten.
- Re-choose the threshold on a development split built from whole recordings of the MUCS
  Bengali-English train set (T5), then run the frozen test set once.

## Consequences
A test-set number with the loop guard is reported as final only after T5. The frozen test set and
its hash `10cc5154366a` stay unchanged.
