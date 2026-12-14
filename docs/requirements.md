# Requirements

Status: approved for v0 on 2026-12-14; acceptance criteria revised the same day for the 14-day
MVP. Later versions are listed for direction only and are not committed. Timeline and task
order: [roadmap.md](roadmap.md).

> Sakshi flags *possible* issues based on RBI guidelines. It is not an official RBI document and
> not legal advice.

## 1. Purpose

Turn a recorded loan-recovery call into a rule-by-rule report of *possible* breaches of RBI
recovery rules, where every flag can be checked: timestamp, exact words, speaker, rule id,
official source and paragraph.

## 2. Users (v0)

| User | Need in v0 |
| --- | --- |
| Project reviewer (the developer, an interviewer, a mentor) | Upload a call, read the report, see the evaluation numbers |

Borrowers, advocates and lender QA teams are the intended users of later versions (§8). v0 is a
demo and an evaluation, not a service for real borrowers.

## 3. Scope

**In scope for v0**

- Loan-recovery calls in **Bengali-English** and **Hindi-English** code-mixed speech.
- **Recorded** audio uploads (no live calls).
- Checks against **RBI recovery rules**, as listed in [rules_catalog.md](rules_catalog.md).

**Out of scope for v0**

- English-only calls, sales calls, other regulators or industries (insurance, telecom).
- Live monitoring, dialler integration, multi-user accounts, hosting a public service.
- Real borrower calls. v0 uses public datasets, synthetic calls and consented role-play calls only.
- Legal verdicts or legal advice.

## 4. Functional requirements (v0)

| Id | Requirement |
| --- | --- |
| FR-1 | Accept a WAV file (MP3 when ffmpeg is installed; otherwise a clear error) plus call metadata: call start time, lender category if known, number of calls to the borrower if known. |
| FR-2 | Transcribe with an off-the-shelf ASR model chosen through the ASR registry, with segment timestamps and an explicit language setting. |
| FR-3 | Run deterministic checks before any LLM check. v0: calling hours. Call frequency only if the official RBI text states a measurable limit; otherwise the report says it cannot be checked. |
| FR-4 | Run one LLM step (local model through Ollama) for violation types that need language understanding: threats or intimidation, abusive language, false or misleading claims, third-party contact, privacy threats or humiliation, missing identification. |
| FR-5 | Choose the rule version by the call date and the lender category. If the category is unknown, list the rules whose applicability depends on it instead of assuming. |
| FR-6 | Produce a JSON report and an on-screen report (Gradio) from the same data. |
| FR-7 | Every finding carries: finding status (§5), violation type, rule id present in the rules catalog, official source URL, paragraph reference, rule version, start and end time, speaker (or `unknown`), exact quote, and a short reason. |
| FR-8 | A quote must appear verbatim in the transcript. Findings whose quote cannot be found are dropped and logged, never shown as evidence. |
| FR-9 | Every report carries the disclaimer and the versions of: code, ASR model, LLM model, prompt, rules catalog and knowledge base. |

## 5. Representing uncertainty (v0)

A report must not present every flag as a confirmed violation. Each finding has one status:

| Status | Meaning |
| --- | --- |
| `potential_violation` | The evidence matches a rule; still only a *possible* issue (see disclaimer). |
| `needs_human_review` | The evidence is suggestive but incomplete, or the model's confidence is low. |
| `not_checkable` | The rule needs information the call does not provide (for example lender category, call log). |

Independently, each finding records the conditions that weaken it, as separate fields:

- **Uncertain transcription:** the quoted segment has low ASR confidence or comes from a segment
  the ASR is known to handle badly (for example a detected repetition loop).
- **Speaker:** `confirmed` only when it comes from the input (for example a labelled transcript),
  otherwise `inferred` (guessed by the LLM from context) or `unknown`. v0 has no diarization, so
  for audio the speaker is never `confirmed`. An inferred speaker is never presented as
  confirmed. Findings that depend on who spoke are `needs_human_review` unless the speaker is
  confirmed.

