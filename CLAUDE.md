# CLAUDE.md: rules for working on Sakshi

Sakshi — The Call Auditor: audits Bengali/Hindi-English code-mixed loan-recovery calls
for RBI fair-practice compliance. Pipeline: audio → VAD → diarization → ASR → PII redaction
→ tone + rule checks + RAG over RBI rules → evidence report. It is built in versions
v0 (MVP) → v1 → v2 → v3; see docs/architecture.md. Owner: Sandhya Gupta, a student
building a resume project. She is learning, so explain what you do in plain words.

## Sources of truth (read before planning, follow them; don't redesign)
- docs/architecture.md: components, versions, tech choices
- docs/adr/: decisions already made. To change one, propose a new ADR and ask first.
- docs/data_card.md, docs/label_guide.md, docs/eval_report.md, CHANGELOG.md
- pyproject.toml: dependencies and tools. Add a dependency only after asking.

## How to work (every task)
1. **Plan first.** Read the relevant files and state a short plan: which files change,
   why, and how you'll test it. Wait for "go" before editing.
2. **Small steps.** One logical change at a time. After each step, show a short
   summary of the diff (`git diff --stat` plus the key lines) and explain it simply.
3. **Branch, never main.** Work on a branch named `feat/...`, `fix/...`, `docs/...`
   or `data/...`. Never commit or push directly to `main`.
4. **Check before commit.** Run `uv run ruff check .`, `uv run ruff format --check .`
   and `uv run pytest`. All must pass. Never skip, delete or weaken a test to make it pass.
5. **Commit only after Sandhya approves.** Use clear messages in the imperative mood.
6. **Push only the branch, only when asked,** then open a pull request with
   `gh pr create`. Sandhya reviews and merges on GitHub. Never merge it yourself.
7. **Update docs in the same PR:** CHANGELOG.md, plus eval_report.md, data_card.md
   or an ADR when results, data or decisions change.

## Honesty rules (no hallucination)
- Never invent dataset links, model IDs, paper results, RBI rules or API behaviour.
  Check them (open the page, `uv pip show`, run the code). Otherwise write
  "UNVERIFIED" and tell Sandhya.
- Every number in docs must come from a file in results/, with its data version
  (the manifest hash). No made-up or "expected" metrics.
- Every RBI rule must cite its source URL and section (kb/sources.yaml).
- If unsure, ask. Say "I don't know" rather than guess.
- When a command fails, show the real error. Don't claim it worked.

## Commands (Windows cmd, uv)
- Setup: `uv sync --group dev`; with ASR: `uv sync --group dev --extra asr`
- Test: `uv run pytest`; lint: `uv run ruff check .`; format: `uv run ruff format .`
- ASR baseline: `uv run sakshi-baseline-wer --manifest <file> --limit 100`
- Manifest: `uv run python scripts/make_manifest.py --help`
- Demo: `uv run python app/gradio_app.py`

## Code rules
- Python 3.11, ruff (line length 100), type hints, docstrings on public functions.
- Every new module gets tests in tests/. Use fakes; no network or GPU in tests.
- Code must run on Windows and Linux (CI runs both): use pathlib, not hard-coded "/".
- Settings come from src/sakshi/config.py (SAKSHI_* env vars), not hard-coded values.
- LLM calls only go through src/sakshi/llm/gateway.py (LiteLLM profiles in config/llm.yaml).

## Data, privacy and money
- Never commit data/, results/, models/, kb/raw/, audio files or .env.
  Don't read or print .env.
- Free cloud LLMs (Gemini/Groq free tiers) only ever get PII-redacted text.
- Paid Claude API credits ($25) are saved for the final stage. Don't use them without asking.
- Ask before any download over 1 GB or any install outside uv.
- No GPU here: heavy model runs go into notebooks/ for Colab or Kaggle.
- Reports always carry this disclaimer: "Not an official RBI tool. Not legal advice."

## Git identity
Sandhya Gupta <sandhyaprativa15@gmail.com>. Commits co-written with Claude may add a
`Co-Authored-By` line.
