# Configuration

Every setting, its default, and whether it can make data leave the machine. Privacy rules behind
these settings: [privacy.md](privacy.md).

Settings are read by `src/sakshi/config.py` from environment variables with the prefix `SAKSHI_`
or from a `.env` file in the project root (copy `.env.example`; never commit `.env`).

## Implemented settings

| Variable | Default | Effect | Can send data out? |
| --- | --- | --- | --- |
| `SAKSHI_DATA_DIR` | `data/` | Datasets and manifests (git-ignored) | No |
| `SAKSHI_RESULTS_DIR` | `results/` | Evaluation outputs (git-ignored) | No |
| `SAKSHI_LLM_PROFILE` | `dev` | Which profile of `config/llm.yaml` the gateway uses | **Yes, see below** |
| `SAKSHI_LLM_CONFIG_PATH` | `config/llm.yaml` | Profile file | Indirectly |
| `SAKSHI_ASR_BACKEND` | `whisper-hf` | ASR backend from the registry | No (model download only) |
| `SAKSHI_ASR_MODEL` | `openai/whisper-large-v3-turbo` | Model id for the backend | No (model download only) |
| `SAKSHI_CALLING_WINDOW_START` / `_END` | `08:00` / `19:00` | Calling-hours window | No |
| `SAKSHI_TIMEZONE` | `Asia/Kolkata` | Local time for the calling-hours check | No |
| `SAKSHI_MAX_CALLS_PER_DAY` | unset (check off) | Excessive-calling check: flag when `calls_to_borrower_today` is above this. **A project setting, not an RBI number**: RBI forbids persistent or excessive calling but gives no limit ([ADR-0017](adr/0017-lexicon-text-rules-and-call-frequency-setting.md)) | No |
| `SAKSHI_LEXICON_PATH` | `config/lexicon.yaml` | Phrase lexicon for the text rules (draft, native-speaker review pending) | No |

The calling-hours window is a setting today. From T3 it is read from the rules catalog by rule
version and effective date; the setting will then only override it for experiments.

Provider credentials (read by the providers' libraries, not by Sakshi's settings):
`GROQ_API_KEY`, `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, `HF_TOKEN`. Leave unused keys empty.

## LLM profiles (`config/llm.yaml`)

Code asks for a role (`judge`, `cheap`); the active profile maps it to an ordered list of models.

| Profile | Providers | Leaves the machine? |
| --- | --- | --- |
| `dev` (default) | Ollama (local), **then Groq as fallback** | **Yes, if Ollama is not running** |
| `compare` | Gemini, Groq | Yes |
| `final` | Anthropic (paid) | Yes |

> **Known gap (fixed in T2).** Today the default `dev` profile falls back to Groq when Ollama is
> not running, without asking. This breaks the approved rule that Ollama is the only automatically
> selected provider. Until T2 is merged, do not call the LLM gateway with any call transcript, and
> do not set a Groq key on a machine that holds call data.

### Planned in T2 (not implemented yet)

- `dev` becomes Ollama-only; no automatic fallback to any cloud provider.
- External providers are used only when the user opts in explicitly, for example with a setting
  such as `SAKSHI_ALLOW_EXTERNAL_LLM=true` *and* an explicitly chosen external profile, and only for
  data classes [privacy.md](privacy.md) allows.
- The `final` profile is treated as optional paid comparison, used only with the owner's approval.
- Gradio is started with analytics and public sharing off.

The exact names are decided in T2 and recorded here when implemented.

## Other configuration files

| File | Purpose |
| --- | --- |
| `kb/sources.yaml` | Official RBI source documents for the knowledge base; downloader input |
| `config/llm.yaml` | LLM profiles and defaults (temperature 0, retries, timeout) |
| `pyproject.toml` | Dependencies, optional extras (`asr`, `llm`, `app`), ruff and pytest settings |
| `.pre-commit-config.yaml` | Hooks: whitespace, YAML/TOML checks, large files, private keys, ruff |
| `.github/workflows/ci.yml` | Lint and tests on Linux and Windows |

## Third-party library settings worth knowing

- **Gradio** sends usage analytics by default unless `GRADIO_ANALYTICS_ENABLED=False` is set in the
  process environment. Sakshi does not load `.env` into the process environment for Gradio, so set
  it in the shell until T2 turns analytics off in code.
- **Hugging Face** downloads models and gated datasets; `HF_TOKEN` is sent to Hugging Face only.
