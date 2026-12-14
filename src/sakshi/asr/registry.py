"""Pick an ASR backend by name. Add each new model here so scripts can compare them."""

from __future__ import annotations

from collections.abc import Callable

from sakshi.asr.base import ASRModel

# Model each backend loads when no model id is given (ids checked on Hugging Face 2026-12-15).
DEFAULT_MODELS: dict[str, str] = {
    "whisper-hf": "openai/whisper-large-v3-turbo",
    "indicconformer": "ai4bharat/indic-conformer-600m-multilingual",
    "sravaani": "ARTPARK-IISc/SraVaani-1.0",
}


def _whisper_hf(model_id: str | None = None, **kwargs) -> ASRModel:
    from sakshi.asr.hf_whisper import HFWhisper

    return HFWhisper(model_id=model_id or DEFAULT_MODELS["whisper-hf"], **kwargs)


def _indicconformer(model_id: str | None = None, **kwargs) -> ASRModel:
    from sakshi.asr.indic_conformer import IndicConformer

    return IndicConformer(model_id=model_id or DEFAULT_MODELS["indicconformer"], **kwargs)


def _sravaani(model_id: str | None = None, **kwargs) -> ASRModel:
    from sakshi.asr.sravaani import SraVaani

    return SraVaani(model_id=model_id or DEFAULT_MODELS["sravaani"], **kwargs)


def _not_yet(name: str, hint: str) -> Callable[..., ASRModel]:
    def factory(*_args, **_kwargs) -> ASRModel:
        raise NotImplementedError(f"ASR backend '{name}' is not wired up yet. {hint}")

    return factory


_BACKENDS: dict[str, Callable[..., ASRModel]] = {
    "whisper-hf": _whisper_hf,
    "indicconformer": _indicconformer,
    "sravaani": _sravaani,
    # UNVERIFIED (searched 2026-12-15): no openly downloadable speech-to-text model named
    # "Maya Transcribe" was found; Maya Research publishes text-to-speech models.
    "maya-transcribe": _not_yet(
        "maya-transcribe",
        "UNVERIFIED: no public speech-to-text model of this name was found (2026-12-15). "
        "Confirm the exact model id and licence first.",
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
