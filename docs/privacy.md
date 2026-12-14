# Privacy and data handling

Status: rules approved 2026-12-14. Enforcement in code is **not yet implemented**; it is task T2
([roadmap.md](roadmap.md)). Until then these rules are followed by hand, and the known gap in
[configuration.md](configuration.md) applies.

Call audio and transcripts are personal data. The guiding rule: **by default nothing leaves the
machine.**

## Data classes

Every piece of audio or text handled by Sakshi belongs to one class. Code that can send data out
must be told the class (T2).

| Class | Examples | Local processing | Colab / Kaggle | External LLM provider |
| --- | --- | --- | --- | --- |
| `public_dataset` | MUCS 2021 | Yes | Yes, if the dataset licence and terms allow it | Only after explicit opt-in **and** if the dataset licence and terms allow it |
| `synthetic` | TTS calls, LLM-written scripts with no real person's data | Yes | Yes | Only after explicit opt-in |
| `consented_roleplay` | Sakshi role-play recordings | Yes | Only if the signed consent **explicitly** covers third-party cloud processing | Only after explicit opt-in **and** the same explicit consent |
| `redacted` (v1) | Role-play or real transcripts after PII redaction | Yes | Decided when redaction exists and its recall is measured | Decided then; recorded in an ADR |
| `real_unredacted` | Any real borrower call | Yes | **Never by default** | **Never by default** |

Notes:

- Consent to be recorded does **not** imply consent to cloud processing. The consent form asks
  both questions separately, and the answer is recorded per speaker (T8).
- A call's class is that of its most restrictive part: a role-play call where one speaker did not
  consent to cloud processing is local-only.
- Public datasets keep their own licences ([data_card.md](data_card.md)). Check the licence and
  terms before sending any of their audio or text to an external service.

## What can leave the machine

| Flow | What is sent | Today | Rule |
| --- | --- | --- | --- |
| External LLM providers (Groq, Gemini, Anthropic via litellm) | Prompt text, which may contain transcript text | Possible: default `dev` profile falls back to Groq | Never automatic. Explicit opt-in plus allowed data class (T2) |
| litellm library telemetry or callbacks | Usage metadata | Not checked yet | Confirm and disable in T2 |
| Gradio usage analytics | Usage metadata, not uploads | On by default in Gradio | Off (T2); until then set `GRADIO_ANALYTICS_ENABLED=False` |
| Gradio public share link | The whole demo, including uploads | Off (not requested in code) | Stays off; never enable for call data |
| Colab / Kaggle notebooks | Audio and transcripts processed there | Used for public MUCS data only | Allowed per the table above |
| Hugging Face model and dataset downloads | `HF_TOKEN`, requests | Inbound downloads | Allowed |
| RBI website (knowledge-base download) | HTTP requests | Downloader exists; owner approves runs | Allowed |
| GitHub | Code and documentation | Pushes | Never commit data, audio, transcripts of calls, results, model weights, RBI PDFs or `.env` (`.gitignore`) |

## Enforcement points (planned for T2)

1. The LLM gateway requires a data class and refuses to send it to a provider marked external
   unless external use is explicitly enabled and the class is allowed.
2. No profile that runs without opt-in contains an external provider; no automatic cloud fallback.
3. Gradio starts with analytics off and sharing off.
4. Tests prove the default configuration makes no external LLM request.

Notebooks: commit them without outputs, so no transcript text ends up in git.

## Role-play recordings (T8)

- Every speaker signs a consent form before recording; forms are kept offline, not in git.
- The form covers, as separate choices: recording, use in the evaluation set, third-party cloud
  processing, and any future public release (anonymised).
- Scenarios are scripted and improvised; speakers use invented names and numbers, never their own
  or a real borrower's details.
- Recordings live in `data/calls/` (git-ignored). Retention period: to be set before recording
  starts and recorded here.

## Before any real-call use

Out of scope for v0. Before any pilot with real calls: legal advice on using recordings and on
India's Digital Personal Data Protection Act, PII redaction with measured recall, a retention
policy, and an ADR.
