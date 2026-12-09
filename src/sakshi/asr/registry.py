"""Pick an ASR backend by name. Add each new model here so scripts can compare them."""

from __future__ import annotations

from collections.abc import Callable

from sakshi.asr.base import ASRModel


def _whisper_hf(model_id: str | None = None, **kwargs) -> ASRModel:
    from sakshi.asr.hf_whisper import HFWhisper

    return HFWhisper(model_id=model_id or "openai/whisper-large-v3-turbo", **kwargs)


def _not_yet(name: str, hint: str) -> Callable[..., ASRModel]:
    def factory(*_args, **_kwargs) -> ASRModel:
        raise NotImplementedError(f"ASR backend '{name}' is not wired up yet. {hint}")

    return factory


_BACKENDS: dict[str, Callable[..., ASRModel]] = {
    "whisper-hf": _whisper_hf,
    # Week 1-2 tasks: read each model card, then add a wrapper like hf_whisper.py.
    "indicconformer": _not_yet(
        "indicconformer", "Follow the AI4Bharat IndicConformer 600M model card to load it."
    ),
    "sravaani": _not_yet("sravaani", "Follow the SraVaani-1.0 model card to load it."),
    "maya-transcribe": _not_yet(
        "maya-transcribe", "Follow the Maya Transcribe model card (Hindi/Hinglish)."
    ),
}


def available_backends() -> list[str]:
    return sorted(_BACKENDS)


def get_asr(backend: str, model_id: str | None = None, **kwargs) -> ASRModel:
    try:
        factory = _BACKENDS[backend]
    except KeyError as err:
        raise ValueError(
            f"Unknown ASR backend '{backend}'. Choose from: {available_backends()}"
        ) from err
    return factory(model_id=model_id, **kwargs)
