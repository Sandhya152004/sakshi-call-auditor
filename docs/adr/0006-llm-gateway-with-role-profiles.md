# 6. One LLM gateway: code asks for a role, a profile picks the model

Date: 2026-12-14 (recording a decision made 2026-12-09) · Status: accepted · Implementation: done; privacy changes pending (ADR-0005)

## Context
The project compares local and hosted models and must be able to switch them without code changes.

## Decision
`sakshi.llm.gateway.complete(role=...)` calls models through litellm. `config/llm.yaml` maps each
role (`judge`, `cheap`) to an ordered list of models per profile. Temperature 0, retries with
backoff on rate limits.

## Consequences
One place to enforce privacy (ADR-0005) and to log model versions. litellm is an optional extra
(`llm`), imported lazily so the core stays light.

## Alternatives considered
Call the Ollama client directly: simpler for a local-only v0, but every later comparison would
need new code. The gateway is already built and tested, so it stays; it is not extended until a
feature needs it.
