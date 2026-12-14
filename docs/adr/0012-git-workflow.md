# 12. Git workflow for a personal project: main by default, branches only for risky work

Date: 2026-12-14 · Status: accepted · Implementation: from T1 onwards · Amends ADR-0001

## Context
Sakshi is a personal project with one developer and a 14-day MVP target. A branch and pull request
for every task adds overhead without a reviewer to benefit from it. ADR-0001 asked for decision
records "in the same pull request".

## Decision
- Normal development happens directly on `main`.
- A feature branch is used only for a change that is particularly risky or experimental; it is
  merged into `main` once it works.
- Commit completed, working milestones; run `uv run pytest` and `uv run ruff check .` first.
- Never push without the owner's permission.
- Before changing existing functionality, inspect what depends on it.
- An ADR for a change goes in the same commit as the change (instead of "the same pull request").

## Consequences
Less ceremony; history stays a sequence of working milestones. Pull requests remain available for
a change that would benefit from a review.