The report also states, at call level, which checks ran and which could not run.

## 6. Non-functional requirements

| Id | Requirement |
| --- | --- |
| NFR-1 Privacy | By default nothing leaves the machine: no audio, transcript or derived text is sent to an external provider. Rules and enforcement points: [privacy.md](privacy.md). Enforced in code, not only documented (task T2). |
| NFR-2 Cost | v0 needs only free and open-source tools. No paid API or paid hosting is required. Paid model comparisons are optional, later, and need the owner's approval. |
| NFR-3 Reproducibility | Every metric names its model, prompt version, knowledge-base version and data version. See [evaluation_protocol.md](evaluation_protocol.md). |
| NFR-4 Platforms | Development on Windows; CI on Linux and Windows; GPU runs on free Colab or Kaggle only for data whose terms and consent allow it. |
| NFR-5 Simplicity | Prefer the simplest implementation that meets the acceptance criteria. New infrastructure needs a stated requirement and an ADR. |
| NFR-6 Disclaimer | The disclaimer appears in the README, the UI and every report. |

## 7. v0 acceptance criteria

v0 is done when all of the following hold.

**Functional**

1. `sakshi-audit` (command line) and the Gradio page produce a JSON report that validates against
   the report schema and meets FR-6 to FR-9.
2. Calling hours are checked deterministically with the rule version in force on the call date and
   for the lender category. Call frequency is checked only if the official text gives a measurable
   limit.
3. The LLM step runs on a local Ollama model and returns output in a strict schema; output that does
   not parse is rejected, not guessed.
4. Every finding has a status from §5, and uncertain transcription and unknown speaker are shown.

**Privacy**

5. Tests show that with the default configuration no request is made to an external LLM provider,
   and that an external provider refuses data whose class is not allowed. Gradio analytics and
   sharing are off.

**Knowledge base**

6. Every rule in the catalog comes from an official RBI publication: the 2022 recovery-agent
   instructions and the 2026 amendment directions effective 1 January 2027. Each rule has a
   paragraph reference, effective dates and applicable lender categories, and is marked verified.
   Versions are kept separate. No news source is used as a regulatory source.

**Evaluation** (following [evaluation_protocol.md](evaluation_protocol.md))

7. ASR: Whisper on the full MUCS Bengali-English test set. (Indic-specific model, Hindi-English
   test set and the development split for the loop guard are deferred; see
   [roadmap.md](roadmap.md).)
8. Violation detection on **synthetic transcripts**: 10 development and 30 test transcripts,
   Bengali-English and Hindi-English, at least a third clean, several violation types expressed in
   varied ways. Expected labels are stored separately from predictions; the test set is frozen
   before the final configuration is evaluated. Per-type precision, recall and F1, call-level
   recall and false alarms on clean calls are reported, **labelled synthetic** and not presented
   as evidence of real-world performance. Single annotator; results are preliminary. v0 sets no
   pass mark for these numbers.
8a. End-to-end check on 6-10 recorded role-play calls **if available**, processed locally only;
   reported as preliminary. The MVP does not wait for them.

**Engineering**

9. `uv run pytest` and `uv run ruff check .` pass in CI on Linux and Windows. LLM calls in tests use
   recorded responses.
10. A fresh clone can run the audit by following the README. A short demo video exists.

## 8. Later versions (direction only, not committed)

- **v1:** diarization, PII redaction, fine-tuned ASR, tone features, agent with retrieval and an
  evidence check, 150-call evaluation set, simple web backend. Design under review in
  [ADR-0013](adr/0013-simplified-v1-architecture.md).
- **v2:** rights chat, complaint drafts, QA dashboard, testing with a few real users.
- **v3:** real-time alerts.

Supplementary planning notes (market, pitch, original 12-week plan) are in two Claude documents
linked from [roadmap.md](roadmap.md). Where they differ from this repository, this repository wins.
