# 11. Versioned RBI knowledge base with rule-level ids

Date: 2026-12-14 · Status: accepted · Implementation: not started (T3)

## Context
RBI's 2022 recovery-agent instructions are in force, and 2026 amendment directions take effect on
1 January 2027. Rules can differ by regulated-entity category. The calling-hours check currently
uses a rule id that exists nowhere in the knowledge base, and one source is only a press release.

## Decision
- Only official RBI publications are regulatory sources; news is never a source.
- `kb/sources.yaml` lists source documents; `docs/rules_catalog.md` lists individual rules with
  source, paragraph reference, effective dates and applicable entity categories.
- Versions are never merged: a changed rule gets a new row and id; reports use the version in force
  on the call date for the lender's category, or say that applicability is unknown.
- A test checks that every rule id used in code exists in the catalog.

## Consequences
More careful setup before the LLM step can cite rules. Reports stay correct across the
1 January 2027 change. The catalog's machine-readable form is designed in T3.
