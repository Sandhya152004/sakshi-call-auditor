# 5. Local-only LLM by default; external providers by explicit opt-in

Date: 2026-12-14 · Status: accepted · Implementation: not started (T2)

## Context
The default `dev` LLM profile tries Ollama and then falls back to Groq without asking, so call
text could leave the machine without anyone choosing that. CLAUDE.md allowed only PII-redacted
text to be sent to cloud LLMs, but redaction is a v1 feature while v0 already has an LLM step.

## Decision
- Ollama (local) is the default and the only automatically selected provider. No automatic
  fallback to any cloud provider.
- External providers are used only when explicitly enabled, and only for data classes that
  `docs/privacy.md` allows (`public_dataset` within its licence, `synthetic`, and
  `consented_roleplay` only with explicit cloud-processing consent). `real_unredacted` data never
  leaves the machine by default.
- The rule is enforced in application code (the gateway refuses disallowed sends) and covered by
  tests, not only documented.
- Which local model to use is decided after measuring the development hardware, not in advance.

## Consequences
LLM development speed depends on local hardware. Cloud comparisons need a deliberate opt-in.
Until T2 is merged, the gap is documented in `docs/configuration.md` and the gateway must not be
called with call transcripts.

## Alternatives considered
Keep the Groq fallback and rely on documentation: rejected, because a missing local server would
silently send data out.
