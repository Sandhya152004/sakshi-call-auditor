"""One interface for every LLM provider, with fallbacks and retries.

Code calls `complete(role="judge", messages=[...])`. The active profile in config/llm.yaml maps
the role to an ordered list of models; if one is rate-limited or down, the next is tried.
Needs the `llm` extra: `uv sync --extra llm`.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from pathlib import Path

import yaml

log = logging.getLogger(__name__)


@dataclass
class LLMConfig:
    profiles: dict[str, dict[str, list[str]]]
    temperature: float = 0.0
    max_retries: int = 3
    timeout_s: int = 60
    extras: dict = field(default_factory=dict)

    def models_for(self, profile: str, role: str) -> list[str]:
        if profile not in self.profiles:
            raise KeyError(f"Unknown LLM profile '{profile}'. Have: {sorted(self.profiles)}")
        roles = self.profiles[profile]
        if role not in roles:
            raise KeyError(f"Profile '{profile}' has no role '{role}'. Have: {sorted(roles)}")
        models = roles[role]
        return [models] if isinstance(models, str) else list(models)


def load_llm_config(path: Path) -> LLMConfig:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    defaults = raw.get("defaults", {})
    return LLMConfig(
        profiles=raw["profiles"],
        temperature=defaults.get("temperature", 0.0),
        max_retries=defaults.get("max_retries", 3),
        timeout_s=defaults.get("timeout_s", 60),
    )


def complete(
    messages: list[dict[str, str]],
    role: str = "judge",
    profile: str | None = None,
    config: LLMConfig | None = None,
    **kwargs,
) -> str:
    """Return the text of the first model in the role's list that answers successfully."""
    import litellm  # imported lazily: optional extra

    from sakshi.config import get_settings

    settings = get_settings()
    config = config or load_llm_config(settings.llm_config_path)
    profile = profile or settings.llm_profile

    last_error: Exception | None = None
    for model in config.models_for(profile, role):
        for attempt in range(1, config.max_retries + 1):
            try:
                resp = litellm.completion(
                    model=model,
                    messages=messages,
                    temperature=config.temperature,
                    timeout=config.timeout_s,
                    **kwargs,
                )
                return resp.choices[0].message.content or ""
            except litellm.RateLimitError as err:
                last_error = err
                wait = 2**attempt
                log.warning("Rate limited on %s (attempt %d); waiting %ds", model, attempt, wait)
                time.sleep(wait)
            except Exception as err:  # provider down, bad key, model missing: try the next one
                last_error = err
                log.warning("Model %s failed: %s; trying the next fallback", model, err)
                break
    raise RuntimeError(
        f"All models failed for role '{role}' in profile '{profile}'"
    ) from last_error
