import pytest

from sakshi.asr import available_backends, get_asr
from sakshi.config import PROJECT_ROOT
from sakshi.kb.download import load_sources
from sakshi.llm import load_llm_config


def test_llm_profiles_load():
    cfg = load_llm_config(PROJECT_ROOT / "config" / "llm.yaml")
    assert {"dev", "compare", "final"} <= set(cfg.profiles)
    assert cfg.models_for("dev", "judge")[0].startswith("ollama/")
    assert all(m.startswith("anthropic/") for m in cfg.models_for("final", "judge"))


def test_llm_unknown_profile_or_role():
    cfg = load_llm_config(PROJECT_ROOT / "config" / "llm.yaml")
    with pytest.raises(KeyError):
        cfg.models_for("nope", "judge")
    with pytest.raises(KeyError):
        cfg.models_for("dev", "nope")


def test_asr_registry():
    assert "whisper-hf" in available_backends()
    with pytest.raises(NotImplementedError):
        get_asr("maya-transcribe")  # no confirmed public model yet
    with pytest.raises(ValueError):
        get_asr("not-a-model")


def test_kb_sources_have_required_fields():
    sources = load_sources()
    ids = [s["id"] for s in sources]
    assert len(ids) == len(set(ids))
    for s in sources:
        assert {"id", "title", "url", "applies_to", "status"} <= set(s)


def test_whisper_generate_kwargs_default_is_greedy_auto_language():
    from sakshi.asr.hf_whisper import generate_kwargs

    assert generate_kwargs() == {"task": "transcribe"}


def test_whisper_generate_kwargs_with_loop_guard():
    from sakshi.asr.hf_whisper import FALLBACK_TEMPERATURES, generate_kwargs

    kw = generate_kwargs(language="bn", compression_ratio_threshold=4.0)
    assert kw["language"] == "bn"
    assert kw["compression_ratio_threshold"] == 4.0
    assert kw["temperature"] == FALLBACK_TEMPERATURES
    assert kw["temperature"][0] == 0.0  # greedy first, sampling only on fallback
