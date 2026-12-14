"""Project settings, read from environment variables (prefix SAKSHI_) or a .env file."""

from __future__ import annotations

from datetime import time
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SAKSHI_", env_file=".env", extra="ignore")

    # Where datasets and results live (never committed to git).
    data_dir: Path = PROJECT_ROOT / "data"
    results_dir: Path = PROJECT_ROOT / "results"

    # LLM gateway profile from config/llm.yaml: dev | compare | final
    llm_profile: str = "dev"
    llm_config_path: Path = PROJECT_ROOT / "config" / "llm.yaml"

    # Default ASR backend and model for the v0 baseline.
    asr_backend: str = "whisper-hf"
    asr_model: str = "openai/whisper-large-v3-turbo"

    # Permitted calling window for recovery calls (local time).
    # Source: RBI recovery-agent instructions (see kb/sources.yaml). Re-check when
    # the unified recovery directions take effect.
    calling_window_start: time = time(8, 0)
    calling_window_end: time = time(19, 0)
    timezone: str = "Asia/Kolkata"

    # Excessive-calling check. RBI forbids persistent/excessive calling but gives NO number, so
    # this is a project setting, not an RBI rule. None (default) switches the check off.
    max_calls_per_day: int | None = None

    # Phrase lexicon for the text rules (threats, abuse, humiliation, third-party contact,
    # missing identification). Draft: must be reviewed by a Bengali/Hindi speaker.
    lexicon_path: Path = PROJECT_ROOT / "config" / "lexicon.yaml"


def get_settings() -> Settings:
    return Settings()
