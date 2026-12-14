# 4. The repository is the source of truth for engineering documentation

Date: 2026-12-14 · Status: accepted · Implementation: done (T1)

## Context
Requirements, target architecture, evaluation plan and roadmap were kept in two Claude documents
outside the repository, while `docs/architecture.md` described only the code. A clone of the
repository did not contain the requirements, and several documents contradicted each other
(scope, timeline, cost, git workflow, tooling).

## Decision
- Engineering documentation lives in the repository: `CLAUDE.md`, `docs/requirements.md`,
  `architecture.md`, `roadmap.md`, `configuration.md`, `privacy.md`, `evaluation_protocol.md`,
  `eval_report.md`, `rules_catalog.md`, `data_card.md`, `label_guide.md` and `docs/adr/`.
- Each topic has one home; other documents link to it instead of repeating it.
- The two Claude planning documents remain supplementary references, linked from `roadmap.md`.
  Where they differ from the repository, the repository wins.

## Consequences
Contradictions are fixed in one place. Changes to scope or architecture update the owning
document and, if significant, add an ADR.
