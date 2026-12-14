# 8. Gradio for the v0 interface

Date: 2026-12-14 (recording a decision made 2026-12-09) · Status: accepted · Implementation: partial (transcript and calling-hours check only)

## Context
v0 needs a page to upload a call and see the report, built quickly by one person.

## Decision
Use Gradio (`app/gradio_app.py`, optional extra `app`). Run it locally, with public sharing off and
analytics off (analytics setting enforced in T2).

## Consequences
Little front-end work. Limited control over layout. The v1 interface is decided separately
(ADR-0013) and is not assumed to replace Gradio.
